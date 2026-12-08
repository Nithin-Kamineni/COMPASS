"""Session C3 baselines run as published (D27): CIMWise (P6c-1) and PIM-DL (P6c-3) per layer.

D27: a baseline gets none of our contributions (no weight-stationary passes, no whole-model
allocator of ours). So, unlike the shared harness (``baselines/search_common.run_method``, which
adds pass variants and feeds our allocator), the methods here run on our layer spec **without
passes** and return their own mapping:
  * CIMWise: one search per (layer shape, substrate, chip capacity, seed) at the chip's PE limit,
    equal budget = the distinct evaluations of our archive for the shape (D22), objective energy
    + the layer's weight load (D23; it reloads every layer). Its result = the best mapping it evaluated. As published it compiles layer by layer
    and loads each layer's weights before the layer (every inference).
  * PIM-DL: its candidate layouts per layer shape (deterministic, no seed); the model-level
    choice is its own DP (``pimdl.plan``) at report time.
Every file records the git hash and the resolved knobs (``config.provenance``).

From GA-Mapping/:
    python3 tools/layer_baselines.py jobs --method cimwise              # count
    sbatch --array=0-39 tools/submit_layer_baselines.sh cimwise          # run on rewetz-b
    python3 tools/layer_baselines.py run --method pimdl --procs 8       # small: candidates only
Report: tools/c3_report.py.

Jobs: the 11 non-BERT pilot layers (``pilot_baselines.PILOT``) x both substrates x 5 seeds, and
every unique shape of the non-BERT models at seed 0 (BERT is left out for now, as in session C),
each at every capacity of experiment.json (CIMWise; PIM-DL's candidates do not depend on it).
Output: ``results_rev1/c3/<method>/s<seed>/<gib>GiB/<sub>__<sha1(key)[:16]>.json``
(PIM-DL: ``results_rev1/c3/pimdl/<sub>__...json``).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import replace
from multiprocessing import Pool

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))

import fit_report as fr  # noqa: E402
import pilot_baselines as pb  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm import cost_model as cm  # noqa: E402
from Genetic_Algorithm.baselines import search_common as sc  # noqa: E402
from Genetic_Algorithm.ga_optimizer import PENALTY_FIT, evaluate_full, load_problem_mlir  # noqa: E402

OUT = os.path.join(ROOT, "results_rev1", "c3")
OURS = os.path.join(ROOT, "results_rev1", "archives_p3b_ga1024")
EXCLUDE = ("bert",)
MODELS = [m for m in fr.MODELS if m not in EXCLUDE]
SEEDS = range(5)
TRICIM_SEEDS = range(3)
log = fr.log


def spec_for(path, sub, exp, gib=None):
    """Our layer spec (row budget of the experiment) without passes, on the chip of ``gib`` GiB."""
    s = fr.layer_spec(path, sub, dict(exp, passes=False))
    if gib is not None:
        hw = cfg.hw_for_capacity(s.hw, gib)
        s = replace(s, hw=hw, pe_budget=hw.max_pe)
    return s


def record(spec, g, **extra):
    """Result row of one mapping: what tools/compare_baselines.layer_cost reads, plus the counts."""
    ev = evaluate_full(spec, g)
    c = ev.counts
    host_bits = 0.0 if c.operands_are_activations else float(cm._host_bits(c.bits_filt, c.unique_filt_bits, spec.hw))
    array_bits = 0.0 if c.operands_are_activations else float(c.bits_filt)
    return dict(genome=list(g), feasible=ev.feasible, energy_pj=ev.breakdown.total,
                latency_ns=ev.breakdown.latency, latency_with_intra_ns=ev.breakdown.latency,
                capacity_pes=c.n_pe, breakdown=ev.breakdown.as_dict(), host_bits=host_bits,
                array_bits=array_bits, rows=c.rows_needed, cols=c.col_pe, **extra)


def out_path(method, sub, key, seed=None, gib=None):
    if method == "pimdl":
        return os.path.join(OUT, "pimdl", sc.archive_name(key, sub))
    if method == "tricim":
        return os.path.join(OUT, "tricim", f"s{seed}", sc.archive_name(key, sub))
    return os.path.join(OUT, method, f"s{seed}", f"{gib:g}GiB", sc.archive_name(key, sub))


def all_jobs(method, exp, models=None):
    models = models or MODELS
    pilot = {fr.shape_key(load_problem_mlir(p)): p for p in pb.pilot_paths()
             if os.path.relpath(p, os.path.join(ROOT, "nn_models")).split(os.sep)[0] in models}
    shapes = fr.unique_shapes(models)
    if method == "pimdl":
        return [(method, k, p, s, None, None) for k, p in sorted(shapes.items()) for s in fr.SUBSTRATES]
    if method == "tricim":       # per-layer mapper only; the allocator runs in tools/c3_report.py
        return [(method, k, p, s, None, seed) for seed in TRICIM_SEEDS for k, p in sorted(shapes.items())
                for s in fr.SUBSTRATES]
    jobs = []
    for seed in SEEDS:
        for k, p in sorted(pilot.items()):
            for s in fr.SUBSTRATES:
                for g in exp["capacity_GiB"]:
                    jobs.append((method, k, p, s, g, seed))
    for k, p in sorted(shapes.items()):
        if k in pilot:
            continue
        for s in fr.SUBSTRATES:
            for g in exp["capacity_GiB"]:
                jobs.append((method, k, p, s, g, 0))
    return jobs


def _write(fn, d):
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    with open(fn + ".tmp", "w") as f:
        json.dump(d, f)
    os.replace(fn + ".tmp", fn)
    return fn


def run_job(job, exp=None, ours=OURS):
    method, key, path, sub, gib, seed = job
    exp = exp or cfg.load_experiment()
    fn = out_path(method, sub, key, seed, gib)
    if os.path.exists(fn):
        return fn
    t0 = time.time()
    base = dict(key=key, layer=os.path.relpath(path, ROOT), substrate=sub, method=method)
    if method == "pimdl":
        from Genetic_Algorithm.baselines import pimdl
        spec = spec_for(path, sub, exp)
        cands = [record(spec, g, label=lab) for lab, g in pimdl.candidates(spec)]
        return _write(fn, dict(base, candidates=cands, settings=pimdl.SETTINGS, seconds=time.time() - t0,
                               provenance=cfg.provenance(dict(exp, passes=False), spec.hw)))
    if method == "tricim":
        from Genetic_Algorithm.baselines import tricim_alloc
        spec = spec_for(path, sub, exp, cfg.load_experiment()["capacity_GiB"][0])
        pts = tricim_alloc.layer_points(spec, seed, int(exp["budget_steps"]))
        return _write(fn, dict(base, seed=seed, points=[dict(pe_limit=a, evals=b, genome=g, point=p)
                                                         for a, b, g, p in pts],
                               settings=tricim_alloc.SETTINGS, seconds=time.time() - t0,
                               provenance=cfg.provenance(dict(exp, passes=False), spec.hw)))
    mod = sc.load_method(method)
    spec = replace(spec_for(path, sub, exp, gib), objective=mod.OBJECTIVE)
    budget = sc.our_evals(ours, key, sub)
    log(f"{method} s{seed} {gib:g}GiB {sub} {os.path.basename(path)}: budget {budget} evals")
    fit = sc.BudgetFitness(spec, budget, graded=getattr(mod, "GRADED", True))
    import random
    rng = random.Random(sc.method_seed(seed, 0))
    try:
        out = mod.search(spec, fit, rng)
        stopped = "method"
    except sc.Exhausted:
        out = []
        stopped = "budget"
    # the method's result = the best mapping it evaluated (its own best-so-far)
    if not fit.cache:
        raise SystemExit(f"{method}: no evaluation for {path} {sub} (budget {budget})")
    best = min(fit.cache.items(), key=lambda kv: kv[1])
    status = "ok" if best[1] < PENALTY_FIT else "no_feasible"
    rec = record(spec, best[0], status=status)
    log(f"{method} s{seed} {gib:g}GiB {sub} {os.path.basename(path)}: {fit.evals} evals, {fit.calls} calls, "
        f"{stopped}, {time.time() - t0:.0f} s")
    return _write(fn, dict(base, **rec, gib=gib, seed=seed, evals=fit.evals, calls=fit.calls, budget=budget,
                           budget_source=os.path.relpath(ours, ROOT), stopped_by=stopped,
                           returned=[list(g) for g in out], seconds=time.time() - t0,
                           settings=dict(method=mod.NAME, objective=mod.OBJECTIVE, **mod.SETTINGS),
                           provenance=cfg.provenance(dict(exp, passes=False), spec.hw)))


def _run(job):
    return run_job(job)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("jobs", "run"))
    ap.add_argument("--method", required=True)
    ap.add_argument("--task", default="0/1")
    ap.add_argument("--procs", type=int, default=os.cpu_count())
    ap.add_argument("--models", default="", help="comma-separated subset (default: every non-BERT model), "
                    "e.g. resnet50,efficientnet_b0 for quick rounds while methods change")
    a = ap.parse_args()
    exp = cfg.load_experiment()
    jobs = all_jobs(a.method, exp, a.models.split(",") if a.models else None)
    todo = [j for j in jobs if not os.path.exists(out_path(j[0], j[3], j[1], j[5], j[4]))]
    if a.cmd == "jobs":
        print(f"{len(jobs)} jobs, {len(todo)} not done")
        return
    i, n = (int(x) for x in a.task.split("/"))
    # slice the full job list (not ``todo``): array tasks start at different times, and a list of
    # unfinished jobs would differ between them; finished jobs are skipped inside run_job
    mine = [j for j in jobs[i::n] if j in todo]
    log(f"task {i}/{n}: {len(mine)} jobs on {a.procs} processes")
    with Pool(a.procs) as pool:
        for fn in pool.imap_unordered(_run, mine):
            log(f"wrote {os.path.relpath(fn, ROOT)}")


if __name__ == "__main__":
    main()
