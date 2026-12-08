#!/usr/bin/env python3
"""D-3: certificates for the scheduler results, without a MIP solver.

For each netlist:
  (a) exact optimum by the complete down-set search (code/exact.py): the
      witness sequence (upper bound) and the proof that one row fewer is
      infeasible (lower bound), with states searched and seconds;
  (b) if the search runs out of time: lower bounds from the exact optima of
      predecessor cones of the low-order outputs (code/exact.py docstring), and
      the trivial bound 1 + max gate operands;
  (c) functional replay (code/replay.py) of the exact witness and of every MIP
      run's schedule found in --runs: the row program with R = its peak adds
      correctly on random operands; with R - 1 it cannot be allocated.
Writes OUT.json (atomically).

Usage: python certify.py --netlists add16_MAJ-NOT adder_16bit --time-limit 3600 \
           --runs Results_rev1/mip/runs --out Results_rev1/mip/certificates_16bit.json
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))

import exact  # noqa: E402
import netlist as nl  # noqa: E402
import replay  # noqa: E402
from checker import verify_schedule  # noqa: E402


def log(msg):
    print(f"[{time.strftime('%F %T')}] {msg}", flush=True)


def bits_of(name: str) -> int | None:
    m = re.fullmatch(r"add(\d+)_MAJ-NOT|adder_(\d+)bit", name)
    return int(m.group(1) or m.group(2)) if m else None


def run_schedules(runs_dir, name):
    out = []
    for f in sorted(glob.glob(os.path.join(runs_dir, "*.json"))):
        try:
            st = json.load(open(f))
        except (json.JSONDecodeError, OSError):
            continue
        if isinstance(st.get("netlist"), dict):
            if st["netlist"].get("netlist") == name and st.get("done"):
                out.append((os.path.basename(f), st["fixed"]))
        elif st.get("netlist") == name and "order" in st:          # legacy_run.py
            out.append((os.path.basename(f), st["order"]))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--netlists", nargs="+", required=True)
    ap.add_argument("--time-limit", type=float, default=3600)
    ap.add_argument("--cone-time", type=float, default=600)
    ap.add_argument("--runs", default=None)
    ap.add_argument("--lanes", type=int, default=4096)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    res = json.load(open(a.out)) if os.path.exists(a.out) else {}
    for name in a.netlists:
        net = nl.load(name)
        b = bits_of(net.name)
        log(f"{name}: {net.summary()}")
        r = exact.optimum(net, time_limit=a.time_limit)
        ent = {"netlist": net.summary(), "trivial_lb": exact.trivial_lower_bound(net),
               "exact": {k: r[k] for k in ("optimum", "lower_bound", "steps", "seconds")}}
        log(f"{name}: exact optimum={r['optimum']} lower bound={r['lower_bound']} "
            f"({r['seconds']:.1f}s) steps={r['steps']}")
        if r["sequence"]:
            v = verify_schedule(net, r["sequence"])
            ent["exact"]["witness_checker_peak"] = v["peak"]
            ent["exact"]["witness"] = r["sequence"]
        if r["optimum"] is None:
            cones = []
            outs = list(net.outputs)
            for j in range(1, len(outs) + 1):
                c = exact.cone_lower_bound(net, outs[:j], time_limit=a.cone_time)
                cones.append({"outputs": j, "cone_gates": c["cone_gates"], "optimum": c["optimum"],
                              "lower_bound": c["lower_bound"], "seconds": round(c["seconds"], 2)})
                log(f"{name}: cone of {j} outputs ({c['cone_gates']} gates): opt={c['optimum']} "
                    f"lb={c['lower_bound']}")
                if c["optimum"] is None:
                    break
            ent["cones"] = cones
            ent["best_lower_bound"] = max([ent["trivial_lb"], r["lower_bound"]] +
                                          [c["lower_bound"] for c in cones])
        else:
            ent["best_lower_bound"] = r["optimum"]
        reps = []
        scheds = []
        if r["sequence"]:
            scheds.append(("exact witness", r["sequence"]))
        if a.runs:
            scheds += run_schedules(a.runs, net.name)
        if b is not None:
            for src, seq in scheds:
                pk = verify_schedule(net, seq)["peak"]
                ok = replay.replay_adder(net, seq, pk, b, lanes=a.lanes)
                fewer = replay.replay_adder(net, seq, pk - 1, b, lanes=a.lanes)
                reps.append({"schedule": src, "peak": pk, "replay_ok": ok["ok"],
                             "wrong_lanes": ok.get("wrong_lanes"), "commands": ok.get("commands"),
                             "command_counts": ok.get("command_counts"),
                             "fails_with_one_row_fewer": not fewer["ok"], "lanes": a.lanes})
                log(f"{name}: replay {src}: R={pk} ok={ok['ok']} R-1 fails={not fewer['ok']}")
        ent["replay"] = reps
        res[net.name] = ent
        tmp = a.out + ".tmp"
        with open(tmp, "w") as f:
            json.dump(res, f, indent=1)
        os.replace(tmp, a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
