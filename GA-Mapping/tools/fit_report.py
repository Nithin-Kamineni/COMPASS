"""P3 fit report: per-layer archives -> whole-model allocation at 8 GiB and 2 GiB.

From GA-Mapping/:
    python3 tools/fit_report.py archive --shard 0/16 --procs 8 --out results_rev1/archives
    python3 tools/fit_report.py report --archives results_rev1/archives > results_rev1/fit_report.md

``archive``: for every unique layer shape (F8: layers with the same kernel, bounds, stride,
dilation and operand kind share one search) and substrate, run the GA (``GAConfig`` defaults, P2)
at PE budgets chip/2^k, k = 0..8, keeping the non-dominated (energy, energy+weight load, PEs)
archive of all of them. Row budget 240 (ours: 256 - 16 rows reserved by the MIP scheduler).
``report``: allocate each model (allocator.plan_model) on the 8 GiB chip (4096 PEs/bank) and the
2 GiB chip (1024 PEs/bank), pipelined reload (ours) and sequential reload (baselines, D14).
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
from Genetic_Algorithm import cost_model as cm  # noqa: E402
from Genetic_Algorithm.ga_optimizer import (  # noqa: E402
    GAConfig, GAStats, apply_arch_from_file, load_problem_mlir, run_ga, with_num_row,
)
from Genetic_Algorithm.mlir_parser import layer_sort_key  # noqa: E402
from Genetic_Algorithm.ga_optimizer import archive_point, evaluate_full  # noqa: E402

ARCH = os.path.join(ROOT, "data_config", "dram.json")
MODELS = ["alexnet", "vgg16", "resnet50", "resnet152", "mobilenet_v2", "efficientnet_b0", "unet", "bert"]
SUBSTRATES = ("magic", "majority")
ROW_BUDGET = 240
BUDGET_STEPS = 9
def model_layers(model: str):
    fs = glob.glob(os.path.join(ROOT, "nn_models", model, "single_layers", "65536banks", "*.mlir"))
    return sorted(fs, key=layer_sort_key)


def shape_key(spec) -> str:
    return json.dumps([spec.kernel, list(spec.problem), list(spec.stride), list(spec.dilation),
                       spec.depthwise, spec.operands_are_activations])


def unique_shapes():
    shapes = {}
    for m in MODELS:
        for f in model_layers(m):
            s = load_problem_mlir(f)
            shapes.setdefault(shape_key(s), f)
    return shapes


def archive_job(args):
    key, path, sub, out = args
    fn = os.path.join(out, f"{sub}__{hashlib.sha1(key.encode()).hexdigest()[:16]}.json")
    if os.path.exists(fn):
        return fn
    spec = with_num_row(apply_arch_from_file(load_problem_mlir(path), ARCH, sub), ROW_BUDGET)
    chip = spec.hw.max_pe
    merged = {}
    t0 = time.time()
    evals = 0
    from Genetic_Algorithm.ga_optimizer import archive_add, evaluate_full
    for k in range(BUDGET_STEPS):
        st_ = GAStats()
        run_ga(replace(spec, pe_budget=max(1, chip >> k)), GAConfig(seed=k),
               stats=st_, keep_archive=True)
        evals += st_.evals
        for g in st_.archive:
            archive_add(merged, g, evaluate_full(spec, g))
    d = {"key": key, "layer": os.path.relpath(path, ROOT), "substrate": sub,
         "archive": [[list(g), list(v)] for g, v in merged.items()],
         "evals": evals, "seconds": time.time() - t0, "ga": GAConfig().__dict__}
    with open(fn + ".tmp", "w") as f:
        json.dump(d, f)
    os.replace(fn + ".tmp", fn)
    return fn


def cmd_archive(a):
    shapes = unique_shapes()
    jobs = [(k, p, s, a.out) for k, p in sorted(shapes.items()) for s in SUBSTRATES]
    i, n = (int(x) for x in a.shard.split("/"))
    jobs = jobs[i::n]
    os.makedirs(a.out, exist_ok=True)
    with Pool(a.procs) as pool:
        for fn in pool.imap_unordered(archive_job, jobs):
            print(fn, flush=True)


def load_archives(d):
    arc = {}
    for fn in glob.glob(os.path.join(d, "*.json")):
        x = json.load(open(fn))
        # re-evaluate the stored genomes with the current cost model / dram.json
        spec = with_num_row(apply_arch_from_file(load_problem_mlir(os.path.join(ROOT, x["layer"])),
                                                 ARCH, x["substrate"]), ROW_BUDGET)
        arc[(x["key"], x["substrate"])] = al.points_from_archive(
            {tuple(g): archive_point(evaluate_full(spec, g)) for g, _v in x["archive"]})
    return arc


def cmd_report(a):
    arc = load_archives(a.archives)
    total_layers = sum(len(model_layers(m)) for m in MODELS)
    print(f"# P3 fit report\n\nLayers: {total_layers} in {len(MODELS)} models; unique shapes: "
          f"{len(unique_shapes())} (F8). Row budget {ROW_BUDGET}. dram.json inputBuffer = "
          f"{json.load(open(ARCH)).get('inputBuffer')}.\n")
    print("| Model | Substrate | Weights (MB, 16-bit) | Fits 2 GiB | Fits 8 GiB | 8 GiB (pipelined reload) "
          "| 2 GiB (pipelined reload) |")
    print("|---|---|---|---|---|---|---|")
    rows = []
    for m in MODELS:
        for sub in SUBSTRATES:
            hw8 = apply_arch_from_file(load_problem_mlir(model_layers(m)[0]), ARCH, sub).hw
            hw2 = replace(hw8, pes_per_bank=1024, concurrent_pes_per_bank=min(hw8.concurrent_pes_per_bank, 1024))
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
                                        stride=s.stride, dilation=s.dilation, data_width=16,
                                        depthwise=s.depthwise)
                    wbits += c.unique_filt_bits
            best_sum = sum(min(p.energy for p in c) for c in layers)
            min_pe = max(min(p.pe for p in c) for c in layers)

            def plan(hw_, pip):
                if min_pe > hw_.max_pe:
                    return None
                return al.plan_model(layers, hw_, pipelined=pip)

            def cell(pl, hw_):
                if pl is None:
                    return f"no layer mapping fits ({min_pe:,} PEs needed)"
                if pl.fits:
                    return f"resident, {pl.pe_used:,} PEs ({100 * pl.pe_used / hw_.max_pe:.0f}%)"
                hid = 100 * (1 - pl.latency / pl.latency_sequential)
                return (f"{len(pl.groups)} groups, reload {pl.reload_bits / 8e6:.0f} MB/inf over the link, "
                        f"{pl.reload_array_bits / 8e6:.0f} MB/inf written into arrays "
                        f"(+{100 * pl.e_reload / (pl.energy - pl.e_reload):.0f}% energy), {hid:.0f}% latency hidden")

            p8, p2 = plan(hw8, True), plan(hw2, True)
            p8s, p2s = plan(hw8, False), plan(hw2, False)
            print(f"| {m} | {sub} | {wbits / 8 / 1e6:.1f} | {'yes' if p2 and p2.fits else 'no'} | "
                  f"{'yes' if p8 and p8.fits else 'no'} | {cell(p8, hw8)} | {cell(p2, hw2)} |")
            rows.append(dict(model=m, substrate=sub, weights_bits=wbits, best_sum=best_sum,
                             min_layer_pe=min_pe,
                             plan8=p8 and p8.__dict__, plan2=p2 and p2.__dict__,
                             plan2_seq=p2s and p2s.__dict__, plan8_seq=p8s and p8s.__dict__))
    if a.json:
        with open(a.json + ".tmp", "w") as f:
            json.dump(rows, f, indent=1, default=str)
        os.replace(a.json + ".tmp", a.json)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("archive")
    r.add_argument("--shard", default="0/1")
    r.add_argument("--procs", type=int, default=os.cpu_count())
    r.add_argument("--out", default=os.path.join(ROOT, "results_rev1", "archives"))
    p = sp.add_parser("report")
    p.add_argument("--archives", default=os.path.join(ROOT, "results_rev1", "archives"))
    p.add_argument("--json", default="")
    a = ap.parse_args()
    cmd_archive(a) if a.cmd == "archive" else cmd_report(a)


if __name__ == "__main__":
    main()
