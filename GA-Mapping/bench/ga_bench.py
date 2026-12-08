"""GA benchmark (rev1 P1/P2): fixed 32 layers x 10 seeds x both substrates, per GA variant.

Run (from GA-Mapping/):
    python3 bench/ga_bench.py run  --variants A,C --shard 0/8 --procs 32 --out bench/out
    python3 bench/ga_bench.py report bench/out [--variants A,C,...]   # prints the markdown table

Every result is the final penalized fitness (energy per inference in pJ, cost_model) of a run.
Metrics, per (layer, substrate): best-known = min over every run of every variant found in the
output directory (including the long reference variant R). gap = final / best-known - 1.
Variants with passes (P3b, ``P`` in a K: combination) search a larger space that contains the
option-A space, so their best-known is the min over both spaces; variants without passes are
measured against the best of the option-A runs only. Row budget, pass setting and max_T come from
data_config/experiment.json (config.py).
  mean run     mean gap over all runs
  median run   median gap over all (layer, substrate, seed) runs
  worst run    max gap
  best of 5    mean over (layer, substrate) of the min gap over seeds 0..4
  within 1%    share of runs with gap <= 1%
  evals        mean distinct genomes evaluated per run (calls in parentheses: with the F7 cache
               repeated genomes are not re-evaluated)
  s/run        mean wall seconds per run
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import statistics as st
import sys
import time
from multiprocessing import Pool

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from Genetic_Algorithm import config as cfgmod  # noqa: E402
from Genetic_Algorithm.ga_optimizer import (  # noqa: E402
    GAConfig, GAStats, PENALTY_FIT, apply_arch_from_file, load_problem_mlir, run_ga, with_passes,
)

ARCH = os.path.join(ROOT, "data_config", "dram.json")

# Same 32 layers as the 2026-12-07 prototype (picked by index from the pre-rev1 file lists).
LAYERS = """
efficientnet_b0/single_layers/65536banks/003_efficientnet_b0_features_1_0_block_2_0.mlir
efficientnet_b0/single_layers/65536banks/011_efficientnet_b0_features_3_0_block_1_0.mlir
efficientnet_b0/single_layers/65536banks/021_efficientnet_b0_features_4_1_block_3_0.mlir
efficientnet_b0/single_layers/65536banks/031_efficientnet_b0_features_5_2_block_0_0.mlir
efficientnet_b0/single_layers/65536banks/041_efficientnet_b0_features_6_2_block_1_0.mlir
efficientnet_b0/single_layers/65536banks/046_efficientnet_b0_features_7_0_block_0_0.mlir
resnet50/single_layers/65536banks/layerinfo.resnet50.l13.conv13.linalg.mlir
resnet50/single_layers/65536banks/layerinfo.resnet50.l22.conv22.linalg.mlir
resnet50/single_layers/65536banks/layerinfo.resnet50.l27.conv27.linalg.mlir
resnet50/single_layers/65536banks/layerinfo.resnet50.l36.conv36.linalg.mlir
resnet50/single_layers/65536banks/layerinfo.resnet50.l45.conv45.linalg.mlir
resnet50/single_layers/65536banks/layerinfo.resnet50.l6.conv6.linalg.mlir
vgg16/single_layers/65536banks/layerinfo.vgg16.l11.conv11.linalg.mlir
vgg16/single_layers/65536banks/layerinfo.vgg16.l15.fc2.linalg.mlir
vgg16/single_layers/65536banks/layerinfo.vgg16.l4.conv4.linalg.mlir
vgg16/single_layers/65536banks/layerinfo.vgg16.l7.conv7.linalg.mlir
mobilenet_v2/single_layers/65536banks/009_mobilenet_v2_features_3_conv_2.mlir
mobilenet_v2/single_layers/65536banks/021_mobilenet_v2_features_7_conv_2.mlir
mobilenet_v2/single_layers/65536banks/031_mobilenet_v2_features_11_conv_0_0.mlir
mobilenet_v2/single_layers/65536banks/046_mobilenet_v2_features_16_conv_0_0.mlir
alexnet/single_layers/65536banks/layerinfo.alexnet.l2.conv2.linalg.mlir
alexnet/single_layers/65536banks/layerinfo.alexnet.l5.fc0.linalg.mlir
unet/single_layers/65536banks/layerinfo.unet.l11.conv11.linalg.mlir
unet/single_layers/65536banks/layerinfo.unet.l14.conv14.linalg.mlir
unet/single_layers/65536banks/layerinfo.unet.l3.conv3.linalg.mlir
bert/single_layers/65536banks/layerinfo.bert.l0.fc0.linalg.mlir
bert/single_layers/65536banks/layerinfo.bert.l11.fc11.linalg.mlir
bert/single_layers/65536banks/layerinfo.bert.l36.fc36.linalg.mlir
bert/single_layers/65536banks/layerinfo.bert.l63.fc63.linalg.mlir
resnet152/single_layers/65536banks/layerinfo.resnet152.l107.conv107.linalg.mlir
resnet152/single_layers/65536banks/layerinfo.resnet152.l30.conv30.linalg.mlir
resnet152/single_layers/65536banks/layerinfo.resnet152.l85.conv85.linalg.mlir
""".split()

SUBSTRATES = ("magic", "majority")
SEEDS = range(10)
EXP = cfgmod.load_experiment()

# pre-rev1 production settings (cli defaults): pop 256, 50 gens, elite 10, k=3, cx 0.85, mut 0.12
BASE = dict(population=256, generations=50, elite=10, tournament_k=3, crossover_rate=0.85,
            mutation_rate=0.12, mutation_rate_start=0.12, immigration_rate=0.8,
            # every operator flag explicit, so the table does not depend on GAConfig defaults
            factor_move_rate=0.0, repair=False, seeded_init=False, local_search_evals=0,
            stall_generations=0, graded_penalty=False, uniform_crossover=False)
C = dict(BASE, immigration_rate=0.1)
VARIANTS = {
    "A": BASE,                                                    # pre-rev1 operators
    "C": C,                                                       # F1 immigration 0.1
    "F2": dict(C, factor_move_rate=0.3),
    "F3": dict(C, repair=True),
    "F4": dict(C, seeded_init=True),
    "F34": dict(C, seeded_init=True, repair=True),
    "F5": dict(C, local_search_evals=400),
    "F6": dict(C, mutation_rate_start=0.3, mutation_rate=0.05),
    "F9": dict(C, stall_generations=15),
    "F10": dict(C, graded_penalty=True),
    "F11": dict(C, uniform_crossover=True),
    "R": dict(C, generations=500),                                # reference: 10x longer
    "P": dict(C, passes=True),                                    # P3b: weight-stationary passes
    "NI": dict(C, niching=True),                                  # F15: balanced niches (both keys)
    "NIp": dict(C, niching=True, niche_key="passes"),
    "NIo": dict(C, niching=True, niche_key="loop_order"),
}
# population / generation sweep (P3b, 2026-12-08): elite scales with the population (10 at 256)
for _n in [256 * 2 ** _k for _k in range(4)]:   # 256 .. 2048
    for _g in (50, 100, 200):
        VARIANTS[f"N{_n}G{_g}"] = dict(C, population=_n, generations=_g, elite=max(10, _n // 25))
# R2.6 ablation (P7, session C4): smaller populations and the tournament size, combined with the
# production operators, e.g. K:F3+F4+F6+F10+P+N128G200+T5 (elite as above, at least 10)
for _n in (64, 128):
    VARIANTS[f"N{_n}G200"] = dict(C, population=_n, generations=200, elite=max(10, _n // 25))
for _k in (2, 3, 5, 8):
    VARIANTS[f"T{_k}"] = dict(C, tournament_k=_k)


def combined(keep):
    d = dict(C)
    for k in keep:
        for kk, vv in VARIANTS[k].items():
            if vv != C.get(kk):
                d[kk] = vv
    return d


def job(args):
    variant, cfg_d, layer, sub, seed = args
    spec = apply_arch_from_file(load_problem_mlir(os.path.join(ROOT, "nn_models", layer)), ARCH, sub)
    from Genetic_Algorithm.ga_optimizer import with_num_row
    spec = with_num_row(spec, cfgmod.row_budget(EXP, sub))
    cfg_d = dict(cfg_d)
    passes = bool(cfg_d.pop("passes", False))
    if passes:
        spec = with_passes(spec, True, cfgmod.max_T(EXP))
    st_ = GAStats()
    t = time.time()
    g, f, _tr, _m = run_ga(spec, GAConfig(seed=seed, **cfg_d), stats=st_)
    return dict(variant=variant, layer=layer, substrate=sub, seed=seed, final=f, passes=passes,
                evals=st_.evals, gens=st_.generations_run, sec=time.time() - t, genome=g)


def cmd_run(a):
    names = a.variants.split(",")
    cfgs = {}
    for n in names:
        if n.startswith("K:"):  # K:F2+F5+... combined variant
            cfgs[n] = combined(n[2:].split("+"))
        else:
            cfgs[n] = VARIANTS[n]
    seeds = range(a.seeds) if a.seeds else SEEDS
    jobs = [(n, cfgs[n], L, s, sd) for n in names for L in LAYERS for s in SUBSTRATES for sd in seeds]
    i, k = (int(x) for x in a.shard.split("/"))
    jobs = jobs[i::k]
    os.makedirs(a.out, exist_ok=True)
    with Pool(a.procs) as pool:
        res = pool.map(job, jobs, chunksize=1)
    stem = a.variants.replace(',', '_').replace(':', '').replace('+', '-')
    if len(stem) > 150:   # many variants (R2.6 ablation): the file system limits names to 255 bytes
        import hashlib
        stem = f"{len(names)}variants_{hashlib.sha1(a.variants.encode()).hexdigest()[:12]}"
    out = os.path.join(a.out, f"{stem}.shard{i}of{k}.json")
    with open(out + ".tmp", "w") as f:
        json.dump({"cfgs": cfgs, "results": res, "provenance": cfgmod.provenance(EXP)}, f)
    os.replace(out + ".tmp", out)
    print("wrote", out, len(res))


def load(outdir):
    res, cfgs = [], {}
    for p in sorted(glob.glob(os.path.join(outdir, "*.json"))):
        d = json.load(open(p))
        res += d["results"]
        cfgs.update(d["cfgs"])
    return res, cfgs


def cmd_report(a):
    res, _ = load(a.outdir)
    best = {}      # option-A space
    best_p = {}    # passes space (contains option A)
    for r in res:
        k = (r["layer"], r["substrate"])
        best_p[k] = min(best_p.get(k, math.inf), r["final"])
        if not r.get("passes", False):
            best[k] = min(best.get(k, math.inf), r["final"])
    names = a.variants.split(",") if a.variants else sorted({r["variant"] for r in res})
    print("| Variant | Mean run | Median run | Worst run | Best of 5 | Within 1% | Infeasible runs | Evals/run | s/run |")
    print("|---|---|---|---|---|---|---|---|---|")
    for n in names:
        rr = [r for r in res if r["variant"] == n]
        if not rr:
            continue
        gaps, b5 = [], {}
        infeas = 0
        for r in rr:
            k = (r["layer"], r["substrate"])
            ref = best_p if r.get("passes", False) else best
            if r["final"] >= PENALTY_FIT:
                infeas += 1
                g = math.inf
            else:
                g = r["final"] / ref[k] - 1.0
            gaps.append(g)
            if r["seed"] < 5:
                b5[k] = min(b5.get(k, math.inf), g)
        fin = sorted(gaps)
        med = st.median(fin)
        worst = fin[-1]
        within = sum(g <= 0.01 for g in fin) / len(fin)
        bo5 = st.mean(b5.values()) if all(math.isfinite(v) for v in b5.values()) else math.inf
        pct = lambda x: "inf" if not math.isfinite(x) else f"+{100 * x:.2f}%"
        mean = st.mean(fin) if all(math.isfinite(g) for g in fin) else math.inf
        print(f"| {n} | {pct(mean)} | {pct(med)} | {pct(worst)} | {pct(bo5)} | {100 * within:.0f}% | {infeas}/{len(rr)} "
              f"| {st.mean(r['evals'] for r in rr) / 1e3:.1f}k | {st.mean(r['sec'] for r in rr):.2f} |")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run")
    r.add_argument("--variants", required=True)
    r.add_argument("--shard", default="0/1")
    r.add_argument("--procs", type=int, default=os.cpu_count())
    r.add_argument("--out", default=os.path.join(ROOT, "bench", "out"))
    r.add_argument("--seeds", type=int, default=0, help="seeds 0..n-1 (default: SEEDS)")
    p = sp.add_parser("report")
    p.add_argument("outdir")
    p.add_argument("--variants", default="")
    a = ap.parse_args()
    cmd_run(a) if a.cmd == "run" else cmd_report(a)


if __name__ == "__main__":
    main()
