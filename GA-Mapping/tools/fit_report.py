"""Fit report: per-layer archives -> whole-model allocation at each capacity of experiment.json.

From GA-Mapping/:
    python3 tools/fit_report.py archive --shard 0/16 --procs 8 --out results_rev1/archives_p3b
    python3 tools/fit_report.py report --archives results_rev1/archives_p3b --json out.json > out.md
    python3 tools/fit_report.py archive --method random_map --seed 0 \
        --ours results_rev1/archives_p3b_ga1024 --out results_rev1/archives_random_map_s0

Every knob comes from data_config/experiment.json (Genetic_Algorithm/config.py); ``--set k=v``
overrides one knob (JSON value) and is recorded.

``archive``: for every unique layer shape (F8: layers with the same kernel, bounds, stride,
dilation and operand kind share one search) and substrate, run the GA (``GAConfig`` defaults, P2)
at PE budgets chip >> k, k = 0 .. budget_steps-1, keeping the non-dominated (energy, energy +
weight load, PEs, latency) archive of all of them; with passes (P3b) every archived mapping is
then expanded into its pass variants (same energy, fewer PEs, more time). Row budget =
numRowPhysical - the rows our scheduler reserves.
``archive --method <name>`` (P6a-6): a search baseline (``Genetic_Algorithm/baselines/<name>.py``)
through the shared harness ``baselines/search_common.py`` instead of our GA: same shapes, spec,
PE budgets and archive rule, equal budget = the ``evals`` of our archive file in ``--ours`` (D22).
``--method ga`` (default) is our GA, unchanged.
``report``: allocate each model (allocator.plan_model: allocator_objective, t_mode, max_T) at
every capacity; layer groups (fallback) with pipelined reload for ours and sequential reload
(baselines, D14).
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import math
import os
import sys
import time
from dataclasses import replace
from multiprocessing import Pool

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from Genetic_Algorithm import allocator as al  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm import cost_model as cm  # noqa: E402
from Genetic_Algorithm.ga_optimizer import (  # noqa: E402
    GAConfig, GAStats, apply_arch_from_file, load_problem_mlir, pass_variants, run_ga, with_num_row,
    with_passes,
)
from Genetic_Algorithm.mlir_parser import layer_sort_key  # noqa: E402
from Genetic_Algorithm.ga_optimizer import archive_point, evaluate_full, expand_archive  # noqa: E402

ARCH = cfg.ARCH
MODELS = ["alexnet", "vgg16", "resnet50", "resnet152", "mobilenet_v2", "efficientnet_b0", "unet", "bert"]
SUBSTRATES = ("magic", "majority")
# knobs that change what an archive contains (checked when archives are loaded)
ARCHIVE_KNOBS = ("passes", "max_T", "scheduler", "reserved_rows", "budget_steps")
LEGACY_ROWS = 240  # fact about results_rev1/archives_v2 (pre-P3b files carry no provenance), not a knob


def layer_spec(path, sub, exp):
    """The layer's ProblemSpec under the experiment's row budget and pass setting."""
    s = with_num_row(apply_arch_from_file(load_problem_mlir(path), ARCH, sub), cfg.row_budget(exp, sub))
    return with_passes(s, exp["passes"], cfg.max_T(exp)) if exp["passes"] else s


def model_layers(model: str):
    fs = glob.glob(os.path.join(ROOT, "nn_models", model, "single_layers", "65536banks", "*.mlir"))
    return sorted(fs, key=layer_sort_key)


def shape_key(spec) -> str:
    return json.dumps([spec.kernel, list(spec.problem), list(spec.stride), list(spec.dilation),
                       spec.depthwise, spec.operands_are_activations])


def unique_shapes(models=None):
    shapes = {}
    for m in (models or MODELS):
        for f in model_layers(m):
            s = load_problem_mlir(f)
            shapes.setdefault(shape_key(s), f)
    return shapes


def _ga_unit(args):
    """One GA run of an archive: (layer, substrate, budget k, restart r) -> archived genomes."""
    path, sub, exp, k, r = args
    spec = layer_spec(path, sub, exp)
    nb = int(exp["budget_steps"])
    st_ = GAStats()
    run_ga(replace(spec, pe_budget=max(1, spec.hw.max_pe >> k)), GAConfig(seed=k + r * nb),
           stats=st_, keep_archive=True)
    return [list(g) for g in st_.archive], st_.evals


def archive_job(args, pool=None):
    """Archive of one unique shape and substrate: GA at PE budgets chip >> k (k < budget_steps),
    GAConfig().restarts independent runs per budget (seeds k + r * budget_steps), merged and
    expanded into pass variants. The 13 x restarts GA runs go to ``pool`` when given."""
    key, path, sub, out, exp = args
    fn = os.path.join(out, f"{sub}__{hashlib.sha1(key.encode()).hexdigest()[:16]}.json")
    if os.path.exists(fn):
        return fn
    spec = layer_spec(path, sub, exp)
    merged = {}
    t0 = time.time()
    evals = 0
    from Genetic_Algorithm.ga_optimizer import archive_add, evaluate_full
    units = [(path, sub, exp, k, r) for k in range(int(exp["budget_steps"]))
             for r in range(GAConfig().restarts)]
    log(f"{sub} {os.path.basename(path)}: {len(units)} GA runs")
    for n_done, (gs, ev) in enumerate(pool.imap(_ga_unit, units) if pool else map(_ga_unit, units), 1):
        if n_done % 5 == 0 or n_done == len(units):
            log(f"{sub} {os.path.basename(path)}: {n_done}/{len(units)} GA runs, {time.time() - t0:.0f} s")
        evals += ev
        for g in gs:
            archive_add(merged, tuple(g), evaluate_full(spec, g))
    n_var = expand_archive(spec, merged) if exp["passes"] else 0
    d = {"key": key, "layer": os.path.relpath(path, ROOT), "substrate": sub,
         "archive": [[list(g), list(v)] for g, v in merged.items()],
         "evals": evals, "pass_variants_evaluated": n_var, "seconds": time.time() - t0,
         "ga": GAConfig().__dict__, "provenance": cfg.provenance(exp, spec.hw)}
    with open(fn + ".tmp", "w") as f:
        json.dump(d, f)
    os.replace(fn + ".tmp", fn)
    return fn


def method_job(args):
    """Archive of one unique shape and substrate by a search baseline (P6a-6): the shared harness
    at every PE budget with our evaluation count (D22). Same file format as ``archive_job``."""
    key, path, sub, out, exp, method, seed, ours = args
    from Genetic_Algorithm.baselines import search_common as sc
    fn = os.path.join(out, sc.archive_name(key, sub))
    if os.path.exists(fn):
        return fn
    spec = layer_spec(path, sub, exp)
    mod = sc.load_method(method)
    total = sc.our_evals(ours, key, sub)
    log(f"{method} s{seed} {sub} {os.path.basename(path)}: budget {total} evals")
    arc, info = sc.run_method(method, spec, total, int(exp["budget_steps"]), seed, log=log)
    return sc.write_archive(
        fn, key=key, layer=os.path.relpath(path, ROOT), sub=sub, archive=arc, evals=info["evals"],
        seconds=info["seconds"],
        settings=dict(method=method, objective=mod.OBJECTIVE, seed=seed, **mod.SETTINGS),
        provenance=cfg.provenance(exp, spec.hw),
        extra={"pass_variants_evaluated": info["pass_variants_evaluated"], "method": method,
               "seed": seed, "budget": info["budget"], "budget_source": os.path.relpath(ours, ROOT),
               "evals_per_budget": info["evals_per_budget"], "stopped_by": info["stopped_by"]})


def cmd_archive(a):
    """F8: one archive per unique layer shape (shapes repeated across layers and models are
    searched once; ``report`` maps every layer to its shape's archive). Shard i/n takes every
    n-th (shape, substrate) job; inside a job our GA runs use ``--procs`` processes; a baseline
    (``--method``) runs one job per process."""
    exp = experiment(a)
    shapes = unique_shapes(a.models.split(",") if a.models else None)
    i, n = (int(x) for x in a.shard.split("/"))
    os.makedirs(a.out, exist_ok=True)
    if a.method != "ga":
        if not a.ours:
            raise SystemExit("--method needs --ours (our archive directory: the budget, D22)")
        jobs = [(k, p, s, a.out, exp, a.method, a.seed, a.ours)
                for k, p in sorted(shapes.items()) for s in SUBSTRATES][i::n]
        with Pool(a.procs) as pool:
            for fn in pool.imap_unordered(method_job, jobs):
                print(fn, flush=True)
        return
    jobs = [(k, p, s, a.out, exp) for k, p in sorted(shapes.items()) for s in SUBSTRATES]
    jobs = jobs[i::n]
    with Pool(a.procs) as pool:
        for j in jobs:
            print(archive_job(j, pool), flush=True)


def load_archives(d, exp):  # noqa: C901
    """Archives of directory ``d``, re-evaluated with the current cost model / dram.json. The
    archive-shaping knobs recorded in each file must equal ``exp``'s; files without provenance
    (results_rev1/archives_v2, before P3b) are option A at the default row budget and load only
    with passes off."""
    arc = {}
    for fn in glob.glob(os.path.join(d, "*.json")):
        x = json.load(open(fn))
        if "imports" in x:
            # converted bank-level baseline mappings (OptiPIM, ASIC, HEUR; P6a-4): re-scored with
            # the current cost model + their inter-subarray copies, then the same pass loop
            from Genetic_Algorithm.baselines.import_optipim import rule2_archive
            spec = layer_spec(os.path.join(ROOT, x["layer"]), x["substrate"], exp)
            sub_cfg = json.load(open(ARCH))["substrates"][x["substrate"]]
            arc[(x["key"], x["substrate"])] = al.points_from_archive(
                rule2_archive(spec, x["imports"], sub_cfg, cfg.max_T(exp)))
            continue
        rec = (x.get("provenance") or {}).get("experiment")
        if rec is None:
            if exp["passes"] or cfg.row_budget(exp, x["substrate"]) != LEGACY_ROWS:
                raise SystemExit(f"{fn}: pre-P3b archive (option A, {LEGACY_ROWS} rows) does not match the "
                                 f"requested knobs (passes={exp['passes']})")
        else:
            bad = [k for k in ARCHIVE_KNOBS if k not in ("budget_steps", "max_T", "reserved_rows") and rec[k] != exp[k]]
            # only the rows this file's substrate and scheduler reserve matter (a scheduler added to
            # the table, e.g. MAPSIM in session C4, does not invalidate the other archives)
            if rec["reserved_rows"][x["substrate"]][rec["scheduler"]] != exp["reserved_rows"][x["substrate"]][exp["scheduler"]]:
                bad.append("reserved_rows")
            # an archive built with a T limit cannot serve a larger (or no) limit; the allocator
            # applies a smaller max_T by dropping points
            if rec["max_T"] is not None and (exp["max_T"] is None or exp["max_T"] > rec["max_T"]):
                bad.append("max_T")
            if bad:
                raise SystemExit(f"{fn}: archive built with different {bad}")
        # genomes index the choice lists the archive was built with (its own max_T)
        spec = layer_spec(os.path.join(ROOT, x["layer"]), x["substrate"],
                          dict(exp, max_T=rec["max_T"]) if rec else exp)
        if exp["passes"] and exp["max_T"] is not None:
            # max_T ablation: re-expand every archived mapping into its pass variants with
            # T <= max_T (the unlimited archive may have pruned them: a variant with more
            # passes and the same latency dominates on SIM-DRAM)
            from Genetic_Algorithm.ga_optimizer import method_archive
            a2 = method_archive(spec, [g for g, _v in x["archive"]], cfg.max_T(exp))
            arc[(x["key"], x["substrate"])] = al.points_from_archive(a2)
            continue
        arc[(x["key"], x["substrate"])] = al.points_from_archive(
            {tuple(g): archive_point(evaluate_full(spec, g)) for g, _v in x["archive"]})
    return arc


def log(msg):
    """Progress line on stderr (the job log), flushed at once, so a stuck job is visible."""
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", file=sys.stderr, flush=True)


def plan_row(layers, hw_, pipelined, exp):
    return al.plan_model(layers, hw_, pipelined=pipelined, objective=exp["allocator_objective"],
                         latency_limit=exp["latency_limit_ns"], t_mode=exp["t_mode"],
                         max_T=cfg.max_T(exp), energy_tolerance=float(exp["energy_tolerance"]))


def cmd_report(a):
    exp = experiment(a)
    arc = load_archives(a.archives, exp)
    total_layers = sum(len(model_layers(m)) for m in MODELS)
    caps = list(exp["capacity_GiB"])
    print(f"# Fit report\n\nLayers: {total_layers} in {len(MODELS)} models; unique shapes: "
          f"{len(unique_shapes())} (F8). Archives: `{os.path.relpath(a.archives, ROOT)}`. Knobs: "
          f"`{json.dumps({k: exp[k] for k in cfg.KNOBS if k != 'reserved_rows'})}`. dram.json "
          f"inputBuffer = {json.load(open(ARCH)).get('inputBuffer')}.\n")
    print("| Model | Substrate | Weights (MB, 16-bit) | " + " | ".join(f"{g:g} GiB" for g in caps) + " |")
    print("|---|---|---|" + "---|" * len(caps))
    rows = []
    for m in (a.models.split(",") if a.models else MODELS):
        for sub in SUBSTRATES:
            hw0 = layer_spec(model_layers(m)[0], sub, exp).hw
            layers, wbits = [], 0
            for f in model_layers(m):
                s = load_problem_mlir(f)
                pts = arc.get((shape_key(s), sub))
                if pts is None:
                    raise SystemExit(f"missing archive for {f} {sub}")
                layers.append(pts)
                if not s.operands_are_activations:
                    c = cm.layer_counts(s.kernel, s.problem, [(b, 1, 1) for b in s.problem],
                                        (3, 3, 3, 3) if s.kernel == "conv2d" else None,
                                        stride=s.stride, dilation=s.dilation, data_width=hw0.data_width,
                                        depthwise=s.depthwise)
                    wbits += c.unique_filt_bits
            best_sum = sum(min(p.energy for p in c) for c in layers)
            min_pe = max(min((p.pe for p in c if cfg.max_T(exp) is None or p.passes <= cfg.max_T(exp)),
                             default=float("inf")) for c in layers)
            row = dict(model=m, substrate=sub, weights_bits=wbits, best_sum=best_sum,
                       min_layer_pe=min_pe, provenance=cfg.provenance(exp, hw0), plans={})
            cells = []
            for g in caps:
                t_case = time.time()
                log(f"{m} {sub} {g:g} GiB: allocating {len(layers)} layers")
                hw_ = cfg.hw_for_capacity(hw0, g)
                if min_pe > hw_.max_pe:
                    row["plans"][str(g)] = None
                    cells.append(f"no layer mapping fits ({min_pe:,} PEs needed)" if min_pe != float("inf")
                                 else "a layer has no mapping within max_T on the chip")
                    continue
                ours = plan_row(layers, hw_, exp["reload_mode"] == "pipelined", exp)
                seq = ours if ours.fits else plan_row(layers, hw_, False, exp)
                row["plans"][str(g)] = dict(ours=ours.__dict__, sequential=seq.__dict__,
                                            pes_per_bank=hw_.pes_per_bank, max_pe=hw_.max_pe)
                log(f"{m} {sub} {g:g} GiB: done in {time.time() - t_case:.0f} s "
                    f"({'resident' if ours.fits else f'{len(ours.groups)} groups'}; {ours.notes})")
                T = [t for t in ours.passes]
                tdesc = (f"T>1 on {sum(t > 1 for t in T)}/{len(T)} layers, max T {max(T)}"
                         + (f", uniform T {ours.fixed_T}" if ours.fixed_T else ""))
                if ours.fits:
                    cells.append(f"resident, {ours.pe_used:,} PEs ({100 * ours.pe_used / hw_.max_pe:.0f}%), "
                                 f"E {ours.energy / best_sum:.3f}x opt, {ours.latency / 1e6:.2f} ms; {tdesc}")
                else:
                    hid = 100 * (1 - ours.latency / ours.latency_sequential)
                    cells.append(f"{len(ours.groups)} groups, reload {ours.reload_bits / 8e6:.0f} MB/inf link, "
                                 f"{ours.reload_array_bits / 8e6:.0f} MB/inf into arrays "
                                 f"(+{100 * ours.e_reload / (ours.energy - ours.e_reload):.0f}% energy), "
                                 f"{ours.latency / 1e6:.2f} ms, {hid:.0f}% hidden; {tdesc}")
            print(f"| {m} | {sub} | {wbits / 8 / 1e6:.1f} | " + " | ".join(cells) + " |")
            rows.append(row)
    if a.json:
        with open(a.json + ".tmp", "w") as f:
            json.dump(rows, f, indent=1, default=str)
        os.replace(a.json + ".tmp", a.json)


def experiment(a):
    over = {}
    for kv in a.set or []:
        k, v = kv.split("=", 1)
        over[k] = json.loads(v)
    return cfg.load_experiment(a.experiment, over)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("archive")
    r.add_argument("--shard", default="0/1")
    r.add_argument("--procs", type=int, default=os.cpu_count())
    r.add_argument("--out", required=True)
    r.add_argument("--method", default="ga", help="ga (ours) or a module of Genetic_Algorithm/baselines")
    r.add_argument("--seed", type=int, default=0, help="baseline seed (--method only)")
    r.add_argument("--ours", default="", help="our archive directory: equal budget (--method only)")
    p = sp.add_parser("report")
    p.add_argument("--archives", required=True)
    p.add_argument("--json", default="")
    for q in (r, p):
        q.add_argument("--experiment", default=cfg.EXPERIMENT)
        q.add_argument("--set", action="append", help="override one knob: name=JSON value")
        q.add_argument("--models", default="", help="comma-separated subset of MODELS (default: all)")
    a = ap.parse_args()
    cmd_archive(a) if a.cmd == "archive" else cmd_report(a)


if __name__ == "__main__":
    main()
