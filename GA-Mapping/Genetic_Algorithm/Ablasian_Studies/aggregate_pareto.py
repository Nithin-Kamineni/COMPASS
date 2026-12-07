#!/usr/bin/env python3
"""
Aggregate Pareto front: sum per-layer latency/energy across an entire model.

Runs the same alpha-weighted GA sweep as ablation_study.py for every layer of
a model (same fixed alpha grid for every layer), then sums each layer's raw
latency and raw energy at each alpha to get a model-level (total_latency,
total_energy) point. Plotting these totals across alpha gives one Pareto
front for the whole model instead of one noisy front per layer.

Usage:
  /apps/python/3.10/bin/python3 aggregate_pareto.py [options]

  Options:
    --model NAME          Model directory under nn_models/ (default: resnet50)
    --banks NAME          Bank-count subdirectory under single_layers/ (default: 65536banks)
    --arch PATH           Architecture JSON (default: ../../data_config/dram.json)
    --framework NAME      PIM framework for arch params (default: ESO)
    --alpha-steps N       Number of alpha values from 0 to 1 (default: 21)
    --population N        GA population size (default: 64)
    --generations N       GA generations per run (default: 50)
    --restarts N          Independent GA restarts per alpha value (default: 3)
    --seed N              Base random seed (default: 0)
    --mapping-framework   Cost driving GA selection: ALL (COMPASS, default), HEUR, ASIC, or PIMDL
                           (see milp_analytical.py::pum_milp_objective). Reported latency/energy
                           are always recomputed via COMPASS's true analytical model regardless.
    --out-dir PATH        Output directory (default: results_images/aggregate/<model>/)
    --skip-existing       Reuse a layer's per-layer CSV instead of re-running the GA for it
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_MAPPING_APPROCH = os.path.abspath(os.path.join(_HERE, "..", ".."))
if _MAPPING_APPROCH not in sys.path:
    sys.path.insert(0, _MAPPING_APPROCH)

from ablation_study import run_pareto_sweep, normalize_and_plot  # noqa: E402
from Genetic_Algorithm.ga_optimizer import (  # noqa: E402
    GAConfig,
    apply_arch_from_file,
    load_problem_mlir,
    spec_to_arch_analytical,
)


def write_layer_csv(path: str, results: List[Tuple[float, float, float]]) -> None:
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["alpha", "raw_latency", "raw_energy"])
        for alpha, latency, energy in results:
            writer.writerow([f"{alpha:.4f}", f"{latency:.6e}", f"{energy:.6e}"])


def _fmt_duration(seconds: float) -> str:
    return str(timedelta(seconds=round(seconds)))


def _ts() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _write_progress_file(
    path: str,
    idx: int,
    total: int,
    layer_name: str,
    elapsed: float,
    eta_seconds: Optional[float],
) -> None:
    pct = 100.0 * idx / total
    lines = [
        f"updated_at      : {_ts()}",
        f"layers_done     : {idx}/{total} ({pct:.1f}%)",
        f"current_layer   : {layer_name}",
        f"elapsed         : {_fmt_duration(elapsed)}",
        f"eta_remaining   : {_fmt_duration(eta_seconds) if eta_seconds is not None else 'n/a'}",
    ]
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")


def read_layer_csv(path: str) -> List[Tuple[float, float, float]]:
    results: List[Tuple[float, float, float]] = []
    with open(path, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            results.append(
                (float(row["alpha"]), float(row["raw_latency"]), float(row["raw_energy"]))
            )
    return results


def run_aggregate(
    *,
    model: str,
    banks: str,
    arch_path: str,
    framework: str,
    alphas: List[float],
    cfg: GAConfig,
    restarts: int,
    mapping_framework: str,
    out_dir: str,
    skip_existing: bool,
) -> List[Tuple[float, float, float]]:
    """
    Core aggregate-sweep logic, reusable by other orchestrators (e.g.
    aggregate_other_frameworks.py) without going through argparse/CLI.

    Returns the aggregate (alpha, total_latency, total_energy) list (may be
    empty if no alpha had feasible results across every layer). Also writes
    per-layer CSVs, progress.txt, the aggregate CSV, and the aggregate PNG
    under out_dir, same as the CLI entry point.
    """
    per_layer_dir = os.path.join(out_dir, "per_layer")
    os.makedirs(per_layer_dir, exist_ok=True)

    layer_dir = os.path.abspath(
        os.path.join(_MAPPING_APPROCH, "nn_models", model, "single_layers", banks)
    )
    if not os.path.isdir(layer_dir):
        raise FileNotFoundError(f"Layer directory not found: {layer_dir}")
    if not os.path.isfile(arch_path):
        raise FileNotFoundError(f"Architecture JSON not found: {arch_path}")

    mlir_files = sorted(
        os.path.join(layer_dir, f) for f in os.listdir(layer_dir) if f.endswith(".mlir")
    )
    if not mlir_files:
        raise FileNotFoundError(f"No .mlir files found in {layer_dir}")

    progress_path = os.path.join(out_dir, "progress.txt")

    print(f"Model           : {model}  ({banks})")
    print(f"Mapping fw      : {mapping_framework}")
    print(f"Layers found    : {len(mlir_files)}")
    print(f"Alpha sweep     : {[f'{a:.3f}' for a in alphas]}")
    print(f"GA settings     : pop={cfg.population}, gen={cfg.generations}, restarts={restarts}")
    print(f"Output dir      : {out_dir}")
    print(f"Progress file   : {progress_path}")
    print(flush=True)

    # layer_name -> {alpha: (latency, energy)}
    per_layer_results: Dict[str, Dict[float, Tuple[float, float]]] = {}

    total_layers = len(mlir_files)
    run_start = time.time()
    layer_durations: List[float] = []

    for idx, mlir_path in enumerate(mlir_files, start=1):
        layer_name = os.path.splitext(os.path.basename(mlir_path))[0]
        csv_path = os.path.join(per_layer_dir, f"pareto_{layer_name}.csv")
        layer_start = time.time()
        print(f"[{_ts()}] [{idx}/{total_layers}] {layer_name}  (elapsed {_fmt_duration(layer_start - run_start)})", flush=True)

        if skip_existing and os.path.isfile(csv_path):
            print(f"  reusing existing {csv_path}", flush=True)
            results = read_layer_csv(csv_path)
        else:
            spec = load_problem_mlir(mlir_path)
            spec = apply_arch_from_file(spec, arch_path, framework)
            arch = spec_to_arch_analytical(spec)
            if arch is None:
                print(f"  WARNING: architecture fields not populated for {layer_name}, skipping layer", flush=True)
                continue

            results = run_pareto_sweep(spec, cfg, alphas, restarts, arch, mapping_framework=mapping_framework)
            write_layer_csv(csv_path, results)

        per_layer_results[layer_name] = {alpha: (latency, energy) for alpha, latency, energy in results}

        layer_elapsed = time.time() - layer_start
        layer_durations.append(layer_elapsed)
        avg_layer = sum(layer_durations) / len(layer_durations)
        remaining = total_layers - idx
        eta_seconds = avg_layer * remaining
        total_elapsed = time.time() - run_start
        print(
            f"  layer done in {_fmt_duration(layer_elapsed)}  "
            f"(avg {_fmt_duration(avg_layer)}/layer, total elapsed {_fmt_duration(total_elapsed)}, "
            f"ETA {_fmt_duration(eta_seconds)})",
            flush=True,
        )
        _write_progress_file(progress_path, idx, total_layers, layer_name, total_elapsed, eta_seconds)
        print(flush=True)

    if not per_layer_results:
        print("No layers produced results; aborting.")
        return []

    print(
        f"All layers processed in {_fmt_duration(time.time() - run_start)}.",
        flush=True,
    )
    print("Aggregating across layers ...", flush=True)
    aggregate: List[Tuple[float, float, float]] = []
    for alpha in alphas:
        total_latency = 0.0
        total_energy = 0.0
        missing: List[str] = []
        for layer_name, alpha_map in per_layer_results.items():
            if alpha not in alpha_map:
                missing.append(layer_name)
                continue
            latency, energy = alpha_map[alpha]
            total_latency += latency
            total_energy += energy

        if missing:
            print(
                f"  alpha={alpha:.3f}  DROPPED — no feasible solution for layer(s): {', '.join(missing)}"
            )
            continue

        aggregate.append((alpha, total_latency, total_energy))
        print(
            f"  alpha={alpha:.3f}  total_latency={total_latency:.4e}  total_energy={total_energy:.4e}"
        )

    if not aggregate:
        print("No alpha value had feasible results across all layers; nothing to plot.")
        return []

    print(f"\nLayers summed per alpha: {len(per_layer_results)} (of {len(mlir_files)} found)")
    print("Plotting aggregate Pareto front ...")
    png_path, csv_path = normalize_and_plot(aggregate, out_dir, f"aggregate_{model}")
    print(f"Aggregate CSV   : {csv_path}")
    print(f"Aggregate plot  : {png_path}")
    print("Done.")

    return aggregate


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Aggregate Pareto frontier: sum latency/energy across all layers of a model."
    )
    parser.add_argument("--model", default="resnet50", help="Model name under nn_models/ (default: resnet50)")
    parser.add_argument("--banks", default="65536banks", help="Bank subdirectory name (default: 65536banks)")
    parser.add_argument("--arch", default=None, help="Architecture JSON path (default: data_config/dram.json)")
    parser.add_argument("--framework", default="ESO", help="PIM framework name for energy params (default: ESO)")
    parser.add_argument("--alpha-steps", type=int, default=21, help="Alpha values from 0 to 1 inclusive (default: 21)")
    parser.add_argument("--population", type=int, default=64, help="GA population size (default: 64)")
    parser.add_argument("--generations", type=int, default=50, help="GA generations per run (default: 50)")
    parser.add_argument("--restarts", type=int, default=3, help="GA restarts per alpha value (default: 3)")
    parser.add_argument("--seed", type=int, default=0, help="Base random seed (default: 0)")
    parser.add_argument(
        "--mapping-framework", default="ALL", choices=["ALL", "HEUR", "ASIC", "PIMDL"],
        help="Cost driving GA selection (default: ALL = COMPASS). Reported latency/energy "
             "are always COMPASS's true analytical model regardless of this choice.",
    )
    parser.add_argument("--out-dir", default=None, help="Output directory (default: results_images/aggregate/<model>/)")
    parser.add_argument(
        "--skip-existing", action="store_true",
        help="Reuse a layer's per-layer CSV if it already exists instead of re-running the GA",
    )
    args = parser.parse_args()

    arch_path = args.arch or os.path.abspath(
        os.path.join(_HERE, "..", "..", "data_config", "dram.json")
    )
    out_dir = args.out_dir or os.path.join(_HERE, "results_images", "aggregate", args.model)
    if args.alpha_steps < 2:
        raise ValueError("--alpha-steps must be >= 2")
    alphas = [i / (args.alpha_steps - 1) for i in range(args.alpha_steps)]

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

    run_aggregate(
        model=args.model,
        banks=args.banks,
        arch_path=arch_path,
        framework=args.framework,
        alphas=alphas,
        cfg=cfg,
        restarts=args.restarts,
        mapping_framework=args.mapping_framework,
        out_dir=out_dir,
        skip_existing=args.skip_existing,
    )


if __name__ == "__main__":
    main()
