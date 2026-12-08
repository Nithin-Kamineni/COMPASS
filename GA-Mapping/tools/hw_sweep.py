"""P7 hardware sweep (session C4): our gain over the best baseline on each hardware configuration.

Grid (plan P7): channels {4, 8, 16} x rows per PE {256, 512} x input buffer {on, off}, each at
the capacities of experiment.json (8 and 2 GiB) = 24 configurations. Models: ResNet-50 and
EfficientNet-B0 (the pilot models), seed 0. Baselines: the three with the lowest energy against
ours at the default hardware (P6c): TriCIM (its own CiMLoop template + its allocator), PIM-DL
(PACT'21: its candidates + its DP) and CIMWise (nested SA, equal budget D22), all as published
(D27). GAMMA, ARES, MEDEA, Random, Timeloop, OptiPIM, ASIC and HEUR are 1.26-8x ours at the
default and are not re-run per configuration (user decision 2026-12-08: sweep first, cheap
baselines; OptiPIM's mappings come from its ILP for the default chip only).

What a configuration changes (``make_arch``; everything else is data_config/dram.json):
  * channels: ``geometry.numChannels``; banks per channel stay 32; PEs per bank follow from the
    capacity (the chip keeps its capacity: fewer channels = more PEs per bank); per-channel
    bandwidth stays 409.6 bit/ns (HBM2E channel = HBM3 channel: 64 bits x 6.4 Gb/s);
  * rows: ``numRowPhysical`` (PE = rows x 256 columns); our row budget = rows - the scheduler's
    reserved rows (16, unchanged); SIM-DRAM energy per add scales with the bitline length
    (dram.json already scales Ambit's 1024-row value by 256/1024, so it becomes rows/1024);
    MAGIC values are per cell and stay;
  * MAGIC computes in every crossbar of a bank (``concurrentPEsPerBank`` = PEs per bank, as in
    the default 4096 = 4096); SIM-DRAM computes in one 1 KB row of 32 PEs per bank (unchanged);
  * buffer: ``inputBuffer``.
Each generated dram.json is written to ``results_rev1/sweep/<cfg>/dram.json`` with a ``_sweep``
note of what changed; runs read it through ``ESO_ARCH`` (``Genetic_Algorithm/config.py``) and
record its sha256. The default configuration (ch8_r256_bufon) reuses the existing results:
``archives_p3b_ga1024`` (ours) and ``results_rev1/c3`` (CIMWise seed 0, PIM-DL) (rule 10).

From GA-Mapping/:
    python3 tools/hw_sweep.py make                       # write the 11 non-default dram.json files
    bash tools/submit_hw_sweep.sh                         # ours -> baselines -> report, per configuration
    python3 tools/hw_sweep.py table                       # -> results_rev1/sweep/sweep.md (+ .json)
Steps (each needs ESO_ARCH = the configuration's dram.json; the submit script sets it):
    python3 tools/hw_sweep.py ours   --cfg ch4_r256_bufon --task 0/114 --procs 6
    python3 tools/hw_sweep.py base   --cfg ch4_r256_bufon --task 0/40  --procs 8
    python3 tools/hw_sweep.py report --cfg ch4_r256_bufon --procs 8
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))

SWEEP = os.path.join(ROOT, "results_rev1", "sweep")
BASE_ARCH = os.path.join(ROOT, "data_config", "dram.json")
CHANNELS = (4, 8, 16)
ROWS = (256, 512)
BUFFER = (True, False)
DEFAULT = (8, 256, True)
MODELS = ("resnet50", "efficientnet_b0")
BASELINES = ("TriCIM", "PIM-DL")   # CIMWise dropped (user rule: only the important runs; never the best)
OBJECTIVE = {"TriCIM": "energy", "PIM-DL": "energy (+ load when grouped)", "CIMWise": "energy (+ weight load)"}
CAPACITY_BITS = 8 * (1 << 33)   # the geometry is declared for the 8 GiB chip (dram.json pesPerBank)


def name(ch, rows, buf):
    return f"ch{ch}_r{rows}_buf{'on' if buf else 'off'}"


def configs():
    """One factor at a time from the default (user rule 2026-12-08): channels 4 / 16, rows 512,
    buffer off, everything else at the default."""
    ch0, r0, b0 = DEFAULT
    return [DEFAULT] + [(c, r0, b0) for c in CHANNELS if c != ch0] + [(ch0, r, b0) for r in ROWS if r != r0] \
        + [(ch0, r0, b) for b in BUFFER if b != b0]


def parse(n):
    for c in configs():
        if name(*c) == n:
            return c
    raise SystemExit(f"unknown configuration {n!r}; one of {[name(*c) for c in configs()]}")


def arch_path(n):
    return BASE_ARCH if parse(n) == DEFAULT else os.path.join(SWEEP, n, "dram.json")


def dirs(n):
    """(our archive directory, CIMWise/PIM-DL output root) of configuration ``n``."""
    if parse(n) == DEFAULT:
        return (os.path.join(ROOT, "results_rev1", "archives_p3b_ga1024"), os.path.join(ROOT, "results_rev1", "c3"))
    return os.path.join(SWEEP, n, "ours"), os.path.join(SWEEP, n, "base")


def make_arch(base, ch, rows, buf):
    """dram.json of one configuration (see the module docstring)."""
    d = copy.deepcopy(base)
    g = d["geometry"]
    per = ch * g["banksPerChannel"] * rows * g["numCol"]
    if CAPACITY_BITS % per:
        raise ValueError(f"8 GiB is not a whole number of PEs per bank for {name(ch, rows, buf)}")
    ppb = CAPACITY_BITS // per
    mg, mj = d["substrates"]["magic"], d["substrates"]["majority"]
    if base["substrates"]["magic"]["concurrentPEsPerBank"] != base["geometry"]["pesPerBank"]:
        raise ValueError("dram.json: MAGIC no longer computes in every crossbar of a bank; revisit make_arch")
    g["numChannels"], g["pesPerBank"] = ch, ppb
    d["numRowPhysical"] = rows
    d["numRow"] = rows - (base["numRowPhysical"] - base["numRow"])
    d["inputBuffer"] = bool(buf)
    mg["concurrentPEsPerBank"] = ppb
    mj["E_add_pJ_per_lane"] = base["substrates"]["majority"]["E_add_pJ_per_lane"] * rows / base["numRowPhysical"]
    d["_sweep"] = (f"P7 hardware sweep configuration {name(ch, rows, buf)}, generated by tools/hw_sweep.py from "
                   f"data_config/dram.json: numChannels {base['geometry']['numChannels']} -> {ch}; numRowPhysical "
                   f"{base['numRowPhysical']} -> {rows} (numRow {d['numRow']}); pesPerBank {base['geometry']['pesPerBank']}"
                   f" -> {ppb} (8 GiB kept); magic.concurrentPEsPerBank = pesPerBank (every crossbar computes); "
                   f"majority.E_add_pJ_per_lane x {rows}/{base['numRowPhysical']} (bitline length); inputBuffer {buf}")
    return d


def cmd_make(a):
    base = json.load(open(BASE_ARCH))
    for c in configs():
        if c == DEFAULT:
            continue
        n = name(*c)
        fn = arch_path(n)
        os.makedirs(os.path.dirname(fn), exist_ok=True)
        with open(fn + ".tmp", "w") as f:
            json.dump(make_arch(base, *c), f, indent=2)
        os.replace(fn + ".tmp", fn)
        print(fn)


def _guard(n):
    """The process must run on the configuration's dram.json (ESO_ARCH is read at import)."""
    from Genetic_Algorithm import config as cfg
    want = os.path.abspath(arch_path(n))
    if os.path.abspath(cfg.ARCH) != want:
        raise SystemExit(f"ESO_ARCH must be {want} for --cfg {n} (is {cfg.ARCH})")
    return cfg


def cmd_ours(a):
    cfg = _guard(a.cfg)
    import fit_report as fr
    from multiprocessing import Pool
    exp = cfg.load_experiment()
    out, _ = dirs(a.cfg)
    os.makedirs(out, exist_ok=True)
    jobs = [(k, p, s, out, exp) for k, p in sorted(fr.unique_shapes(list(MODELS)).items()) for s in fr.SUBSTRATES]
    i, n = (int(x) for x in a.task.split("/"))
    with Pool(a.procs) as pool:
        for j in jobs[i::n]:
            print(fr.archive_job(j, pool), flush=True)


def base_jobs(exp):
    import fit_report as fr
    shapes = sorted(fr.unique_shapes(list(MODELS)).items())
    jobs = [("pimdl", k, p, s, None, None) for k, p in shapes for s in fr.SUBSTRATES]
    return jobs


def _base_run(job):
    import layer_baselines as lb
    return lb.run_job(job, ours=dirs(_CFG)[0])


_CFG = None


def cmd_base(a):
    global _CFG
    cfg = _guard(a.cfg)
    import layer_baselines as lb
    from multiprocessing import Pool
    _CFG = a.cfg
    lb.OUT = dirs(a.cfg)[1]   # layer_baselines.out_path reads this module global (inherited by the pool)
    exp = cfg.load_experiment()
    jobs = base_jobs(exp)
    i, n = (int(x) for x in a.task.split("/"))
    mine = [j for j in jobs[i::n] if not os.path.exists(lb.out_path(j[0], j[3], j[1], j[5], j[4]))]
    lb.log(f"{a.cfg} task {i}/{n}: {len(mine)} jobs on {a.procs} processes")
    with Pool(a.procs) as pool:
        for fn in pool.imap_unordered(_base_run, mine):
            lb.log(f"wrote {os.path.relpath(fn, ROOT)}")


def _ours_plan(fr, cfg, layers, hw0, g, exp):
    hw = cfg.hw_for_capacity(hw0, g)
    min_pe = max(min(p.pe for p in c) for c in layers)
    if min_pe > hw.max_pe:
        return None
    p = fr.plan_row(layers, hw, exp["reload_mode"] == "pipelined", exp)
    return dict(energy=p.energy, latency=p.latency, resident=bool(p.fits), groups=len(p.groups) if not p.fits else 1)


def cmd_report(a):  # noqa: C901
    cfg = _guard(a.cfg)
    import compare_baselines as cb
    import c3_report as c3
    import fit_report as fr
    import layer_baselines as lb
    from Genetic_Algorithm.baselines import pimdl, tricim_alloc
    from Genetic_Algorithm.ga_optimizer import load_problem_mlir
    exp = cfg.load_experiment()
    ours_dir, base_dir = dirs(a.cfg)
    lb.OUT = base_dir
    t0 = time.time()
    fr.log(f"{a.cfg}: loading our archives from {os.path.relpath(ours_dir, ROOT)}")
    keys_needed = set(fr.unique_shapes(list(MODELS)))
    arc = {k: v for k, v in fr.load_archives(ours_dir, exp).items() if k[0] in keys_needed}
    rows = []
    for m in MODELS:
        files = fr.model_layers(m)
        specs = [load_problem_mlir(f) for f in files]
        keys = [fr.shape_key(s) for s in specs]
        macs = [c3.macs_of(s) for s in specs]
        for sub in fr.SUBSTRATES:
            hw0 = fr.layer_spec(files[0], sub, exp).hw
            layers = [arc[(k, sub)] for k in keys]
            tpl = [c3.tricim_costs(f, sub, exp) for f in files]
            pds = [c3.load(lb.out_path("pimdl", sub, k)) for k in keys]
            for g in exp["capacity_GiB"]:
                fr.log(f"{a.cfg}: {m} {sub} {g:g} GiB")
                hw = cfg.hw_for_capacity(hw0, g)
                row = dict(cfg=a.cfg, model=m, substrate=sub, gib=g, pes_per_bank=hw.pes_per_bank,
                           ours=_ours_plan(fr, cfg, layers, hw0, g, exp))
                recs = [c3.load(lb.out_path("cimwise", sub, k, 0, g)) for k in keys]
                if not all(recs):
                    row["CIMWise"] = dict(error=f"{sum(not r for r in recs)} layers not run")
                elif any(r.get("status") != "ok" for r in recs):
                    row["CIMWise"] = dict(error="a layer has no feasible mapping")
                else:
                    cs = [cb.layer_cost(dict(r, model=m, layer=os.path.basename(f)), sub, g) for r, f in zip(recs, files)]
                    row["CIMWise"] = (dict(energy=sum(c[0] for c in cs), latency=sum(c[1] for c in cs), mode="per layer, reload")
                                      if all(cs) else dict(error="a layer does not fit"))
                if all(pds):
                    cand = [[dict(pe=c["capacity_pes"], energy=c["energy_pj"], latency=c["latency_ns"],
                                  e_filt_once=c["breakdown"]["e_filt_once"], host_bits=c["host_bits"],
                                  array_bits=c["array_bits"], label=c["label"]) for c in d["candidates"]] for d in pds]
                    row["PIM-DL"] = pimdl.plan(cand, hw) or dict(error="a layer has no candidate on this chip")
                else:
                    row["PIM-DL"] = dict(error=f"{sum(not d for d in pds)} layers not run")
                row["TriCIM"] = tricim_alloc.plan(tpl, macs, hw, seed=0) or dict(error="does not fit")
                rows.append(row)
    out = os.path.join(SWEEP, a.cfg, "cell.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out + ".tmp", "w") as f:
        json.dump({"cfg": a.cfg, "arch": os.path.relpath(cfg.ARCH, ROOT), "arch_sha256": cfg._sha(cfg.ARCH),
                   "git": cfg.git_hash(), "ours": os.path.relpath(ours_dir, ROOT),
                   "baselines": os.path.relpath(base_dir, ROOT), "provenance": cfg.provenance(exp),
                   "seconds": time.time() - t0, "rows": rows}, f, indent=1, default=str)
    os.replace(out + ".tmp", out)
    fr.log(f"{a.cfg}: wrote {os.path.relpath(out, ROOT)} in {time.time() - t0:.0f} s")


def _sub(s):
    return "MAGIC" if s == "magic" else "SIM-DRAM"


def cmd_table(a):  # noqa: C901
    cells = {}
    for c in configs():
        fn = os.path.join(SWEEP, name(*c), "cell.json")
        if os.path.exists(fn):
            cells[name(*c)] = json.load(open(fn))
    missing = [name(*c) for c in configs() if name(*c) not in cells]
    caps = sorted({r["gib"] for x in cells.values() for r in x["rows"]}, reverse=True)
    L = ["# P7 hardware sweep: our gain over the best baseline per configuration\n",
         "Tool `tools/hw_sweep.py`. Models ResNet-50 and EfficientNet-B0, seed 0. Baselines as published (D27): "
         "TriCIM (own CiMLoop template + its allocator) and PIM-DL (PACT'21, its candidates + DP), the lowest-energy "
         "baselines against ours at the default hardware (P6c). One factor changed at a time from the default. Ours: "
         "whole model, passes, allocator (D21), GA archive re-run on each configuration. **Gain = best baseline "
         "energy / our energy** (> 1: ours better; best = the baseline with the least energy for that cell); "
         "latency ratio = that baseline's latency / ours. Configuration = channels / rows per PE / input buffer; "
         "every configuration keeps 32 banks per channel, 256 columns per PE, 409.6 bit/ns per channel and the "
         "capacity (PEs per bank follow). Default: ch8_r256_bufon."
         + (f" Not yet run: {', '.join(missing)}." if missing else "") + "\n"]
    summary = []
    for g in caps:
        L.append(f"\n## {g:g} GiB\n")
        L.append("| Configuration | PEs/bank | " + " | ".join(f"{m} {_sub(s)}: gain (best) | latency ratio"
                                                       for m in MODELS for s in ("magic", "majority")) + " | Geomean gain |")
        L.append("|---|---|" + "---|---|" * (2 * len(MODELS)) + "---|")
        for c in configs():
            n = name(*c)
            if n not in cells:
                continue
            cells_txt, gains, ppb = [], [], "-"
            for m in MODELS:
                for s in ("magic", "majority"):
                    r = next((x for x in cells[n]["rows"] if (x["model"], x["substrate"], x["gib"]) == (m, s, g)), None)
                    if not r:
                        cells_txt += ["-", "-"]
                        continue
                    ppb = r["pes_per_bank"]
                    o = r["ours"]
                    bs = [(r[b]["energy"], b) for b in BASELINES if "energy" in (r.get(b) or {})]
                    if not o or not bs:
                        cells_txt += ["ours does not fit" if not o else "no baseline fits", "-"]
                        continue
                    e, b = min(bs)
                    gains.append(e / o["energy"])
                    cells_txt += [f"{e / o['energy']:.2f} ({b})", f"{r[b]['latency'] / o['latency']:.2f}"]
                    summary.append(dict(cfg=n, gib=g, model=m, substrate=s, best=b, gain=e / o["energy"],
                                        latency_ratio=r[b]["latency"] / o["latency"], ours=o,
                                        baselines={k: r.get(k) for k in BASELINES}))
            gm = (lambda xs: __import__("math").exp(sum(map(__import__("math").log, xs)) / len(xs)))(gains) if gains else None
            star = " **(default)**" if c == DEFAULT else ""
            L.append(f"| {n}{star} | {ppb} | " + " | ".join(cells_txt) + f" | {gm:.3f} |" if gm else
                     f"| {n}{star} | {ppb} | " + " | ".join(cells_txt) + " | - |")
    md = "\n".join(L) + "\n"
    for fn, text in ((os.path.join(SWEEP, "sweep.md"), md),
                     (os.path.join(SWEEP, "sweep.json"), json.dumps({"rows": summary}, indent=1, default=str))):
        with open(fn + ".tmp", "w") as f:
            f.write(text)
        os.replace(fn + ".tmp", fn)
    print(md)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("make")
    sp.add_parser("table")
    for nm in ("ours", "base", "report"):
        q = sp.add_parser(nm)
        q.add_argument("--cfg", required=True)
        q.add_argument("--procs", type=int, default=os.cpu_count())
        q.add_argument("--task", default="0/1")
    a = ap.parse_args()
    {"make": cmd_make, "table": cmd_table, "ours": cmd_ours, "base": cmd_base, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
