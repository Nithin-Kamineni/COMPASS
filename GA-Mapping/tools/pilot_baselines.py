"""P6a-9: pilot of the search baselines and the gap table (gate D26).

Every search baseline (``Genetic_Algorithm/baselines/<name>.py`` on the shared harness) runs
  * the 12 pilot layers (PILOT, below) x both substrates x 5 seeds, and
  * every unique shape of ResNet-50, MobileNet-V2 and BERT x both substrates at seed 0
    (model-level totals),
at the equal budget (D22: our archive's ``evals``). Sessions C2 and C3 add their methods with
``--methods``; finished archives are skipped, so re-running only fills what is missing.

From GA-Mapping/:
    python3 tools/pilot_baselines.py jobs --methods random_map,timeloop_mapper     # count
    sbatch --array=0-63 tools/submit_pilot.sh random_map,timeloop_mapper           # 64 tasks
    python3 tools/pilot_baselines.py report --methods random_map,timeloop_mapper   # gap.md

Output: ``results_rev1/pilot/archives_<method>_s<seed>/`` (fit_report archive format) and
``results_rev1/pilot/gap.md`` (+ ``gap.json``). Ratios are baseline / ours (> 1: ours better):
  energy  = the least energy among the method's archived points (per inference, weights resident);
  latency = the latency of the point the allocator picks for the layer alone on the 8 GiB chip
            (``plan_model``: least latency within ``energy_tolerance`` of the least energy, D21).
Per layer: median, worst (largest ratio) and best (smallest) over the 5 seeds. Model totals: the
whole-model allocation (``plan_model``; baselines sequential reload, D14; ours ``reload_mode``) at
every capacity of experiment.json. Gate D26: a ratio below 1 (energy, or latency) is a case where
the baseline beats ours; the table lists every such case and the session stops and reports them.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics as st
import sys
import time
from multiprocessing import Pool

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))

import fit_report as fr  # noqa: E402
from Genetic_Algorithm import allocator as al  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm.baselines import search_common as sc  # noqa: E402
from Genetic_Algorithm.ga_optimizer import load_problem_mlir  # noqa: E402

# 12 of the 32 bench layers (bench/ga_bench.py), chosen to cover every model but ResNet-152 and
# every operator kind: 1x1, 3x3, strided, depthwise (stride 1 and 2), FC/GEMM, BERT FFN.
PILOT = """
efficientnet_b0/single_layers/65536banks/011_efficientnet_b0_features_3_0_block_1_0.mlir
efficientnet_b0/single_layers/65536banks/041_efficientnet_b0_features_6_2_block_1_0.mlir
resnet50/single_layers/65536banks/layerinfo.resnet50.l22.conv22.linalg.mlir
resnet50/single_layers/65536banks/layerinfo.resnet50.l27.conv27.linalg.mlir
resnet50/single_layers/65536banks/layerinfo.resnet50.l45.conv45.linalg.mlir
vgg16/single_layers/65536banks/layerinfo.vgg16.l11.conv11.linalg.mlir
vgg16/single_layers/65536banks/layerinfo.vgg16.l15.fc2.linalg.mlir
mobilenet_v2/single_layers/65536banks/009_mobilenet_v2_features_3_conv_2.mlir
alexnet/single_layers/65536banks/layerinfo.alexnet.l2.conv2.linalg.mlir
alexnet/single_layers/65536banks/layerinfo.alexnet.l5.fc0.linalg.mlir
unet/single_layers/65536banks/layerinfo.unet.l14.conv14.linalg.mlir
bert/single_layers/65536banks/layerinfo.bert.l11.fc11.linalg.mlir
""".split()
SEEDS = range(5)
MODELS = ["resnet50", "mobilenet_v2", "bert"]
OURS = "results_rev1/archives_p3b_ga1024"
OUT = os.path.join(ROOT, "results_rev1", "pilot")
log = fr.log


def pilot_paths():
    return [os.path.join(ROOT, "nn_models", p) for p in PILOT]


def all_jobs(methods, exp, ours):
    """(key, path, sub, out, exp, method, seed, ours) for fit_report.method_job, pilot layers
    first (all seeds), then the model shapes at seed 0."""
    pilot = {fr.shape_key(load_problem_mlir(p)): p for p in pilot_paths()}
    model = fr.unique_shapes(MODELS)
    jobs = []
    for m in methods:
        for seed in SEEDS:
            for k, p in pilot.items():
                for s in fr.SUBSTRATES:
                    jobs.append((k, p, s, os.path.join(OUT, f"archives_{m}_s{seed}"), exp, m, seed, ours))
        for k, p in sorted(model.items()):
            if k in pilot:
                continue
            for s in fr.SUBSTRATES:
                jobs.append((k, p, s, os.path.join(OUT, f"archives_{m}_s0"), exp, m, 0, ours))
    return jobs


def cmd_jobs(a):
    exp = fr.experiment(a)
    jobs = all_jobs(a.methods.split(","), exp, os.path.join(ROOT, a.ours))
    todo = [j for j in jobs if not os.path.exists(os.path.join(j[3], sc.archive_name(j[0], j[2])))]
    print(f"{len(jobs)} jobs, {len(todo)} not done")


def cmd_run(a):
    exp = fr.experiment(a)
    jobs = all_jobs(a.methods.split(","), exp, os.path.join(ROOT, a.ours))
    i, n = (int(x) for x in a.task.split("/"))
    mine = jobs[i::n]
    log(f"task {i}/{n}: {len(mine)} jobs on {a.procs} processes")
    with Pool(a.procs) as pool:
        for fn in pool.imap_unordered(fr.method_job, mine):
            log(f"wrote {os.path.relpath(fn, ROOT)}")


def _single(pts, hw, exp):
    """Latency of the allocator's choice for one layer alone (``plan_model``)."""
    return fr.plan_row([pts], hw, False, exp).latency


def _model_plan(args):
    who, model, sub, gib, layers, pipelined, exp = args
    hw0 = fr.layer_spec(fr.model_layers(model)[0], sub, exp).hw
    try:
        p = fr.plan_row(layers, cfg.hw_for_capacity(hw0, gib), pipelined, exp)
        return who, model, sub, gib, dict(fits=p.fits, groups=len(p.groups), energy=p.energy,
                                         latency=p.latency)
    except ValueError as e:
        return who, model, sub, gib, dict(error=str(e))


def cmd_report(a):
    exp = fr.experiment(a)
    methods = a.methods.split(",")
    log("loading our archives")
    ours = fr.load_archives(os.path.join(ROOT, a.ours), exp)
    skip = set(a.exclude.split(",")) - {""}
    models = [m for m in MODELS if m not in skip]
    pilot = [(fr.shape_key(load_problem_mlir(p)), p) for p in pilot_paths()
             if os.path.relpath(p, os.path.join(ROOT, "nn_models")).split(os.sep)[0] not in skip]
    hw8 = {s: fr.layer_spec(pilot[0][1], s, exp).hw for s in fr.SUBSTRATES}
    rows, beats, model_jobs = [], [], []
    for m in methods:
        arcs = {}
        for seed in SEEDS:
            d = os.path.join(OUT, f"archives_{m}_s{seed}")
            arcs[seed] = fr.load_archives(d, exp) if os.path.isdir(d) else {}
        for k, p in pilot:
            for s in fr.SUBSTRATES:
                po = ours[(k, s)]
                eo, lo = min(q.energy for q in po), _single(po, hw8[s], exp)
                er, lr, ev, sd = [], [], [], []
                for seed in SEEDS:
                    pb = arcs[seed].get((k, s))
                    if pb is None:
                        continue
                    er.append(min(q.energy for q in pb) / eo)
                    lr.append(_single(pb, hw8[s], exp) / lo)
                    fn = os.path.join(OUT, f"archives_{m}_s{seed}", sc.archive_name(k, s))
                    ev.append(json.load(open(fn))["evals"])
                    sd.append(seed)
                r = dict(method=m, layer=os.path.basename(p), substrate=s, seeds=len(er),
                         energy=er, latency=lr, evals=ev, seed_ids=sd)
                rows.append(r)
                for seed, e, l in zip(sd, er, lr):
                    if e < 1 - 1e-9 or l < 1 - 1e-9:
                        beats.append(dict(method=m, layer=r["layer"], substrate=s, seed=seed,
                                          energy_ratio=e, latency_ratio=l))
        # model totals (seed 0)
        for model in models:
            for s in fr.SUBSTRATES:
                keys = [(fr.shape_key(load_problem_mlir(f)), s) for f in fr.model_layers(model)]
                if not all(kk in arcs[0] for kk in keys):
                    continue
                for gib in exp["capacity_GiB"]:
                    model_jobs.append((m, model, s, gib, [arcs[0][kk] for kk in keys], False, exp))
                    model_jobs.append(("ours", model, s, gib, [ours[kk] for kk in keys],
                                       exp["reload_mode"] == "pipelined", exp))
    seen, uniq = set(), []
    for j in model_jobs:
        if j[:4] not in seen:
            seen.add(j[:4])
            uniq.append(j)
    log(f"{len(uniq)} model allocations")
    plans = {}
    with Pool(a.procs) as pool:
        for who, model, s, gib, out in pool.imap_unordered(_model_plan, uniq):
            plans[(who, model, s, gib)] = out
    write_gap(a, exp, methods, rows, beats, plans, models)


def _sub(s):
    return "MAGIC" if s == "magic" else "SIM-DRAM"


def write_gap(a, exp, methods, rows, beats, plans, models):
    L = ["# Pilot gap table (P6a-9, gate D26)\n",
         f"Git `{cfg.git_hash()[:10]}`, dram.json sha256 `{cfg._sha(cfg.ARCH)[:12]}`, ours `{a.ours}`. "
         "Baseline / ours (> 1: ours better). Energy: least-energy archived point. Latency: the "
         "allocator's choice for the layer alone on the 8 GiB chip (least latency within "
         f"{exp['energy_tolerance']:g} of the least energy). Over 5 seeds: median / worst (largest) / "
         "best (smallest). Budget = our evaluation count (D22)."
         + (f" Excluded for now: {a.exclude}." if a.exclude else "") + "\n"]
    for m in methods:
        L.append(f"\n## {m}\n")
        L.append("| Layer | Substrate | Seeds | Energy median | Energy worst | Energy best | Latency median | "
                 "Latency worst | Latency best | Evals (median) |")
        L.append("|---|---|---|---|---|---|---|---|---|---|")
        for r in (x for x in rows if x["method"] == m):
            if not r["seeds"]:
                L.append(f"| {r['layer']} | {_sub(r['substrate'])} | 0 | - | - | - | - | - | - | - |")
                continue
            e, l = r["energy"], r["latency"]
            L.append(f"| {r['layer']} | {_sub(r['substrate'])} | {r['seeds']} | {st.median(e):.3f} | {max(e):.3f} | "
                     f"{min(e):.3f} | {st.median(l):.3f} | {max(l):.3f} | {min(l):.3f} | {int(st.median(r['evals'])):,} |")
        L.append("")
        L.append("| Model | Substrate | " + " | ".join(f"{g:g} GiB: E ratio | {g:g} GiB: latency ratio" for g in exp["capacity_GiB"]) + " |")
        L.append("|---|---|" + "---|---|" * len(exp["capacity_GiB"]))
        for model in models:
            for s in fr.SUBSTRATES:
                cells = []
                for g in exp["capacity_GiB"]:
                    b, o = plans.get((m, model, s, g)), plans.get(("ours", model, s, g))
                    if not b or not o or "error" in b or "error" in o:
                        cells += ["-", "-"]
                        continue
                    cells += [f"{b['energy'] / o['energy']:.3f}", f"{b['latency'] / o['latency']:.3f}"]
                    for kind, ratio in (("energy", b["energy"] / o["energy"]), ("latency", b["latency"] / o["latency"])):
                        if ratio < 1 - 1e-9:
                            beats.append(dict(method=m, layer=f"MODEL {model} {g:g} GiB", substrate=s, seed=0,
                                              energy_ratio=b["energy"] / o["energy"],
                                              latency_ratio=b["latency"] / o["latency"]))
                L.append(f"| {model} | {_sub(s)} | " + " | ".join(cells) + " |")
    L.append("\n## Gate D26: cases where a baseline beats ours\n")
    if not beats:
        L.append("None: every ratio is >= 1.")
    else:
        L.append("| Method | Layer / model | Substrate | Seed | Energy ratio | Latency ratio |")
        L.append("|---|---|---|---|---|---|")
        for b in beats:
            L.append(f"| {b['method']} | {b['layer']} | {_sub(b['substrate'])} | {b['seed']} | "
                     f"{b['energy_ratio']:.4f} | {b['latency_ratio']:.4f} |")
    md = "\n".join(L) + "\n"
    os.makedirs(OUT, exist_ok=True)
    for name, text in (("gap.md", md), ("gap.json", json.dumps(
            {"git": cfg.git_hash(), "provenance": cfg.provenance(exp), "rows": rows, "beats": beats,
             "plans": [dict(who=k[0], model=k[1], substrate=k[2], gib=k[3], **v) for k, v in plans.items()]},
            indent=1))):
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
        q.add_argument("--ours", default=OURS)
        q.add_argument("--procs", type=int, default=os.cpu_count())
        q.add_argument("--models", default="")
        q.add_argument("--exclude", default="", help="models left out of the report, e.g. bert")
        if name == "run":
            q.add_argument("--task", default="0/1")
    a = ap.parse_args()
    {"jobs": cmd_jobs, "run": cmd_run, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
