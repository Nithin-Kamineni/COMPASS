#!/usr/bin/env python3
"""
GA convergence / scalability study for a single NN layer.

Tracks how the best feasible objective (energy or latency) improves over:
  - GA generations
  - wall-clock time

Runs multiple restarts and keeps the single best run for plotting.
Produces two PNG plots and one CSV per run.

Handles MLIR files that lack the `num_banks` attribute (e.g. Llama FC layers)
by injecting a default via --num-banks (default: 65536).

Usage:
  /apps/python/3.10/bin/python3 ablasian_scalability.py \\
      --mlir <path/to/layer.mlir>   [required]
      --num-banks 65536             [default; used when MLIR lacks num_banks]
      --arch ../../data_config/dram.json
      --framework ESO
      --objective energy            [or: latency]
      --population 64
      --generations 200
      --restarts 3
      --seed 0
      --out-dir results_images/
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import random
import re
import sys
import tempfile
import time
from typing import List, Optional, Tuple

# ---------------------------------------------------------------------------
# sys.path: add GA-Mapping/ so Genetic_Algorithm package resolves.
# Also add this script's directory so ablation_study can be imported.
# ---------------------------------------------------------------------------
_ABLASIAN_STUDIES = os.path.dirname(os.path.abspath(__file__))
_MAPPING_APPROCH = os.path.abspath(os.path.join(_ABLASIAN_STUDIES, "..", ".."))
for _p in (_MAPPING_APPROCH, _ABLASIAN_STUDIES):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from Genetic_Algorithm.ga_optimizer import (  # noqa: E402
    GAConfig,
    PENALTY_FIT,
    ProblemSpec,
    apply_arch_from_file,
    crossover,
    load_problem_mlir,
    mutate,
    random_genome,
    spec_to_arch_analytical,
    tournament_select,
    _mutation_rate_for_generation,
)
from Genetic_Algorithm.milp_analytical import ArchAnalytical  # noqa: E402

# Reuse objective helpers from the sibling ablation script.
from ablation_study import (  # noqa: E402
    compute_energy,
    compute_latency,
    evaluate_genome_ablation,
)


# ---------------------------------------------------------------------------
# MLIR loading with optional num_banks injection
# ---------------------------------------------------------------------------

def load_layer_mlir_default_banks(path: str, num_banks: int = 65536) -> ProblemSpec:
    """
    Load a single-layer MLIR file.

    If the file lacks a `num_banks` attribute (common in Llama layers), inject
    `{num_banks = <num_banks> : i32}` into the linalg op attribute block before
    handing it to the standard parser, so the parser doesn't raise.
    """
    with open(path, encoding="utf-8") as f:
        text = f.read()

    if "num_banks" not in text:
        # Insert a minimal attribute block right after the linalg op name
        # for matmul and batch_matmul (Llama FC layers).
        nb_str = str(num_banks)
        text = re.sub(
            r"(linalg\.(matmul|batch_matmul))\s+(ins\s*\()",
            lambda m: m.group(1) + " {num_banks = " + nb_str + " : i32} " + m.group(3),
            text,
        )
        # conv_2d_nchw_fchw: inject at start of existing { block (rare, but safe)
        text = re.sub(
            r"(linalg\.conv_2d_nchw_fchw\s*\{)",
            r"\g<1>num_banks = " + nb_str + r" : i32, ",
            text,
        )
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".mlir", delete=False, encoding="utf-8"
        ) as tmp:
            tmp.write(text)
            tmp_path = tmp.name
        try:
            spec = load_problem_mlir(tmp_path)
        finally:
            os.unlink(tmp_path)
    else:
        spec = load_problem_mlir(path)

    return spec


# ---------------------------------------------------------------------------
# GA loop with per-generation convergence tracking
# ---------------------------------------------------------------------------

def run_ga_scalability(
    spec: ProblemSpec,
    cfg: GAConfig,
    arch: ArchAnalytical,
    objective: str = "energy",
    in_loading_weight: float = 1.0,
    out_trans_weight: float = 1.0,
) -> Tuple[List[Optional[float]], List[Optional[float]], List[float]]:
    """
    Run one GA pass, recording best-so-far energy and latency after each generation.

    Returns:
        gen_best_energy  : list[float | None], length = cfg.generations
        gen_best_latency : list[float | None], length = cfg.generations
        gen_times        : list[float] cumulative wall-clock seconds, same length
    """
    alpha = 0.0 if objective == "energy" else 1.0

    rng = random.Random(cfg.seed)
    pop = [random_genome(spec, rng) for _ in range(cfg.population)]

    # Evaluate initial population
    eval_results = [
        evaluate_genome_ablation(spec, g, alpha, arch, 1.0, 1.0,
                                 in_loading_weight=in_loading_weight,
                                 out_trans_weight=out_trans_weight)
        for g in pop
    ]
    fit = [r[0] for r in eval_results]

    best_fit = float("inf")
    best_energy: Optional[float] = None
    best_latency: Optional[float] = None

    for f, lat, en, *_ in eval_results:
        if f < PENALTY_FIT and f < best_fit:
            best_fit = f
            best_latency = lat
            best_energy = en

    gen_best_energy: List[Optional[float]] = []
    gen_best_latency: List[Optional[float]] = []
    gen_times: List[float] = []
    start = time.time()

    for gen in range(cfg.generations):
        mrate = _mutation_rate_for_generation(cfg, gen)
        ranked = sorted(range(len(pop)), key=lambda i: fit[i])
        new_pop: List[List[int]] = [
            pop[ranked[i]][:] for i in range(min(cfg.elite, len(pop)))
        ]

        while len(new_pop) < cfg.population:
            p1 = tournament_select(pop, fit, cfg.tournament_k, rng)
            p2 = tournament_select(pop, fit, cfg.tournament_k, rng)
            c1, c2 = crossover(p1, p2, rng, cfg.crossover_rate)
            mutate(spec, c1, mrate, rng)
            mutate(spec, c2, mrate, rng)
            new_pop.append(c1)
            if len(new_pop) < cfg.population:
                new_pop.append(c2)

        imm = int(cfg.immigration_rate * cfg.population)
        if imm > 0:
            elite_n = min(cfg.elite, cfg.population)
            pool = list(range(elite_n, cfg.population))
            rng.shuffle(pool)
            for idx in pool[:imm]:
                new_pop[idx] = random_genome(spec, rng)

        pop = new_pop[: cfg.population]
        eval_results = [
            evaluate_genome_ablation(spec, g, alpha, arch, 1.0, 1.0,
                                     in_loading_weight=in_loading_weight,
                                     out_trans_weight=out_trans_weight)
            for g in pop
        ]
        fit = [r[0] for r in eval_results]

        for f, lat, en, *_ in eval_results:
            if f < PENALTY_FIT and f < best_fit:
                best_fit = f
                best_latency = lat
                best_energy = en

        gen_best_energy.append(best_energy)
        gen_best_latency.append(best_latency)
        gen_times.append(time.time() - start)

        if gen % 10 == 0 or gen == cfg.generations - 1:
            obj_val = best_energy if objective == "energy" else best_latency
            val_str = "N/A" if obj_val is None else f"{obj_val:.4e}"
            print(
                f"  Gen {gen:4d}/{cfg.generations - 1}:  "
                f"best {objective} = {val_str}  "
                f"t = {gen_times[-1]:.1f}s"
            )

    return gen_best_energy, gen_best_latency, gen_times


# ---------------------------------------------------------------------------
# Multi-restart wrapper — keeps the single best restart for plotting
# ---------------------------------------------------------------------------

def run_scalability_best_restart(
    spec: ProblemSpec,
    cfg: GAConfig,
    arch: ArchAnalytical,
    restarts: int,
    objective: str = "energy",
    in_loading_weight: float = 1.0,
    out_trans_weight: float = 1.0,
) -> Tuple[List[Optional[float]], List[Optional[float]], List[float]]:
    """
    Run GA `restarts` times (seeds cfg.seed, cfg.seed+1, ...) and return the
    tracking data for the restart that achieved the lowest final objective value.
    """
    best_final: float = float("inf")
    best_energy_track: List[Optional[float]] = []
    best_latency_track: List[Optional[float]] = []
    best_times: List[float] = []

    for r in range(restarts):
        print(f"\nRestart {r + 1}/{restarts}  (seed={cfg.seed + r})")
        cfg_r = GAConfig(
            population=cfg.population,
            generations=cfg.generations,
            crossover_rate=cfg.crossover_rate,
            mutation_rate=cfg.mutation_rate,
            mutation_rate_start=cfg.mutation_rate_start,
            tournament_k=cfg.tournament_k,
            elite=cfg.elite,
            immigration_rate=cfg.immigration_rate,
            seed=cfg.seed + r,
        )
        en_track, lat_track, times = run_ga_scalability(
            spec, cfg_r, arch, objective,
            in_loading_weight=in_loading_weight,
            out_trans_weight=out_trans_weight,
        )

        # Final objective value for this restart
        final_en = en_track[-1] if en_track else None
        final_lat = lat_track[-1] if lat_track else None
        if objective == "energy":
            final_obj = final_en
        else:
            final_obj = final_lat

        if final_obj is not None and final_obj < best_final:
            best_final = final_obj
            best_energy_track = en_track
            best_latency_track = lat_track
            best_times = times

    return best_energy_track, best_latency_track, best_times


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------

def plot_convergence(
    gen_best_energy: List[Optional[float]],
    gen_best_latency: List[Optional[float]],
    gen_times: List[float],
    out_dir: str,
    layer_name: str,
    objective: str = "energy",
) -> Tuple[str, str, str]:
    """
    Save two PNG convergence plots and one CSV.

    Plot 1: best-so-far objective vs generation index
    Plot 2: best-so-far objective vs wall-clock time (seconds)

    Returns (png_gen_path, png_time_path, csv_path).
    """
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        raise ImportError(
            "matplotlib not found. Use /apps/python/3.10/bin/python3 which has matplotlib."
        )

    os.makedirs(out_dir, exist_ok=True)

    obj_label = "Energy" if objective == "energy" else "Latency (cycles)"
    track = gen_best_energy if objective == "energy" else gen_best_latency

    # Filter out leading None values for plotting
    gens = list(range(len(track)))
    valid_pairs_gen = [(g, v) for g, v in zip(gens, track) if v is not None]
    valid_pairs_time = [(t, v) for t, v in zip(gen_times, track) if v is not None]

    def _save_plot(x_vals, y_vals, x_label, title, fname):
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.plot(x_vals, y_vals, linewidth=2, color="steelblue")
        ax.set_xlabel(x_label, fontsize=12)
        ax.set_ylabel(obj_label, fontsize=12)
        ax.set_title(title, fontsize=13)
        ax.ticklabel_format(style="sci", axis="y", scilimits=(0, 0))
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        path = os.path.join(out_dir, fname)
        plt.savefig(path, dpi=150, bbox_inches="tight")
        plt.close()
        print(f"Plot saved: {path}")
        return path

    obj = objective
    png_gen = _save_plot(
        [p[0] for p in valid_pairs_gen],
        [p[1] for p in valid_pairs_gen],
        x_label="Generation",
        title=f"GA Convergence: {obj_label} vs Generation\n{layer_name}",
        fname=f"scalability_{obj}_vs_gen_{layer_name}.png",
    )
    png_time = _save_plot(
        [p[0] for p in valid_pairs_time],
        [p[1] for p in valid_pairs_time],
        x_label="Wall-clock time (s)",
        title=f"GA Convergence: {obj_label} vs Time\n{layer_name}",
        fname=f"scalability_{obj}_vs_time_{layer_name}.png",
    )

    # CSV with full tracking data (both objectives)
    csv_path = os.path.join(out_dir, f"scalability_{obj}_{layer_name}.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["generation", "time_s", "best_energy", "best_latency"])
        for g, t, en, lat in zip(gens, gen_times, gen_best_energy, gen_best_latency):
            en_str = f"{en:.6e}" if en is not None else "NaN"
            lat_str = f"{lat:.6e}" if lat is not None else "NaN"
            writer.writerow([g, f"{t:.4f}", en_str, lat_str])
    print(f"CSV saved : {csv_path}")

    return png_gen, png_time, csv_path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="GA convergence study: best objective vs generation and vs time."
    )
    parser.add_argument(
        "--mlir", required=True,
        help="Path to a single-layer Linalg MLIR file"
    )
    parser.add_argument(
        "--num-banks", type=int, default=65536,
        help="num_banks to inject when the MLIR file lacks it (default: 65536)"
    )
    parser.add_argument(
        "--arch", default=None,
        help="Architecture JSON (default: ../../data_config/dram.json relative to this script)"
    )
    parser.add_argument(
        "--framework", default="ESO",
        help="PIM framework name for energy params (default: ESO)"
    )
    parser.add_argument(
        "--objective", default="energy", choices=["energy", "latency"],
        help="Objective to minimise and plot (default: energy)"
    )
    parser.add_argument(
        "--population", type=int, default=64,
        help="GA population size (default: 64)"
    )
    parser.add_argument(
        "--generations", type=int, default=200,
        help="GA generations (default: 200)"
    )
    parser.add_argument(
        "--restarts", type=int, default=3,
        help="Independent GA restarts; best is plotted (default: 3)"
    )
    parser.add_argument(
        "--seed", type=int, default=0,
        help="Base random seed (default: 0)"
    )
    parser.add_argument(
        "--out-dir", default=None,
        help="Output directory (default: results_images/ next to this script)"
    )
    parser.add_argument(
        "--knobs", default=None,
        help="Path to knobs.json with IO weights (default: ../../data_config/knobs.json)"
    )
    args = parser.parse_args()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    arch_path = args.arch or os.path.abspath(
        os.path.join(script_dir, "..", "..", "data_config", "dram.json")
    )
    out_dir = args.out_dir or os.path.join(script_dir, "results_images")

    knobs_path = args.knobs or os.path.abspath(
        os.path.join(script_dir, "..", "..", "data_config", "knobs.json")
    )
    try:
        with open(knobs_path) as _kf:
            _kd = json.load(_kf)
        in_loading_weight = float(_kd.get("inLoadingWeight", 1.0))
        out_trans_weight  = float(_kd.get("outTransWeight",  1.0))
    except Exception:
        in_loading_weight = out_trans_weight = 1.0

    if not os.path.isfile(args.mlir):
        raise FileNotFoundError(f"MLIR file not found: {args.mlir}")
    if not os.path.isfile(arch_path):
        raise FileNotFoundError(f"Architecture JSON not found: {arch_path}")

    print(f"Loading layer   : {args.mlir}")
    spec = load_layer_mlir_default_banks(args.mlir, num_banks=args.num_banks)
    spec = apply_arch_from_file(spec, arch_path, args.framework)

    arch = spec_to_arch_analytical(spec)
    if arch is None:
        raise RuntimeError("Architecture fields not fully populated. Check --arch and dram.json.")

    layer_name = os.path.splitext(os.path.basename(args.mlir))[0]

    print(f"Kernel          : {spec.kernel}")
    print(f"Problem         : {spec.problem}")
    print(f"num_banks       : {spec.num_banks}  (PEs: {int(spec.num_banks / 64)})")
    print(f"Arch            : num_row={spec.num_row}, num_col={spec.num_col}, "
          f"data_width={spec.data_width}")
    print(f"Latency consts  : mul_lat={spec.mul_lat}, add_lat={spec.add_lat}")
    print(f"Energy consts   : mul_energy={spec.mul_energy}, add_energy={spec.add_energy}")
    print(f"IO weights      : in={in_loading_weight}, out={out_trans_weight}")
    print(f"Objective       : {args.objective}")
    print()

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

    print(f"GA settings: pop={cfg.population}, gen={cfg.generations}, restarts={args.restarts}")

    en_track, lat_track, times = run_scalability_best_restart(
        spec, cfg, arch, restarts=args.restarts, objective=args.objective,
        in_loading_weight=in_loading_weight,
        out_trans_weight=out_trans_weight,
    )

    if not any(v is not None for v in en_track):
        print("\nNo feasible solutions found across all restarts.")
        return

    print("\nGenerating plots ...")
    plot_convergence(en_track, lat_track, times, out_dir, layer_name, args.objective)
    print("Done.")


if __name__ == "__main__":
    main()
