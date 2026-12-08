"""P6b pilot of the search baselines run as published (D27) and their gap table (gate D26).

Every method (``Genetic_Algorithm/baselines/<name>.py``, run by ``baselines/published.py``):
  * the 12 pilot layers (``pilot_baselines.PILOT``) x both substrates x every capacity of
    experiment.json x 5 seeds, and
  * every unique shape of ResNet-50, MobileNet-V2 and BERT x both substrates x every capacity at
    seed 0 (model totals),
with the equal budget (D22: our archive's ``evals`` for the shape and substrate), passes off, the
whole chip of that capacity, weights loaded before every layer (D27). Finished results are skipped.

From GA-Mapping/:
    python3 tools/published_baselines.py jobs   --methods gamma,ares,medea
    sbatch --array=0-N tools/submit_published.sh gamma,ares,medea
    python3 tools/published_baselines.py report --methods gamma,ares,medea [--exclude bert]

Output: ``results_rev1/published/<method>_s<seed>/<GiB>GiB/<sub>__<sha1(key)[:16]>.json`` and
``results_rev1/published/gap.md`` (+ ``gap.json``). Ratios are baseline / ours (> 1: ours better).
Ours per layer: the allocator's choice for the layer alone on the chip of that capacity
(``plan_model``, weights resident, D21). Ours per model: the default fit report
(``results_rev1/p3b_ga1024/B_<model>.json``), as in ``compare_baselines.py``. Baseline per model:
sum over the model's layers of its per-layer cost (each layer -> its shape's result).
"""
from __future__ import annotations

import argparse
import json
import os
import statistics as st
import sys
from multiprocessing import Pool

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))

import fit_report as fr  # noqa: E402
import pilot_baselines as pl  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm.baselines import published as pb  # noqa: E402
from Genetic_Algorithm.baselines import search_common as sc  # noqa: E402
from Genetic_Algorithm.ga_optimizer import load_problem_mlir  # noqa: E402

SEEDS = range(5)
MODELS = ["resnet50", "mobilenet_v2", "bert"]
# --models / --seeds (first runs, 2026-12-08): only the unique shapes of these models at these
# seeds, no separate pilot list; the report's per-layer rows are the pilot layers that are run.
OURS_ARCHIVES = "results_rev1/archives_p3b_ga1024"
OURS_MODEL = "results_rev1/p3b_ga1024/B_{m}.json"
OUT = os.path.join(ROOT, "results_rev1", "published")
log = fr.log


def result_path(method, seed, gib, key, sub):
    return os.path.join(OUT, f"{method}_s{seed}", f"{gib:g}GiB", sc.archive_name(key, sub))


def all_jobs(methods, exp, models=None, seeds=None):
    """(method, seed, gib, key, path, sub, exp). Default: pilot layers (all seeds) first, then the
    model shapes at seed 0. With ``models``: every unique shape of those models (a shape shared by
    layers or models is one job) at ``seeds``."""
    jobs = []
    if models:
        for m in methods:
            for seed in seeds:
                for k, p in sorted(fr.unique_shapes(models).items()):
                    for s in fr.SUBSTRATES:
                        for g in exp["capacity_GiB"]:
                            jobs.append((m, seed, g, k, p, s, exp))
        return jobs
    pilot = {fr.shape_key(load_problem_mlir(p)): p for p in pl.pilot_paths()}
    model = fr.unique_shapes(MODELS)
    for m in methods:
        for seed in SEEDS:
            for k, p in pilot.items():
                for s in fr.SUBSTRATES:
                    for g in exp["capacity_GiB"]:
                        jobs.append((m, seed, g, k, p, s, exp))
        for k, p in sorted(model.items()):
            if k in pilot:
                continue
            for s in fr.SUBSTRATES:
                for g in exp["capacity_GiB"]:
                    jobs.append((m, 0, g, k, p, s, exp))
    return jobs


def run_job(job):
    method, seed, gib, key, path, sub, exp = job
    fn = result_path(method, seed, gib, key, sub)
    spec0 = fr.layer_spec(path, sub, exp)
    hw = cfg.hw_for_capacity(spec0.hw, gib)
    spec = pb.published_spec(spec0, hw)
    budget = sc.our_evals(os.path.join(ROOT, OURS_ARCHIVES), key, sub)
    fp = pb.fingerprint(method, spec, budget, seed)
    if pb.cached(fn, fp):
        return fn
    log(f"start {method} s{seed} {gib:g}GiB {sub} {os.path.basename(path)}: budget {budget}")
    r = pb.run_published(method, spec, budget, seed, log=log)
    mod = sc.load_method(method)
    r.update(fingerprint=fp, key=key, layer=os.path.relpath(path, ROOT), substrate=sub, capacity_GiB=gib,
             budget_source=OURS_ARCHIVES, settings=dict(method=mod.NAME, **mod.SETTINGS),
             provenance=cfg.provenance(exp, hw), rule="D27: as published, passes off, whole chip, "
             "weights loaded before every layer")
    return pb.write_result(fn, r)


def _sel(a):
    models = [m for m in a.models.split(",") if m] or None
    seeds = [int(x) for x in a.seeds.split(",")] if a.seeds else list(SEEDS)
    return models, seeds


def is_done(job):
    method, seed, gib, key, path, sub, exp = job
    spec0 = fr.layer_spec(path, sub, exp)
    spec = pb.published_spec(spec0, cfg.hw_for_capacity(spec0.hw, gib))
    budget = sc.our_evals(os.path.join(ROOT, OURS_ARCHIVES), key, sub)
    return pb.cached(result_path(method, seed, gib, key, sub), pb.fingerprint(method, spec, budget, seed))


def cmd_jobs(a):
    exp = fr.experiment(a)
    jobs = all_jobs(a.methods.split(","), exp, *_sel(a))
    todo = [j for j in jobs if not is_done(j)]
    print(f"{len(jobs)} jobs, {len(todo)} not done (cache: same shape + same fingerprint = done)")


def cmd_run(a):
    exp = fr.experiment(a)
    jobs = all_jobs(a.methods.split(","), exp, *_sel(a))
    if a.only:
        jobs = [j for j in jobs if os.path.basename(j[4]) == a.only and j[1] == 0][: a.limit or None]
    i, n = (int(x) for x in a.task.split("/"))
    mine = jobs[i::n]
    log(f"task {i}/{n}: {len(mine)} jobs on {a.procs} processes")
    with Pool(a.procs) as pool:
        for fn in pool.imap_unordered(run_job, mine):
            log(f"wrote {os.path.relpath(fn, ROOT)}")


def _ours_layer(args):
    key, sub, gib, pts, exp = args
    hw0 = fr.layer_spec(fr.model_layers("resnet50")[0], sub, exp).hw
    p = fr.plan_row([pts], cfg.hw_for_capacity(hw0, gib), False, exp)
    return (key, sub, gib), (p.energy, p.latency)


def _sub(s):
    return "MAGIC" if s == "magic" else "SIM-DRAM"


def cmd_report(a):  # noqa: C901
    exp = fr.experiment(a)
    methods = a.methods.split(",")
    caps = exp["capacity_GiB"]
    skip = set(a.exclude.split(",")) - {""}
    sel_models, sel_seeds = _sel(a)
    models = [m for m in (sel_models or MODELS) if m not in skip]
    if sel_models:   # per-layer rows: every unique shape of the selected models
        pilot = sorted(fr.unique_shapes(models).items())
    else:
        pilot = [(fr.shape_key(load_problem_mlir(p)), p) for p in pl.pilot_paths()
                 if os.path.relpath(p, os.path.join(ROOT, "nn_models")).split(os.sep)[0] not in skip]
    log("loading our archives")
    ours = fr.load_archives(os.path.join(ROOT, OURS_ARCHIVES), exp)
    with Pool(a.procs) as pool:
        ol = dict(pool.map(_ours_layer, [(k, s, g, ours[(k, s)], exp)
                                         for k, _p in pilot for s in fr.SUBSTRATES for g in caps]))
    rows, beats, model_rows = [], [], []
    for m in methods:
        for k, p in pilot:
            for s in fr.SUBSTRATES:
                for g in caps:
                    eo, lo = ol[(k, s, g)]
                    er, lr, ev, sd, nofeas = [], [], [], [], 0
                    for seed in SEEDS:
                        fn = result_path(m, seed, g, k, s)
                        if not os.path.exists(fn):
                            continue
                        x = json.load(open(fn))
                        if not x["feasible"]:
                            nofeas += 1
                            continue
                        er.append(x["energy"] / eo)
                        lr.append(x["latency"] / lo)
                        ev.append(x["evals"])
                        sd.append(seed)
                    r = dict(method=m, layer=os.path.basename(p), substrate=s, gib=g, seeds=len(er), infeasible=nofeas,
                             energy=er, latency=lr, evals=ev, seed_ids=sd)
                    rows.append(r)
                    for seed, e, l in zip(sd, er, lr):
                        if e < 1 - 1e-9 or l < 1 - 1e-9:
                            beats.append(dict(method=m, layer=r["layer"], substrate=s, gib=g, seed=seed,
                                              energy_ratio=e, latency_ratio=l))
        for model in models:
            for s in fr.SUBSTRATES:
                ourm = {x["substrate"]: x for x in json.load(open(os.path.join(ROOT, OURS_MODEL.format(m=model))))}[s]
                for g in caps:
                    tot_e = tot_l = 0.0
                    missing = infeasible = 0
                    for f in fr.model_layers(model):
                        fn = result_path(m, 0, g, fr.shape_key(load_problem_mlir(f)), s)
                        x = json.load(open(fn)) if os.path.exists(fn) else None
                        if not x:
                            missing += 1
                            continue
                        if not x["feasible"]:
                            infeasible += 1
                            continue
                        tot_e += x["energy"]
                        tot_l += x["latency"]
                    po = ourm["plans"].get(str(g))
                    row = dict(method=m, model=model, substrate=s, gib=g, missing=missing,
                               infeasible=infeasible)
                    if not missing and not infeasible and po:
                        row.update(energy=tot_e, latency=tot_l, ours_energy=po["ours"]["energy"],
                                   ours_latency=po["ours"]["latency"],
                                   energy_ratio=tot_e / po["ours"]["energy"],
                                   latency_ratio=tot_l / po["ours"]["latency"])
                        if row["energy_ratio"] < 1 - 1e-9 or row["latency_ratio"] < 1 - 1e-9:
                            beats.append(dict(method=m, layer=f"MODEL {model}", substrate=s, gib=g, seed=0,
                                              energy_ratio=row["energy_ratio"],
                                              latency_ratio=row["latency_ratio"]))
                    model_rows.append(row)
    write_gap(a, exp, methods, rows, beats, model_rows, models)


def write_gap(a, exp, methods, rows, beats, model_rows, models):
    caps = exp["capacity_GiB"]
    names = {m: sc.load_method(m).NAME for m in methods}
    L = ["# Search baselines as published: pilot gap table (P6b, gate D26)\n",
         f"Git `{cfg.git_hash()[:10]}`, dram.json sha256 `{cfg._sha(cfg.ARCH)[:12]}`. Baselines as published "
         "(D27): own mapping per layer on the whole chip of each capacity, no passes, no allocator, weights "
         "written into the arrays before every layer every inference (energy + `e_filt_once`, latency + load "
         "time). Equal budget: our evaluation count for the shape (D22). Ours: whole model resident; per layer "
         "the allocator's choice for the layer alone, per model `results_rev1/p3b_ga1024/B_<model>.json`. "
         "Ratio = baseline / ours (> 1: ours better); over 5 seeds median / worst (largest) / best (smallest)."
         + (f" Left out for now: {a.exclude}." if a.exclude else "") + "\n"]
    for m in methods:
        L.append(f"\n## {names[m]}\n")
        L.append("| Layer | Substrate | GiB | Seeds | Energy median | Energy worst | Energy best | Latency median | "
                 "Latency worst | Latency best | Evals (median) |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for r in (x for x in rows if x["method"] == m):
            if not r["seeds"]:
                why = f"0 ({r['infeasible']} without a feasible mapping)" if r["infeasible"] else "0"
                L.append(f"| {r['layer']} | {_sub(r['substrate'])} | {r['gib']:g} | {why} | - | - | - | - | - | - | - |")
                continue
            e, l = r["energy"], r["latency"]
            L.append(f"| {r['layer']} | {_sub(r['substrate'])} | {r['gib']:g} | {r['seeds']} | {st.median(e):.3f} | "
                     f"{max(e):.3f} | {min(e):.3f} | {st.median(l):.3f} | {max(l):.3f} | {min(l):.3f} | "
                     f"{int(st.median(r['evals'])):,} |")
        L.append("")
        L.append("| Model | Substrate | " + " | ".join(f"{g:g} GiB: energy ratio | {g:g} GiB: latency ratio" for g in caps) + " |")
        L.append("|---|---|" + "---|---|" * len(caps))
        for model in models:
            for s in fr.SUBSTRATES:
                cells = []
                for g in caps:
                    r = next((x for x in model_rows if (x["method"], x["model"], x["substrate"], x["gib"]) == (m, model, s, g)), None)
                    if not r or "energy_ratio" not in r:
                        why = (f"no feasible mapping for {r['infeasible']} layers" if r and r["infeasible"]
                               else f"n/a ({r['missing']} layers not run)" if r else "-")
                        cells += [why, "-"]
                    else:
                        cells += [f"{r['energy_ratio']:.2f}", f"{r['latency_ratio']:.2f}"]
                L.append(f"| {model} | {_sub(s)} | " + " | ".join(cells) + " |")
    L.append("\n## Gate D26: cases where a baseline beats ours\n")
    if not beats:
        L.append("None: every ratio is >= 1.")
    else:
        L.append("| Method | Layer / model | Substrate | GiB | Seed | Energy ratio | Latency ratio |")
        L.append("|---|---|---|---|---|---|---|")
        for b in beats:
            L.append(f"| {names[b['method']]} | {b['layer']} | {_sub(b['substrate'])} | {b['gib']:g} | {b['seed']} | "
                     f"{b['energy_ratio']:.4f} | {b['latency_ratio']:.4f} |")
    md = "\n".join(L) + "\n"
    os.makedirs(OUT, exist_ok=True)
    for name, text in (("gap.md", md), ("gap.json", json.dumps(
            {"git": cfg.git_hash(), "provenance": cfg.provenance(exp), "rows": rows, "models": model_rows,
             "beats": beats}, indent=1))):
        fn = os.path.join(OUT, name)
        with open(fn + ".tmp", "w") as f:
            f.write(text)
        os.replace(fn + ".tmp", fn)
    print(md)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    for name in ("jobs", "run", "report"):
        q = sp.add_parser(name)
        q.add_argument("--methods", required=True)
        q.add_argument("--experiment", default=cfg.EXPERIMENT)
        q.add_argument("--set", action="append")
        q.add_argument("--procs", type=int, default=os.cpu_count())
        q.add_argument("--exclude", default="", help="models left out of the report, e.g. bert")
        q.add_argument("--models", default="", help="only the unique shapes of these models")
        q.add_argument("--seeds", default="", help="seeds with --models, e.g. 0 (default 0..4)")
        if name == "run":
            q.add_argument("--task", default="0/1")
            q.add_argument("--only", default="", help="smoke: only this layer file, seed 0")
            q.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    {"jobs": cmd_jobs, "run": cmd_run, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
