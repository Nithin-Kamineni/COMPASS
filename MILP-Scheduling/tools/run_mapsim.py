#!/usr/bin/env python3
"""Run MAPSIM (TCAD'26) on our scheduler netlists (P6d-3 / P6d-4).

For every netlist and MAPSIM mode (l-level, po, woia) two measurements:
  budget  MAPSIM's own setting of 8 arrays, each with |PI| + R rows, where R is
          our scheduler's intermediate-row reservation
          (GA-Mapping/data_config/experiment.json reserved_rows[substrate]["ESO"]).
          MAPSIM keeps every primary input resident in the array it is placed
          in, so the rows above |PI| are the rows it has for intermediates,
          the same quantity our MIP minimizes. Reported: arrays used, copies,
          cycles, peak rows.
  single  one array; the smallest row count with which MAPSIM completes
          (bisection, then the three row counts below it are re-checked and
          must fail). That row count minus |PI| is comparable to our MIP's
          intermediate memory (Table 1).

A run counts as valid only if MAPSIM exits 0, its status is 0 (no PI overflow,
no cycle-limit hit, see Baselines/mapsim/eso_metrics.patch), its log has none of
its own consistency errors ("Error", "hasfunderror", "ERROR"), and the log has
exactly one "Compute node" instruction per gate.

Usage:
  python run_mapsim.py --bin MAPSIM --out raw.csv [--shard i/n] [--jobs N] NETLIST.txt ...
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import multiprocessing as mp
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import to_mapsim_verilog as tm  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EXPERIMENT = os.path.join(ROOT, "GA-Mapping", "data_config", "experiment.json")
SUBSTRATE = {"MAGIC-NOR": "magic", "MAJORITY-NOT": "majority"}
MODES = ("l-level", "po", "woia")
BUDGET_ARRAYS = 8           # MAPSIM's own default (MAPSIM.cpp)
FIELDS = ["netlist", "substrate", "mode", "kind", "rows", "num_arrays", "valid", "reason", "pi", "po",
          "our_gates", "mapsim_gates", "compute_instr", "arrays_used", "copies", "cycles", "peak_rows",
          "peak_inter_rows", "runtime_s", "wall_s", "checked_below"]


def log(msg: str) -> None:
    print(f"[{time.strftime('%F %T')}] {msg}", file=sys.stderr, flush=True)


def reserved_rows(substrate: str) -> int:
    with open(EXPERIMENT) as f:
        return int(json.load(f)["reserved_rows"][substrate]["ESO"])


def run_once(binary: str, vfile: str, bench: str, mode: str, rows: int, arrays: int,
             n_gates_hint: int, timeout: float, logdir: str | None) -> dict:
    """One MAPSIM invocation in a private directory; returns the parsed result row."""
    work = tempfile.mkdtemp(prefix=f"mapsim_{bench}_")
    try:
        os.makedirs(os.path.join(work, "OPP"))
        shutil.copy(vfile, os.path.join(work, "OPP", bench + ".v"))
        with open(os.path.join(work, "benchmarks.txt"), "w") as f:
            f.write(f"{bench} {rows} {arrays}\n")
        env = dict(os.environ, MAPSIM_MAX_CYCLES=str(20 * n_gates_hint + 1000))
        t0 = time.time()
        try:
            p = subprocess.run([binary, mode], cwd=work, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, env=env, timeout=timeout)
            out, rc = p.stdout.decode(errors="replace"), p.returncode
        except subprocess.TimeoutExpired as e:
            out, rc = (e.stdout or b"").decode(errors="replace"), "timeout"
        wall = time.time() - t0
        res = {"rows": rows, "num_arrays": arrays, "wall_s": round(wall, 3)}
        csvp = os.path.join(work, "result.csv")
        rec = None
        if os.path.exists(csvp):
            with open(csvp) as f:
                recs = list(csv.DictReader(f))
            rec = recs[0] if recs else None
        reason = []
        if rc != 0:
            reason.append(f"exit {rc}")
        if rec is None:
            reason.append("no result row")
        else:
            if rec["status"] != "0":
                reason.append({"1": "PI overflow", "2": "cycle limit", "3": "stalled (no free row)"}.get(rec["status"], "status " + rec["status"]))
            for k in ("arrays_used", "copies", "cycles", "peak_rows", "peak_inter_rows", "runtime_s"):
                res[k] = rec[k]
            res["mapsim_gates"] = rec["gates"]
        errs = [ln for ln in out.splitlines() if re.search(r"Error|hasfunderror|ERROR", ln)]
        if errs:
            reason.append(f"{len(errs)} MAPSIM error lines: {errs[0][:80]}")
        n_compute = out.count("Compute node")
        res["compute_instr"] = n_compute
        if rec is not None and not reason and n_compute != int(rec["gates"]):
            reason.append(f"{n_compute} compute instructions for {rec['gates']} gates")
        m = re.search(r">>> copy: (\d+) cycle: (\d+)", out)
        if rec is not None and m and not reason and (m.group(1), m.group(2)) != (rec["copies"], rec["cycles"]):
            reason.append("log and result.csv disagree")
        res["valid"] = int(not reason)
        res["reason"] = "; ".join(reason)
        if logdir:
            name = f"{bench}.{mode}.r{rows}.a{arrays}.log.gz"
            with gzip.open(os.path.join(logdir, name), "wt") as f:
                f.write(out)
        return res
    finally:
        shutil.rmtree(work, ignore_errors=True)


def smallest_single_array(run, lo: int, hi: int) -> tuple[dict | None, int]:
    """Smallest rows in [lo, hi] for which run(rows) is valid on one array (bisection,
    then the three values below re-checked). Returns (result at that row count, checked_below)."""
    best = None
    r = run(hi)
    while not r["valid"]:                       # grow the upper end until it fits
        if hi > 8192:
            return None, 0
        lo, hi = hi + 1, hi * 2
        r = run(hi)
    best = r
    while lo < hi:
        mid = (lo + hi) // 2
        r = run(mid)
        if r["valid"]:
            hi, best = mid, r
        else:
            lo = mid + 1
    below = 0
    for k in range(1, 4):                      # feasibility need not be monotone: re-check below
        if best["rows"] - k < 1:
            break
        r = run(best["rows"] - k)
        if r["valid"]:
            return smallest_single_array(run, 1, best["rows"] - k)
        below += 1
    return best, below


def job(args) -> list[dict]:
    binary, path, vdir, timeout, logdir, kinds = args
    sub = os.path.basename(os.path.dirname(path))
    substrate = SUBSTRATE[sub]
    nl = tm.parse_netlist(path)
    bench = nl.name.replace("-", "_")
    vfile = os.path.join(vdir, bench + ".v")
    tm.convert_file(path, vfile, check=True)     # always fresh: a stale .v would hide a converter change
    base = {"netlist": nl.name, "substrate": substrate, "pi": len(nl.inputs), "po": len(nl.outputs),
            "our_gates": len(nl.gates)}
    rows_out = []
    R = reserved_rows(substrate)
    for mode in MODES:
        def run(rows, arrays):
            return run_once(binary, vfile, bench, mode, rows, arrays, len(nl.gates), timeout, logdir)
        if "budget" in kinds:
            t0 = time.time()
            r = run(len(nl.inputs) + R, BUDGET_ARRAYS)
            rows_out.append({**base, **r, "mode": mode, "kind": "budget"})
            log(f"{nl.name} {mode} budget rows={r['rows']} valid={r['valid']} {r['reason']} ({time.time()-t0:.1f}s)")
        if "single" in kinds:
            t0 = time.time()
            best, below = smallest_single_array(lambda rows: run(rows, 1), len(nl.inputs) + 1,
                                                len(nl.inputs) + max(16, R))
            if best is None:
                rows_out.append({**base, "mode": mode, "kind": "single", "num_arrays": 1, "valid": 0,
                                 "reason": "no row count up to 8192 completes"})
            else:
                rows_out.append({**base, **best, "mode": mode, "kind": "single", "checked_below": below})
            log(f"{nl.name} {mode} single rows={best and best['rows']} ({time.time()-t0:.1f}s)")
    return rows_out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("netlists", nargs="+")
    ap.add_argument("--bin", required=True, help="MAPSIM binary (patched build)")
    ap.add_argument("--out", required=True, help="CSV to write (atomic replace)")
    ap.add_argument("--vdir", required=True, help="directory for converted .v files")
    ap.add_argument("--logdir", default=None, help="keep every MAPSIM log here (gzip)")
    ap.add_argument("--shard", default="0/1", help="i/n: process every n-th netlist starting at i")
    ap.add_argument("--jobs", type=int, default=int(os.environ.get("SLURM_CPUS_PER_TASK", "1")))
    ap.add_argument("--timeout", type=float, default=1800.0, help="seconds per MAPSIM invocation")
    ap.add_argument("--kinds", default="budget,single")
    a = ap.parse_args(argv)
    i, n = map(int, a.shard.split("/"))
    paths = sorted(a.netlists)[i::n]
    os.makedirs(a.vdir, exist_ok=True)
    if a.logdir:
        os.makedirs(a.logdir, exist_ok=True)
    kinds = set(a.kinds.split(","))
    log(f"shard {a.shard}: {len(paths)} netlists, {a.jobs} workers, kinds {sorted(kinds)}")
    tasks = [(os.path.abspath(a.bin), p, a.vdir, a.timeout, a.logdir, kinds) for p in paths]
    rows = []
    with mp.Pool(a.jobs) as pool:
        for res in pool.imap_unordered(job, tasks):
            rows += res
    rows.sort(key=lambda r: (r["substrate"], r["netlist"], r["mode"], r["kind"]))
    tmp = a.out + ".tmp"
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})
    os.replace(tmp, a.out)
    log(f"wrote {len(rows)} rows to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
