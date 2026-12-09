"""Run one mapping through the C5 Ramulator build and compare with the analytical model (session C5).

Per point two simulator runs (tools/ramulator/sim/build/ramulator2, config from make_config.py):
  load  : host transfer of the unique inputs (+ weight load for D27 baselines), sampled if large
  steps : the in-layer steps (input copies, compute, output reads), sampled if large
Simulated latency = (load cycles x load_scale + steps cycles x step_scale) x tCK.
Simulated energy (DC5-4) = channel-0 command counts (CommandCounter) x per-command energy x the
scale of its phase, extended to the chip by sim_energy_parts (channel 0 may hold more rows than others):
  BKRD (one row-wide AAP)        E_add_pJ_per_lane / (8n+1) x 8192 lanes  (whole 1 KB row driven)
  WR   (host -> bank buffer)     256 bit x (E_data - E_local)              (input buffer, A-2)
  BKWR (bank buffer -> PE row)   256 bit x E_local
  RD   (PE row -> host)          256 bit x E_data
  ACT, PRE, SASEL, REFab         0 (activation is inside E_data/E_local and the AAP energy, A-1)
Cached per (point, config, code) fingerprint (rule 10): a changed mapping, config, overlay or this
file re-runs; an unchanged one is reused.

  python3 -u tools/ramulator_check.py --pool results_rev1/ramulator/pool.json --shard 3/40
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)
sys.path.insert(0, os.path.join(ROOT, "tools", "ramulator"))

import make_config as mc  # noqa: E402
import ramulator_trace as rt  # noqa: E402
from Genetic_Algorithm.baselines.published import _code_hash  # noqa: E402

SIM = os.path.join(ROOT, "tools", "ramulator", "sim", "build", "ramulator2")
OVERLAY = os.path.join(ROOT, "tools", "ramulator", "overlay")
OUT = os.path.join(ROOT, "results_rev1", "ramulator")


def log(*a):
    print(time.strftime("[%H:%M:%S]"), *a, file=sys.stderr, flush=True)


def _tree_hash(d):
    h = hashlib.sha256()
    for r, _, fs in sorted(os.walk(d)):
        for f in sorted(fs):
            p = os.path.join(r, f)
            h.update(os.path.relpath(p, d).encode())
            h.update(open(p, "rb").read())
    return h.hexdigest()


def code_fingerprint():
    h = hashlib.sha256()
    for f in ("ramulator_check.py", "ramulator_trace.py", os.path.join("ramulator", "make_config.py")):
        h.update(_ast_hash(os.path.join(ROOT, "tools", f)).encode())
    h.update(_tree_hash(os.path.join(OVERLAY, "src")).encode())
    return h.hexdigest()      # the cost model is not an input of the simulation (report re-scores)


def _ast_hash(path):
    import ast
    tree = ast.parse(open(path).read())
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)) and node.body \
                and isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], "value", None), ast.Constant) \
                and isinstance(node.body[0].value.value, str):
            node.body = node.body[1:] or [ast.Pass()]
    return hashlib.sha256(ast.dump(tree).encode()).hexdigest()


def point_id(pt):
    k = json.dumps([pt["method"], pt["key"], pt["substrate"], pt["gib"], pt["genome"], pt["weight_load"],
                    pt["passes_spec"]])
    return hashlib.sha1(k.encode()).hexdigest()[:16]


def parse_pw(text):
    d = {}
    for m in re.finditer(r"^PW (\S+) (\S+)$", text, re.M):
        v = m.group(2)
        d[m.group(1)] = float(v) if re.match(r"^-?[\d.eE+]+$", v) else v
    m = re.search(r"memory_system_cycles:\s*(\d+)", text)
    if m:
        d["cycles"] = int(m.group(1))
    return d


def parse_cmds(path):
    c = {}
    if os.path.exists(path):
        for line in open(path):
            k, v = line.split(",")
            c[k.strip()] = int(v)
    return c


def run_phase(desc, cfg_meta, gib, phase, weight_load, work, budget, off=(), compute_mode=mc.COMPUTE_MODE[0],
              host_map=None):
    tag = ("_".join(sorted(off)) or "all") + "_" + compute_mode + "_" + str(host_map)
    yml = os.path.join(work, f"cfg_{phase}_{tag}.yaml")
    b = mc.build(gib, cfg_meta["refresh"], budget, yml + ".cmds", off, compute_mode=compute_mode, host_map=host_map)
    b["config"]["Frontend"]["path"] = os.path.join(work, "desc.trace")
    b["config"]["Frontend"]["PimCodeGen"].update(phase=phase, weight_load=bool(weight_load))
    open(yml, "w").write(mc.to_yaml(b["config"]) + "\n")
    t0 = time.time()
    p = subprocess.run([SIM, "-f", yml], cwd=work, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"ramulator2 {phase} failed ({p.returncode}): {p.stderr[-2000:]} {p.stdout[-2000:]}")
    d = parse_pw(p.stdout)
    d["cmds"] = parse_cmds(yml + ".cmds.ch0")
    d["wall_s"] = time.time() - t0
    return d


def sim_energy_parts(sim, weight_load):
    """Simulated energy (pJ) of the whole chip in the analytical model's terms (DC5-4), from the
    channel-0 command counts of the three phases. Channel 0 holds rows 0, n_ch, 2 n_ch, ... of the
    layer, so it can hold more rows than the others: per-PE commands (BKWR copies, RD outputs) are
    scaled by PEs / PEs in channel 0, row-wide AAPs by rows / rows in channel 0, and host bursts
    (already 1 / n_ch of the tensor per channel) by n_ch.
      BKRD  row-wide AAP                 E_add_pJ_per_lane / (8n+1) x 8192 lanes
      WR    host -> bank buffer          256 bit x (E_data - E_local)
      BKWR  bank buffer -> PE row        256 bit x E_local
      RD    PE row -> host               256 bit x E_data
    ACT, PRE, SASEL, REFab: 0 (activation is inside E_data / E_local and the AAP energy, A-1)."""
    m = sim["config_meta"]
    ld, io_, cp = sim["load"], sim["io"], sim["compute"]
    b, ed, el = m["burst_bits"], m["E_data_pJ_per_bit"], m["E_local_pJ_per_bit"]
    n_ch = cp["n_ch"]
    pe_scale = cp["n_pe"] / cp["pes_ch"]
    row_scale = cp["rows_total"] / cp["rows_ch"]
    hin = ld.get("host_wr_in", 0)
    hw_ = ld.get("host_wr_w", 0) if weight_load else 0
    f_in = hin / (hin + hw_) if hin + hw_ else 0.0
    ls, isc = ld["load_scale"], io_["io_scale"]
    cs = cp["step_scale"] * cp.get("compute_bank_mult", 1.0)
    wr = ld["cmds"].get("WR", 0) * ls * b * (ed - el) * n_ch
    return {"inputs": wr * f_in + io_["cmds"].get("BKWR", 0) * isc * b * el * pe_scale,
            "weights": wr * (1 - f_in) + ld["cmds"].get("BKWR", 0) * ls * b * el * pe_scale,
            "outputs": io_["cmds"].get("RD", 0) * isc * b * ed * pe_scale,
            "compute": cp["cmds"].get("BKRD", 0) * cs * m["E_aap_row_pJ"] * row_scale}


def simulate(pt, spec, budget, refresh=False, off=(), compute_mode=mc.COMPUTE_MODE[0], host_map=None):
    """Three simulator runs: load (one-time host transfer + D27 weight load), io (every input copy
    and output read), compute (AAP stream, sampled by whole steps). Latency adds the three (each
    bank keeps program order, so the phases do not overlap in the analytical model either)."""
    meta = mc.build(pt["gib"], refresh, budget, "x", off, compute_mode=compute_mode, host_map=host_map)["meta"]
    desc = rt.descriptor(spec, pt["genome"])
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as work:
        open(os.path.join(work, "desc.trace"), "w").write(desc)
        ld = run_phase(desc, meta, pt["gib"], "load", pt["weight_load"], work, budget, off, compute_mode, host_map)
        io_ = run_phase(desc, meta, pt["gib"], "io", False, work, budget, off, compute_mode, host_map)
        cp = run_phase(desc, meta, pt["gib"], "compute", False, work, budget, off, compute_mode, host_map)
    n_ch = int(cp["n_ch"])
    tck = meta["tCK_ns"]
    t_load = ld["cycles"] * ld["load_scale"] * tck
    t_io = io_["cycles"] * io_["io_scale"] * tck
    t_comp = cp["cycles"] * cp["step_scale"] * tck
    sim = dict(load=ld, io=io_, compute=cp, config_meta=meta)
    e_parts = sim_energy_parts(sim, pt["weight_load"])
    return dict(latency=t_load + t_io + t_comp, t_load=t_load, t_io=t_io, t_compute=t_comp,
                energy=sum(e_parts.values()), energy_parts=e_parts, load=ld, io=io_, compute=cp,
                descriptor=desc, config_meta=meta)


def run_point(pt, spec, budget, refresh=False, out_dir=None, variants=("all",)):
    """Simulate the point with every mechanism on ("all", published values) and with each C5-4b
    mechanism off alone (variant "no_<mechanism>"); the variants share one cached file."""
    out_dir = out_dir or os.path.join(OUT, "runs")
    os.makedirs(out_dir, exist_ok=True)
    fn = os.path.join(out_dir, f"{point_id(pt)}_{pt['gib']}.json")
    fp = hashlib.sha256(json.dumps([code_fingerprint(), budget, refresh, point_id(pt), list(variants),
                                    json.load(open(mc.EXP_JSON))["ramulator"]["host_map"]],
                                   sort_keys=True, default=str).encode()).hexdigest()
    if os.path.exists(fn):
        try:
            if json.load(open(fn)).get("fingerprint") == fp:
                return fn, True
        except Exception:
            pass
    sims = {}
    for v in variants:
        if v == "per_bank":       # design alternative: per-bank AAP commands (C5-4b sensitivity)
            sims[v] = simulate(pt, spec, budget, refresh, (), "per_bank")
            continue
        if v.startswith("map_"):  # alternative address mapping of host data (knob ramulator.host_map)
            sims[v] = simulate(pt, spec, budget, refresh, (), mc.COMPUTE_MODE[0], v[len("map_"):])
            continue
        off = () if v == "all" else (v[len("no_"):],)
        sims[v] = simulate(pt, spec, budget, refresh, off)
    rec = dict(pt, sim=sims["all"], sim_variants={v: x for v, x in sims.items() if v != "all"},
               fingerprint=fp, budget=budget, refresh=refresh)
    tmp = fn + ".tmp"
    json.dump(rec, open(tmp, "w"), indent=1, default=str)
    os.replace(tmp, fn)
    return fn, False


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pool", required=True, help="pool.json from ramulator_pool.py")
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    from ramulator_points import Points
    P = Points()
    exp = P.rcfg
    pool = json.load(open(a.pool))["points"]
    i, n = map(int, a.shard.split("/"))
    mine = pool[i::n]
    log(f"shard {a.shard}: {len(mine)} points")
    for k, pt in enumerate(mine):
        t0 = time.time()
        # mechanism variants only on the pool's small mechanism subset (run-only-what-gives-insight)
        alt_maps = [f"map_{m}" for m in mc.HOST_MAPS if m != exp["host_map"]]
        variants = ["all"] + ([f"no_{m}" for m in exp["mechanisms"]] + ["per_bank"] + alt_maps
                              if pt.get("mech_subset") else [])
        fn, hit = run_point(pt, P.spec_for(pt), int(exp["inst_budget"]), bool(exp["refresh"]), a.out, variants)
        log(f"{k + 1}/{len(mine)} {pt['label']} {pt['model']} l{pt['layer_index']} {pt['gib']}GiB "
            f"{'cached' if hit else 'ran'} {time.time() - t0:.0f}s -> {os.path.basename(fn)}")


if __name__ == "__main__":
    main()
