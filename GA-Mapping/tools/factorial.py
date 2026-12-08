"""P7 factorial (R3.4, session C4): every mapper x every logic scheduler, scored by one cost model.

The reviewer's point (R3.4): the old 30.15% gave our MIP scheduler to ours and CONE to the
baselines. Here every mapper runs under every scheduler. A scheduler enters a mapping only through
the rows it keeps for intermediates in every subarray (``experiment.json`` ``reserved_rows``:
row budget = numRowPhysical - reserved; DC4-2: no MIP re-runs). Schedulers: ESO (our MIP), CONE,
MAPSIM (TCAD'26; its one-array intermediate rows for the 16-bit multiplier, C4-3).

Mappers, all as published (D27) except ours:
  * ours: GA archive + allocator + pipelined reload (``fit_report``);
  * search baselines GAMMA, ARES, MEDEA, Random, Timeloop (``published_baselines``) and CIMWise
    (``layer_baselines``): searched under the scheduler's row budget, equal budget = our
    evaluations for the same shape under the same scheduler (D22);
  * PIM-DL (candidates + its DP), TriCIM (its template + its allocator): at the row budget;
  * imported OptiPIM, ASIC/CoSA, HEUR-1/2: OptiPIM's own mappings, columns stacked over
    subarrays of 256 - reserved data rows (DC4-3; ``rescore_imports.py import --out-dir``).
Hardware: ``ESO_ARCH`` (default data_config/dram.json; the configuration you pick from the sweep).
Imported mappings exist for the default chip only (OptiPIM's ILP ran for it).

Cell directory: ``results_rev1/factorial/<hw>/<scheduler>/``; at the default hardware the ESO cell
reuses the existing results (``archives_p3b_ga1024``, ``published/``, ``c3/``; rule 10).
Capacities: ESO at every capacity of experiment.json; CONE and MAPSIM at the first (headline).
Seed 0 on every unique shape of the 8 models.

From GA-Mapping/:
    bash tools/submit_factorial.sh [CONE MAPSIM ESO]          # ours -> baselines, per scheduler
    python3 tools/factorial.py report                         # -> results_rev1/factorial/<hw>/factorial.{md,csv,json}
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))

import fit_report as fr  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402

SCHEDULERS = ("ESO", "CONE", "MAPSIM")
SEARCH = ("gamma", "ares", "medea", "random_search", "timeloop_mapper")
IMPORTS = {"OptiPIM": "bank", "ASIC/CoSA": "asic_bank", "HEUR-1": "heuristic_1", "HEUR-2": "heuristic_2"}
NAMES = {"gamma": "GAMMA", "ares": "ARES", "medea": "MEDEA", "random_search": "Random",
         "timeloop_mapper": "Timeloop", "cimwise": "CIMWise"}
DEFAULT_ARCH = os.path.join(ROOT, "data_config", "dram.json")
log = fr.log


def hw_name():
    if os.path.abspath(cfg.ARCH) == os.path.abspath(DEFAULT_ARCH):
        return "default"
    return os.path.basename(os.path.dirname(os.path.abspath(cfg.ARCH)))


def is_default():
    return hw_name() == "default"


def experiment(sched):
    return cfg.load_experiment(overrides={"scheduler": sched})


def caps(sched, exp):
    return list(exp["capacity_GiB"]) if sched == "ESO" else [exp["capacity_GiB"][0]]


def cell(sched):
    """dict of directories of one (hardware, scheduler) cell."""
    base = os.path.join(ROOT, "results_rev1", "factorial", hw_name(), sched)
    d = dict(ours=os.path.join(base, "ours"), published=os.path.join(base, "published"),
             c3=os.path.join(base, "c3"), imports=os.path.join(base, "imports"))
    if sched == "ESO" and is_default():
        d.update(ours=os.path.join(ROOT, "results_rev1", "archives_p3b_ga1024"),
                 published=os.path.join(ROOT, "results_rev1", "published"),
                 c3=os.path.join(ROOT, "results_rev1", "c3"))
    return d


def shapes():
    return sorted(fr.unique_shapes().items())


# ------------------------------------------------------------------ steps (one array task each)

def cmd_ours(a):
    from multiprocessing import Pool
    exp = experiment(a.sched)
    out = cell(a.sched)["ours"]
    os.makedirs(out, exist_ok=True)
    jobs = [(k, p, s, out, exp) for k, p in shapes() for s in fr.SUBSTRATES]
    i, n = (int(x) for x in a.task.split("/"))
    with Pool(a.procs) as pool:
        for j in jobs[i::n]:
            print(fr.archive_job(j, pool), flush=True)


def base_jobs(sched, exp):
    """('search', method, key, path, sub, gib) and ('c3', method, key, path, sub, gib)."""
    jobs = []
    for k, p in shapes():
        for s in fr.SUBSTRATES:
            jobs.append(("c3", "pimdl", k, p, s, None))
            for g in caps(sched, exp):
                jobs.append(("c3", "cimwise", k, p, s, g))
                jobs += [("search", m, k, p, s, g) for m in SEARCH]
    return jobs


_SCHED = None


def _setup(sched):
    import layer_baselines as lb
    import published_baselines as pub
    d = cell(sched)
    pub.OUT, pub.OURS_ARCHIVES = d["published"], d["ours"]
    lb.OUT = d["c3"]
    return lb, pub


def _base_run(job):
    kind, m, k, p, s, g = job
    lb, pub = _setup(_SCHED)
    exp = experiment(_SCHED)
    if kind == "search":
        return pub.run_job((m, 0, g, k, p, s, exp))
    return lb.run_job((m, k, p, s, g, 0 if g is not None else None), exp=exp, ours=cell(_SCHED)["ours"])


def cmd_base(a):
    global _SCHED
    from multiprocessing import Pool
    _SCHED = a.sched
    lb, pub = _setup(a.sched)
    exp = experiment(a.sched)
    jobs = base_jobs(a.sched, exp)
    i, n = (int(x) for x in a.task.split("/"))
    mine = jobs[i::n]
    log(f"{hw_name()} {a.sched} task {i}/{n}: {len(mine)} jobs on {a.procs} processes")
    with Pool(a.procs) as pool:
        for fn in pool.imap_unordered(_base_run, mine):
            log(f"wrote {os.path.relpath(fn, ROOT)}")


def cmd_jobs(a):
    exp = experiment(a.sched)
    print(f"{hw_name()} {a.sched}: ours {len(shapes()) * 2} jobs, baselines {len(base_jobs(a.sched, exp))} jobs")


# ------------------------------------------------------------------ report

def _load(fn):
    return json.load(open(fn)) if os.path.exists(fn) else None


def model_cells(sched, exp, arc, model, sub, g):  # noqa: C901
    """{mapper: dict(energy, latency) | dict(error)} for one model, substrate, capacity."""
    import c3_report as c3
    import compare_baselines as cb
    import layer_baselines as lb
    import published_baselines as pub
    from Genetic_Algorithm.baselines import pimdl, tricim_alloc
    from Genetic_Algorithm.ga_optimizer import load_problem_mlir
    lb, pub = _setup(sched)
    files = fr.model_layers(model)
    specs = [load_problem_mlir(f) for f in files]
    keys = [fr.shape_key(s) for s in specs]
    hw0 = fr.layer_spec(files[0], sub, exp).hw
    hw = cfg.hw_for_capacity(hw0, g)
    out = {}
    layers = [arc.get((k, sub)) for k in keys]
    if any(x is None for x in layers):
        out["Ours"] = dict(error=f"{sum(x is None for x in layers)} layers not run")
    elif max(min(p.pe for p in c) for c in layers) > hw.max_pe:
        out["Ours"] = dict(error="a layer does not fit")
    else:
        pl = fr.plan_row(layers, hw, exp["reload_mode"] == "pipelined", exp)
        out["Ours"] = dict(energy=pl.energy, latency=pl.latency, mode="resident" if pl.fits else f"{len(pl.groups)} groups")
    for m in SEARCH:
        xs = [_load(pub.result_path(m, 0, g, k, sub)) for k in keys]
        if not all(xs):
            out[NAMES[m]] = dict(error=f"{sum(not x for x in xs)} layers not run")
        elif not all(x["feasible"] for x in xs):
            out[NAMES[m]] = dict(error="a layer has no feasible mapping")
        else:
            out[NAMES[m]] = dict(energy=sum(x["energy"] for x in xs), latency=sum(x["latency"] for x in xs))
    recs = [_load(lb.out_path("cimwise", sub, k, 0, g)) for k in keys]
    if not all(recs):
        out["CIMWise"] = dict(error=f"{sum(not r for r in recs)} layers not run")
    elif any(r.get("status") != "ok" for r in recs):
        out["CIMWise"] = dict(error="a layer has no feasible mapping")
    else:
        cs = [cb.layer_cost(dict(r, model=model, layer=os.path.basename(f)), sub, g) for r, f in zip(recs, files)]
        out["CIMWise"] = (dict(energy=sum(c[0] for c in cs), latency=sum(c[1] for c in cs)) if all(cs)
                          else dict(error="a layer does not fit"))
    pds = [_load(lb.out_path("pimdl", sub, k)) for k in keys]
    if all(pds):
        cand = [[dict(pe=c["capacity_pes"], energy=c["energy_pj"], latency=c["latency_ns"],
                      e_filt_once=c["breakdown"]["e_filt_once"], host_bits=c["host_bits"],
                      array_bits=c["array_bits"], label=c["label"]) for c in d["candidates"]] for d in pds]
        out["PIM-DL"] = pimdl.plan(cand, hw) or dict(error="a layer has no candidate on this chip")
    else:
        out["PIM-DL"] = dict(error=f"{sum(not d for d in pds)} layers not run")
    tpl = [c3.tricim_costs(f, sub, exp) for f in files]
    out["TriCIM"] = tricim_alloc.plan(tpl, [c3.macs_of(s) for s in specs], hw, seed=0) or dict(error="does not fit")
    if is_default():
        import rescore_imports as ri
        for nm, meth in (("OptiPIM", "optipim"), ("ASIC/CoSA", "asic"), ("HEUR-1", "heur"), ("HEUR-2", "heur2")):
            fn = ri.jsonl(meth, sub, cell(sched)["imports"])
            if not os.path.exists(fn):
                out[nm] = dict(error="not imported")
                continue
            rows = [r for r in map(json.loads, open(fn)) if r["model"] == model]
            if any(r.get("scheduler") != sched for r in rows):
                raise SystemExit(f"{fn}: imported with another scheduler than {sched} (re-run the import step)")
            ok = [r for r in rows if r["status"] == "ok"]
            if len(ok) < len(rows) or not rows:
                out[nm] = dict(error=f"{len(rows) - len(ok)} layers unmapped")
                continue
            cs = [cb.layer_cost(r, sub, g) for r in ok]
            out[nm] = (dict(energy=sum(c[0] for c in cs), latency=sum(c[1] for c in cs)) if all(cs)
                       else dict(error="does not fit"))
    return out


def cmd_report(a):  # noqa: C901
    rows = []
    for sched in a.scheds.split(","):
        exp = experiment(sched)
        d = cell(sched)
        if not os.path.isdir(d["ours"]):
            log(f"{sched}: no archives yet, skipped")
            continue
        log(f"{sched}: loading our archives {os.path.relpath(d['ours'], ROOT)}")
        arc = fr.load_archives(d["ours"], exp)
        for model in (a.models.split(",") if a.models else fr.MODELS):
            for sub in fr.SUBSTRATES:
                for g in caps(sched, exp):
                    log(f"{sched} {model} {sub} {g:g} GiB")
                    for mapper, v in model_cells(sched, exp, arc, model, sub, g).items():
                        rows.append(dict(hw=hw_name(), scheduler=sched, reserved_rows=exp["reserved_rows"][sub][sched],
                                         model=model, substrate=sub, gib=g, mapper=mapper, **v))
    out = os.path.join(ROOT, "results_rev1", "factorial", hw_name())
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "factorial.csv.tmp"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["hw", "scheduler", "reserved_rows", "model", "substrate", "gib", "mapper",
                                          "energy", "latency", "mode", "error"], extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(os.path.join(out, "factorial.csv.tmp"), os.path.join(out, "factorial.csv"))
    write_md(out, rows)


def _gm(xs):
    xs = [x for x in xs if x and x > 0]
    return math.exp(sum(map(math.log, xs)) / len(xs)) if xs else None


def write_md(out, rows):  # noqa: C901
    """Per scheduler: mapper / ours(ESO) energy and latency per model; then the decomposition of
    our gain over each baseline paired with CONE (the old paper's setting):
    total = B(CONE) / ours(ESO) = mapping [B(ESO) / ours(ESO)] x scheduling [B(CONE) / B(ESO)]."""
    get = {(r["scheduler"], r["model"], r["substrate"], r["gib"], r["mapper"]): r for r in rows}
    head = sorted({r["gib"] for r in rows if r["scheduler"] != "ESO"} or {r["gib"] for r in rows}, reverse=True)[:1]
    mappers = list(dict.fromkeys(r["mapper"] for r in rows))
    L = ["# Factorial: mapper x logic scheduler (R3.4)\n",
         f"Git `{cfg.git_hash()[:10]}`, hardware `{hw_name()}`. Tool `tools/factorial.py` (rules in its docstring). "
         "Every cell uses the same cost model; a scheduler enters through its reserved rows per subarray. Ratios "
         "are against ours with our MIP scheduler (ESO) on the same model, substrate and capacity (> 1: ours better). "
         "Baselines as published (D27).\n"]
    for sched in SCHEDULERS:
        sub_rows = [r for r in rows if r["scheduler"] == sched]
        if not sub_rows:
            continue
        rr = {r["substrate"]: r["reserved_rows"] for r in sub_rows}
        L.append(f"\n## Scheduler {sched} (reserved rows: MAGIC {rr.get('magic')}, SIM-DRAM {rr.get('majority')})\n")
        for g in sorted({r['gib'] for r in sub_rows}, reverse=True):
            L.append(f"\n### {g:g} GiB: energy ratio / latency ratio vs ours (ESO)\n")
            L.append("| Mapper | " + " | ".join(f"{m} {'MAGIC' if s == 'magic' else 'SIM-DRAM'}" for m in fr.MODELS
                                               for s in fr.SUBSTRATES) + " | Geomean energy |")
            L.append("|---|" + "---|" * (2 * len(fr.MODELS) + 1))
            for mp in mappers:
                cells, es = [], []
                for m in fr.MODELS:
                    for s in fr.SUBSTRATES:
                        r, o = get.get((sched, m, s, g, mp)), get.get(("ESO", m, s, g, "Ours"))
                        if not r or r.get("energy") is None:
                            cells.append((r or {}).get("error", "-") if r else "-")
                        elif not o or o.get("energy") is None:
                            cells.append("ours n/a")
                        else:
                            es.append(r["energy"] / o["energy"])
                            cells.append(f"{r['energy'] / o['energy']:.2f} / {r['latency'] / o['latency']:.2f}")
                gm = _gm(es)
                L.append(f"| {mp} | " + " | ".join(cells) + (f" | {gm:.3f} |" if gm else " | - |"))
    if head and any(r["scheduler"] == "CONE" for r in rows):
        g = head[0]
        L.append(f"\n## Decomposition at {g:g} GiB: baseline with CONE vs ours with our MIP\n")
        L.append("Geomean over models and substrates. total = B(CONE) / ours(ESO); mapping = B(ESO) / ours(ESO) "
                 "(same scheduler); scheduling = B(CONE) / B(ESO) (same mapper); total = mapping x scheduling. "
                 "Ours with CONE / ours with ESO is the scheduler's effect on our mapper.\n")
        L.append("| Mapper | Total (energy) | Mapping | Scheduling | Total (latency) |")
        L.append("|---|---|---|---|---|")
        for mp in mappers:
            tot, mapg, sch, lat = [], [], [], []
            for m in fr.MODELS:
                for s in fr.SUBSTRATES:
                    bc, be = get.get(("CONE", m, s, g, mp)), get.get(("ESO", m, s, g, mp))
                    o = get.get(("ESO", m, s, g, "Ours"))
                    if not (bc and be and o) or None in (bc.get("energy"), be.get("energy"), o.get("energy")):
                        continue
                    tot.append(bc["energy"] / o["energy"])
                    mapg.append(be["energy"] / o["energy"])
                    sch.append(bc["energy"] / be["energy"])
                    lat.append(bc["latency"] / o["latency"])
            if tot:
                L.append(f"| {mp} | {_gm(tot):.3f} | {_gm(mapg):.3f} | {_gm(sch):.3f} | {_gm(lat):.3f} |")
    md = "\n".join(L) + "\n"
    for fn, text in (("factorial.md", md), ("factorial.json", json.dumps({"git": cfg.git_hash(), "rows": rows},
                                                                         indent=1, default=str))):
        with open(os.path.join(out, fn + ".tmp"), "w") as f:
            f.write(text)
        os.replace(os.path.join(out, fn + ".tmp"), os.path.join(out, fn))
    print(md)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    for nm in ("ours", "base", "jobs"):
        q = sp.add_parser(nm)
        q.add_argument("--sched", required=True, choices=SCHEDULERS)
        q.add_argument("--task", default="0/1")
        q.add_argument("--procs", type=int, default=os.cpu_count())
    r = sp.add_parser("report")
    r.add_argument("--scheds", default=",".join(SCHEDULERS))
    r.add_argument("--models", default="")
    a = ap.parse_args()
    {"ours": cmd_ours, "base": cmd_base, "jobs": cmd_jobs, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
