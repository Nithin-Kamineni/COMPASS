#!/usr/bin/env python3
"""
Compare COMPASS against HEUR / ASIC / PIM-DL / RANDOM baselines on one Pareto plot.

Requires COMPASS's own aggregate already computed via aggregate_pareto.py
(--mapping-framework ALL, the default), i.e.
results_images/aggregate/<model>/pareto_aggregate_<model>.csv must exist.

This script:
  1. Runs aggregate_pareto.py's alpha-sweep machinery (via run_aggregate) for
     HEUR, ASIC, and PIMDL into Other_Frameworks/<FW>/ — same per-layer alpha
     sweep as COMPASS, just driven by each framework's own cost formula
     (milp_analytical.py::pum_milp_objective) and a single restart each.
  2. Runs a RANDOM baseline (no alpha, no real objective — just legality)
     for several restarts per layer, pairing restart indices across layers
     into model-level totals, into Other_Frameworks/RANDOM/.
  3. Combines COMPASS's existing curve + the three new curves + the RANDOM
     cloud into one labeled comparison plot.

Usage:
  /apps/python/3.10/bin/python3 aggregate_other_frameworks.py [options]

  Options:
    --model NAME              Model directory under nn_models/ (default: efficientnet_b0)
    --banks NAME               Bank-count subdirectory under single_layers/ (default: 65536banks)
    --arch PATH                Architecture JSON (default: ../../data_config/dram.json)
    --framework NAME            PIM framework for arch params, e.g. ESO (default: ESO)
    --population N              GA population size (default: 64)
    --generations N             GA generations per run (default: 100)
    --alpha-steps N              Alpha values from 0 to 1, must match COMPASS's (default: 21)
    --restarts N                 GA restarts per alpha value for HEUR/ASIC/PIMDL (default: 1)
    --random-restarts N          Independent RANDOM restarts per layer (default: 25)
    --random-generations N       Generations per RANDOM restart (default: 3)
    --seed N                     Base random seed (default: 0)
    --out-dir PATH                Other_Frameworks output dir (default: results_images/aggregate/<model>/Other_Frameworks)
    --skip-existing               Reuse per-layer CSVs already on disk instead of re-running the GA
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from typing import Dict, List, Optional, Tuple

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_MAPPING_APPROCH = os.path.abspath(os.path.join(_HERE, "..", ".."))
if _MAPPING_APPROCH not in sys.path:
    sys.path.insert(0, _MAPPING_APPROCH)

from aggregate_pareto import run_aggregate, read_layer_csv, _fmt_duration, _ts, _write_progress_file  # noqa: E402
from ablation_study import run_random_points, plot_pareto_comparison  # noqa: E402
from Genetic_Algorithm.ga_optimizer import (  # noqa: E402
    GAConfig,
    apply_arch_from_file,
    load_problem_mlir,
    spec_to_arch_analytical,
)

FRAMEWORK_LABELS = {"HEUR": "HEUR", "ASIC": "ASIC", "PIMDL": "PIM-DL"}


def write_random_layer_csv(path: str, points: List[Tuple[float, float]]) -> None:
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["restart_idx", "raw_latency", "raw_energy"])
        for idx, (latency, energy) in enumerate(points):
            writer.writerow([idx, f"{latency:.6e}", f"{energy:.6e}"])


def read_random_layer_csv(path: str) -> Dict[int, Tuple[float, float]]:
    out: Dict[int, Tuple[float, float]] = {}
    with open(path, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            out[int(row["restart_idx"])] = (float(row["raw_latency"]), float(row["raw_energy"]))
    return out


def run_random_baseline(
    *,
    model: str,
    banks: str,
    arch_path: str,
    framework: str,
    cfg: GAConfig,
    random_restarts: int,
    random_generations: int,
    out_dir: str,
    skip_existing: bool,
) -> List[Tuple[float, float]]:
    """Run the RANDOM baseline for every layer, pairing restart indices across layers."""
    per_layer_dir = os.path.join(out_dir, "per_layer")
    os.makedirs(per_layer_dir, exist_ok=True)

    layer_dir = os.path.abspath(
        os.path.join(_MAPPING_APPROCH, "nn_models", model, "single_layers", banks)
    )
    mlir_files = sorted(
        os.path.join(layer_dir, f) for f in os.listdir(layer_dir) if f.endswith(".mlir")
    )

    progress_path = os.path.join(out_dir, "progress.txt")
    print(f"[RANDOM] Layers found  : {len(mlir_files)}")
    print(f"[RANDOM] restarts={random_restarts}, generations={random_generations}")
    print(flush=True)

    # layer_name -> {restart_idx: (latency, energy)}
    per_layer_results: Dict[str, Dict[int, Tuple[float, float]]] = {}

    total_layers = len(mlir_files)
    run_start = time.time()
    layer_durations: List[float] = []

    for idx, mlir_path in enumerate(mlir_files, start=1):
        layer_name = os.path.splitext(os.path.basename(mlir_path))[0]
        csv_path = os.path.join(per_layer_dir, f"random_{layer_name}.csv")
        layer_start = time.time()
        print(f"[RANDOM] [{_ts()}] [{idx}/{total_layers}] {layer_name}", flush=True)

        if skip_existing and os.path.isfile(csv_path):
            print(f"  reusing existing {csv_path}", flush=True)
            layer_points = read_random_layer_csv(csv_path)
        else:
            spec = load_problem_mlir(mlir_path)
            spec = apply_arch_from_file(spec, arch_path, framework)
            arch = spec_to_arch_analytical(spec)
            if arch is None:
                print(f"  WARNING: architecture fields not populated for {layer_name}, skipping layer", flush=True)
                continue

            points = run_random_points(spec, cfg, arch, random_restarts, random_generations)
            write_random_layer_csv(csv_path, points)
            layer_points = {i: pt for i, pt in enumerate(points)}

        per_layer_results[layer_name] = layer_points

        layer_elapsed = time.time() - layer_start
        layer_durations.append(layer_elapsed)
        avg_layer = sum(layer_durations) / len(layer_durations)
        eta_seconds = avg_layer * (total_layers - idx)
        total_elapsed = time.time() - run_start
        print(
            f"  layer done in {_fmt_duration(layer_elapsed)} "
            f"({len(layer_points)}/{random_restarts} restarts legal, "
            f"total elapsed {_fmt_duration(total_elapsed)}, ETA {_fmt_duration(eta_seconds)})",
            flush=True,
        )
        _write_progress_file(progress_path, idx, total_layers, f"RANDOM:{layer_name}", total_elapsed, eta_seconds)

    if not per_layer_results:
        print("[RANDOM] No layers produced results.")
        return []

    print("[RANDOM] Summing across layers by matching restart index ...", flush=True)
    summary: List[Tuple[int, float, float]] = []
    for r in range(random_restarts):
        total_latency = 0.0
        total_energy = 0.0
        missing: List[str] = []
        for layer_name, points in per_layer_results.items():
            if r not in points:
                missing.append(layer_name)
                continue
            latency, energy = points[r]
            total_latency += latency
            total_energy += energy

        if missing:
            print(f"  restart={r}  DROPPED — no legal genome for layer(s): {', '.join(missing)}")
            continue

        summary.append((r, total_latency, total_energy))
        print(f"  restart={r}  total_latency={total_latency:.4e}  total_energy={total_energy:.4e}")

    summary_path = os.path.join(out_dir, "summary.csv")
    with open(summary_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["restart_idx", "total_latency", "total_energy"])
        for r, lat, en in summary:
            writer.writerow([r, f"{lat:.6e}", f"{en:.6e}"])
    print(f"[RANDOM] summary saved : {summary_path}")

    return [(lat, en) for _r, lat, en in summary]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compare COMPASS against HEUR/ASIC/PIM-DL/RANDOM baselines on one Pareto plot."
    )
    parser.add_argument("--model", default="efficientnet_b0", help="Model name under nn_models/ (default: efficientnet_b0)")
    parser.add_argument("--banks", default="65536banks", help="Bank subdirectory name (default: 65536banks)")
    parser.add_argument("--arch", default=None, help="Architecture JSON path (default: data_config/dram.json)")
    parser.add_argument("--framework", default="ESO", help="PIM framework name for energy params (default: ESO)")
    parser.add_argument("--population", type=int, default=64, help="GA population size (default: 64)")
    parser.add_argument("--generations", type=int, default=100, help="GA generations per run (default: 100)")
    parser.add_argument("--alpha-steps", type=int, default=21, help="Alpha values from 0 to 1, must match COMPASS's (default: 21)")
    parser.add_argument("--restarts", type=int, default=1, help="GA restarts per alpha value for HEUR/ASIC/PIMDL (default: 1)")
    parser.add_argument("--random-restarts", type=int, default=25, help="Independent RANDOM restarts per layer (default: 25)")
    parser.add_argument("--random-generations", type=int, default=3, help="Generations per RANDOM restart (default: 3)")
    parser.add_argument("--seed", type=int, default=0, help="Base random seed (default: 0)")
    parser.add_argument("--out-dir", default=None, help="Other_Frameworks output dir (default: results_images/aggregate/<model>/Other_Frameworks)")
    parser.add_argument(
        "--skip-existing", action="store_true",
        help="Reuse per-layer CSVs already on disk instead of re-running the GA",
    )
    parser.add_argument(
        "--random-only", action="store_true",
        help="Only run the RANDOM baseline (skip HEUR/ASIC/PIMDL and the combined plot, and "
             "don't require COMPASS's aggregate CSV to exist). Useful for iterating on "
             "--random-restarts/--random-generations in isolation.",
    )
    args = parser.parse_args()

    arch_path = args.arch or os.path.abspath(
        os.path.join(_HERE, "..", "..", "data_config", "dram.json")
    )
    model_dir = os.path.join(_HERE, "results_images", "aggregate", args.model)
    other_frameworks_dir = args.out_dir or os.path.join(model_dir, "Other_Frameworks")
    os.makedirs(other_frameworks_dir, exist_ok=True)

    cfg = GAConfig(
        population=args.population,
        generations=args.generations,
        mutation_rate=0.12,
        mutation_rate_start=0.25,
        crossover_rate=0.85,
        tournament_k=3,
        elite=5,
        immigration_rate=0.1,
        seed=args.seed,
    )

    if args.random_only:
        random_out_dir = os.path.join(other_frameworks_dir, "RANDOM")
        os.makedirs(random_out_dir, exist_ok=True)
        run_random_baseline(
            model=args.model,
            banks=args.banks,
            arch_path=arch_path,
            framework=args.framework,
            cfg=cfg,
            random_restarts=args.random_restarts,
            random_generations=args.random_generations,
            out_dir=random_out_dir,
            skip_existing=args.skip_existing,
        )
        print(
            "Done (random-only mode — re-run with higher --random-restarts/"
            "--random-generations if too few layers found legal solutions)."
        )
        return

    if args.alpha_steps < 2:
        raise ValueError("--alpha-steps must be >= 2")
    alphas = [i / (args.alpha_steps - 1) for i in range(args.alpha_steps)]

    compass_csv = os.path.join(model_dir, f"pareto_aggregate_{args.model}.csv")
    if not os.path.isfile(compass_csv):
        raise FileNotFoundError(
            f"COMPASS aggregate not found at {compass_csv}. "
            f"Run aggregate_pareto.py for this model first (--mapping-framework ALL, the default)."
        )

    overall_start = time.time()
    curves: Dict[str, List[Tuple[float, float, float]]] = {
        "COMPASS (ours)": read_layer_csv(compass_csv),
    }

    for fw, label in FRAMEWORK_LABELS.items():
        print(f"\n{'='*70}")
        print(f"  Running {label} (mapping_framework={fw}), elapsed so far {_fmt_duration(time.time() - overall_start)}")
        print(f"{'='*70}", flush=True)
        fw_out_dir = os.path.join(other_frameworks_dir, fw)
        os.makedirs(fw_out_dir, exist_ok=True)
        aggregate = run_aggregate(
            model=args.model,
            banks=args.banks,
            arch_path=arch_path,
            framework=args.framework,
            alphas=alphas,
            cfg=cfg,
            restarts=args.restarts,
            mapping_framework=fw,
            out_dir=fw_out_dir,
            skip_existing=args.skip_existing,
        )
        curves[label] = aggregate

    print(f"\n{'='*70}")
    print(f"  Running RANDOM, elapsed so far {_fmt_duration(time.time() - overall_start)}")
    print(f"{'='*70}", flush=True)
    random_out_dir = os.path.join(other_frameworks_dir, "RANDOM")
    os.makedirs(random_out_dir, exist_ok=True)
    random_points = run_random_baseline(
        model=args.model,
        banks=args.banks,
        arch_path=arch_path,
        framework=args.framework,
        cfg=cfg,
        random_restarts=args.random_restarts,
        random_generations=args.random_generations,
        out_dir=random_out_dir,
        skip_existing=args.skip_existing,
    )

    print(f"\nTotal elapsed: {_fmt_duration(time.time() - overall_start)}", flush=True)
    print("Building combined comparison plot ...")
    png_path, csv_path = plot_pareto_comparison(curves, random_points, model_dir, args.model)
    print(f"Comparison plot: {png_path}")
    print(f"Comparison CSV : {csv_path}")
    print("Done.")


if __name__ == "__main__":
    main()
