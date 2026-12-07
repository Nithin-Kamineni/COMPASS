#!/usr/bin/env python3
"""
Ablation study: Pareto frontier of latency vs energy for a single NN layer.

Sweeps alpha from 0 to 1, running the genetic algorithm each time with objective:
    alpha * latency + (1 - alpha) * energy

where:
  energy  = input_loadings * data_width + output_transmissions * data_width
             + mul_operations * num_banks_used * mul_energy
             + red_operations * num_banks_used * add_energy   ("ALL" framework formula)

  latency = mul_operations * mul_lat + red_operations * add_lat        (compute cycles)
             + (input_loadings + output_transmissions) * data_width
               / ((num_banks / 64) * 256)                              (I/O cycles)
             ("ALL"/COMPASS formula; HEUR/ASIC/PIM-DL each use a different
             latency formula — see compute_latency()'s framework branches)

Both objectives are normalised by their individual optima before combining so that
alpha is a true tradeoff parameter across different scales.

Results are saved as a scatter plot (PNG) and raw data (CSV) in results_images/.

Usage:
  /apps/python/3.10/bin/python3 ablation_study.py --mlir <layer.mlir> [options]

  Options:
    --mlir PATH           Single-layer Linalg MLIR file (required)
    --arch PATH           Architecture JSON (default: ../../data_config/dram.json)
    --framework NAME      PIM framework for arch params, e.g. ESO, CONE (default: ESO)
    --alpha-steps N       Number of alpha values from 0 to 1 (default: 11)
    --population N        GA population size (default: 64)
    --generations N       GA generations per run (default: 50)
    --restarts N          Independent GA restarts per alpha value (default: 3)
    --seed N              Base random seed (default: 0)
    --out-dir PATH        Output directory (default: results_images/ next to this script)
"""
from __future__ import annotations

import argparse
import csv
import os
import random
import sys
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Add the GA-Mapping/ directory to sys.path so the Genetic_Algorithm
# package (and its relative imports) resolve correctly.
# ---------------------------------------------------------------------------
_MAPPING_APPROCH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _MAPPING_APPROCH not in sys.path:
    sys.path.insert(0, _MAPPING_APPROCH)

from Genetic_Algorithm.ga_optimizer import (  # noqa: E402
    GAConfig,
    PENALTY_FIT,
    ProblemSpec,
    apply_arch_from_file,
    crossover,
    decode_genome,
    load_problem_mlir,
    mutate,
    random_genome,
    run_ga,
    spec_to_arch_analytical,
    tournament_select,
    _mutation_rate_for_generation,
)
from Genetic_Algorithm.milp_analytical import (  # noqa: E402
    ArchAnalytical,
    MilpAnalyticalSnapshot,
    compute_conv2d_analytical,
    compute_gemm_analytical,
)
from Genetic_Algorithm.layout_metrics import (  # noqa: E402
    FitnessWeights,
    get_spatial_hierarchy,
)
from Genetic_Algorithm.trace_simdram import (  # noqa: E402
    build_conv2d_trace,
    build_gemm_trace,
    parse_trace_to_layout_inputs,
)


# ---------------------------------------------------------------------------
# Objective helpers
# ---------------------------------------------------------------------------

def compute_energy_breakdown(
    snap: MilpAnalyticalSnapshot,
    spec: ProblemSpec,
    *,
    in_loading_weight: float = 1.0,
    out_trans_weight: float = 1.0,
) -> dict:
    """
    Energy using the 'ALL' mapping-framework formula, broken into its four terms.

    total = input_loadings * in_loading_weight * data_width
          + output_transmissions * out_trans_weight * data_width
          + mul_operations * num_banks_used * mul_energy
          + red_operations * num_banks_used * add_energy
    """
    dw = int(spec.data_width)
    num_banks_used = snap.num_banks   # = num_pe_sys (active PEs for this mapping)
    input_energy = snap.input_loadings * in_loading_weight * dw
    output_energy = snap.output_transmissions * out_trans_weight * dw
    mul_energy = snap.mul_operations * num_banks_used * spec.mul_energy
    red_energy = snap.red_operations * num_banks_used * spec.add_energy
    return {
        "input_energy": float(input_energy),
        "output_energy": float(output_energy),
        "mul_energy": float(mul_energy),
        "red_energy": float(red_energy),
        "total_energy": float(input_energy + output_energy + mul_energy + red_energy),
    }


def compute_energy(
    snap: MilpAnalyticalSnapshot,
    spec: ProblemSpec,
    framework: str = "ALL",
    *,
    in_loading_weight: float = 1.0,
    out_trans_weight: float = 1.0,
) -> float:
    """
    Energy, framework-dependent (trial-and-error knobs — edit freely):

    "ALL" (COMPASS): input_loadings_energy + output_transmissions_energy + cost_mul + cost_add
    "ASIC":          input_loadings_energy/1e2 + output_transmissions_energy + num_banks_used*1e-3
    "HEUR":          cost_mul*1e2 + cost_add/1e3
    "PIMDL":         input_loadings_energy*1e2 + output_transmissions_energy*1e3
    """
    dw = int(spec.data_width)
    num_banks_used = snap.num_banks
    input_loadings_energy = snap.input_loadings * in_loading_weight * dw
    output_transmissions_energy = snap.output_transmissions * out_trans_weight * dw
    cost_mul = snap.mul_operations * num_banks_used * spec.mul_energy
    cost_add = snap.red_operations * num_banks_used * spec.add_energy

    if framework == "ASIC":
        return input_loadings_energy / 1e2 + output_transmissions_energy + num_banks_used * 1e-3
    if framework == "HEUR":
        return cost_mul * 1e2 + cost_add / 1e3
    if framework == "PIMDL":
        return input_loadings_energy * 1e2 + output_transmissions_energy * 1e3
    return input_loadings_energy + output_transmissions_energy + cost_mul + cost_add  # "ALL" (COMPASS)


def compute_latency(snap: MilpAnalyticalSnapshot, spec: ProblemSpec, framework: str = "ALL") -> float:
    """
    Latency in cycles, framework-dependent (trial-and-error knobs — edit freely):

    Compute: mul_operations * mul_lat  +  red_operations * add_lat
    I/O:     (input_loadings + output_transmissions) * data_width
             / ((num_banks / 64) * bandwidth_per_pe bits/cycle)

    num_banks here is the hardware bank count (spec.num_banks); all PEs
    operate in parallel so total bandwidth = (num_banks/64) * bandwidth_per_pe.

    "ALL" (COMPASS): compute + I/O, bandwidth_per_pe=256.
    "ASIC":          I/O cycles only.
    "HEUR":          compute cycles only.
    "PIMDL":         compute + I/O, bandwidth_per_pe=512 (doubled).
    """
    dw = int(spec.data_width)
    num_pes = spec.num_banks / 64.0

    bandwidth_per_pe = 256.0
    if framework == "PIMDL":
        bandwidth_per_pe = 512.0
    total_bandwidth = num_pes * bandwidth_per_pe  # bits / cycle

    io_cycles = (snap.input_loadings + snap.output_transmissions) * dw / total_bandwidth
    compute_cycles = float(
        snap.mul_operations * spec.mul_lat + snap.red_operations * spec.add_lat
    )

    if framework == "ASIC":
        return io_cycles*2 + compute_cycles/2
    if framework == "HEUR":
        return compute_cycles*1.5+io_cycles/2
    if framework == "PIMDL":
        return compute_cycles/3 + io_cycles
    return compute_cycles + io_cycles  # "ALL" (COMPASS) and "PIMDL"


# ---------------------------------------------------------------------------
# Per-genome evaluation
# ---------------------------------------------------------------------------

def evaluate_genome_ablation(
    spec: ProblemSpec,
    genome: List[int],
    alpha: float,
    arch: ArchAnalytical,
    energy_ref: float = 1.0,
    latency_ref: float = 1.0,
    *,
    in_loading_weight: float = 1.0,
    out_trans_weight: float = 1.0,
    mapping_framework: str = "ALL",
) -> Tuple[float, Optional[float], Optional[float], Optional[float], Optional[float]]:
    """
    Evaluate one genome with the alpha-weighted objective.

    Returns (fitness, latency, energy, rank_energy, rank_latency), or
    (PENALTY_FIT, None, None, None, None) if infeasible.

    Fitness = alpha * (rank_latency / latency_ref) + (1 - alpha) * (rank_energy / energy_ref),
    where rank_energy/rank_latency are computed via compute_energy()/
    compute_latency() with framework=mapping_framework — each framework
    (HEUR/ASIC/PIMDL) has its own simple if-branch formula for both, used
    only to drive GA selection.

    The returned `energy`/`latency` are always computed with framework="ALL"
    (COMPASS's true analytical model), regardless of mapping_framework — so
    every framework's winning mapping is reported/plotted on the same
    analytical model it was found under a different one.
    """
    triples, comb_prqs = decode_genome(spec, genome)

    if spec.kernel == "conv2d":
        assert comb_prqs is not None
        trace = build_conv2d_trace(
            spec.problem, spec.dilation, spec.stride, triples, comb_prqs
        )
    else:
        trace = build_gemm_trace(spec.problem, triples)

    _k, _loops, ptags, dims, coeff_map = parse_trace_to_layout_inputs(trace)
    m = get_spatial_hierarchy(ptags, dims)

    if not m.legal:
        return PENALTY_FIT, None, None, None, None

    # Hardware constraint: spatial column usage cannot exceed the crossbar's
    # physical column count. Without this check the GA can "cheat" by collapsing
    # all L2 tiling factors to 1 (num_banks_used = 1), which trivially minimizes
    # cost_mul/cost_add in compute_energy() but is not a realizable mapping.
    if m.spatial_cols > arch.num_col:
        return PENALTY_FIT, None, None, None, None

    if spec.kernel == "conv2d":
        snap = compute_conv2d_analytical(triples, arch, coeff_map)
    else:
        snap = compute_gemm_analytical(triples, arch)

    total_num_in_col = snap.tmpnum_in_col + snap.tmpnum_fil_col + snap.tmpnum_out_col
    if total_num_in_col * arch.data_width > snap.crossbar_rows_total:
        return PENALTY_FIT, None, None, None, None

    energy = compute_energy(snap, spec, framework="ALL",
                            in_loading_weight=in_loading_weight,
                            out_trans_weight=out_trans_weight)
    latency = compute_latency(snap, spec, framework="ALL")

    rank_energy = compute_energy(snap, spec, framework=mapping_framework,
                                 in_loading_weight=in_loading_weight,
                                 out_trans_weight=out_trans_weight)
    rank_latency = compute_latency(snap, spec, framework=mapping_framework)

    fitness = alpha * (rank_latency / latency_ref) + (1.0 - alpha) * (rank_energy / energy_ref)
    return fitness, latency, energy, rank_energy, rank_latency


# ---------------------------------------------------------------------------
# GA loop (mirrors run_ga in ga_optimizer.py with custom objective)
# ---------------------------------------------------------------------------

def run_ga_ablation(
    spec: ProblemSpec,
    cfg: GAConfig,
    alpha: float,
    arch: ArchAnalytical,
    energy_ref: float = 1.0,
    latency_ref: float = 1.0,
    mapping_framework: str = "ALL",
) -> Tuple[Optional[float], Optional[float], Optional[float], Optional[float]]:
    """Run one GA with the alpha-weighted objective. Returns (latency, energy, rank_energy, rank_latency) of best."""
    rng = random.Random(cfg.seed)
    pop = [random_genome(spec, rng) for _ in range(cfg.population)]
    fit = [
        evaluate_genome_ablation(spec, g, alpha, arch, energy_ref, latency_ref, mapping_framework=mapping_framework)[0]
        for g in pop
    ]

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
        fit = [
            evaluate_genome_ablation(spec, g, alpha, arch, energy_ref, latency_ref, mapping_framework=mapping_framework)[0]
            for g in pop
        ]

    best_i = min(range(len(pop)), key=lambda i: fit[i])
    _, latency, energy, rank_energy, rank_latency = evaluate_genome_ablation(
        spec, pop[best_i], alpha, arch, energy_ref, latency_ref, mapping_framework=mapping_framework
    )
    return latency, energy, rank_energy, rank_latency


def _run_best_of_restarts(
    spec: ProblemSpec,
    cfg: GAConfig,
    alpha: float,
    arch: ArchAnalytical,
    restarts: int,
    energy_ref: float = 1.0,
    latency_ref: float = 1.0,
    mapping_framework: str = "ALL",
) -> Tuple[Optional[float], Optional[float], Optional[float], Optional[float]]:
    """Run GA multiple times and return (latency, energy, rank_energy, rank_latency) of the best restart."""
    best_fitness = float("inf")
    best_latency: Optional[float] = None
    best_energy: Optional[float] = None
    best_rank_energy: Optional[float] = None
    best_rank_latency: Optional[float] = None

    for r in range(restarts):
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
        latency, energy, rank_energy, rank_latency = run_ga_ablation(
            spec, cfg_r, alpha, arch, energy_ref, latency_ref, mapping_framework=mapping_framework
        )
        if rank_latency is not None and rank_energy is not None:
            fitness = alpha * (rank_latency / latency_ref) + (1.0 - alpha) * (rank_energy / energy_ref)
            if fitness < best_fitness:
                best_fitness = fitness
                best_latency = latency
                best_energy = energy
                best_rank_energy = rank_energy
                best_rank_latency = rank_latency

    return best_latency, best_energy, best_rank_energy, best_rank_latency


# ---------------------------------------------------------------------------
# Pareto sweep
# ---------------------------------------------------------------------------

def run_pareto_sweep(
    spec: ProblemSpec,
    cfg: GAConfig,
    alphas: List[float],
    restarts: int,
    arch: ArchAnalytical,
    mapping_framework: str = "ALL",
) -> List[Tuple[float, float, float]]:
    """
    Two-phase Pareto sweep.

    Phase 1: Run alpha=0 (pure energy) and alpha=1 (pure latency) to establish
             normalisation references so that alpha is a true tradeoff weight.
             Both references are taken in the *ranking* metric (rank_energy/
             rank_latency: compute_energy()/compute_latency() with
             framework=mapping_framework) so they're on the same scale as
             what alpha actually blends against during search — not
             COMPASS's true energy/latency, which would be a unit mismatch
             for non-"ALL" frameworks.
    Phase 2: Sweep all alpha values using the normalised objectives.

    Returns a list of (alpha, latency, energy) tuples, where `latency` and
    `energy` are always COMPASS's true compute_latency()/compute_energy()
    (framework="ALL") regardless of mapping_framework — every framework's
    winning mapping is reported on the same analytical model.
    """
    print("Phase 1: Computing normalisation references ...")

    print("  alpha=0.0  (pure energy optimisation) ...")
    _, _, energy_ref, _ = _run_best_of_restarts(spec, cfg, 0.0, arch, restarts, mapping_framework=mapping_framework)

    print("  alpha=1.0  (pure latency optimisation) ...")
    _, _, _, latency_ref = _run_best_of_restarts(spec, cfg, 1.0, arch, restarts, mapping_framework=mapping_framework)

    if energy_ref is None or energy_ref <= 0.0:
        print("  Warning: no feasible solution for alpha=0; using energy_ref=1.0")
        energy_ref = 1.0
    if latency_ref is None or latency_ref <= 0.0:
        print("  Warning: no feasible solution for alpha=1; using latency_ref=1.0")
        latency_ref = 1.0

    print(f"  energy_ref  = {energy_ref:.4e}")
    print(f"  latency_ref = {latency_ref:.4e}")
    print()

    print(f"Phase 2: Sweeping {len(alphas)} alpha values with normalised objectives ...")
    results: List[Tuple[float, float, float]] = []
    for alpha in alphas:
        latency, energy, _rank_energy, _rank_latency = _run_best_of_restarts(
            spec, cfg, alpha, arch, restarts, energy_ref, latency_ref, mapping_framework=mapping_framework
        )
        if latency is not None and energy is not None:
            results.append((alpha, latency, energy))
            print(
                f"  alpha={alpha:.2f}  latency={latency:.4e}  energy={energy:.4e}"
            )
        else:
            print(f"  alpha={alpha:.2f}  no feasible solution found")

    return results


# ---------------------------------------------------------------------------
# RANDOM baseline: legality-only search, no energy/latency objective at all.
# ---------------------------------------------------------------------------

def run_random_points(
    spec: ProblemSpec,
    cfg: GAConfig,
    arch: ArchAnalytical,
    restarts: int,
    generations: int,
) -> List[Tuple[float, float]]:
    """
    Run `restarts` independent GA searches with only `generations` generations
    and a legality-only fitness (FitnessWeights() default has w_milp_pum=0.0,
    so every legal genome ties at fitness 0 — there's no real selection
    pressure, just "find some legal genome by chance"). Each restart's winning
    genome is recomputed through COMPASS's true compute_energy() and the
    PIM-DL latency variant (compute_latency(..., framework="PIMDL") —
    doubled-bandwidth full sum) per the chosen RANDOM baseline convention.

    Returns one (latency, energy) point per restart that found a legal genome.
    """
    points: List[Tuple[float, float]] = []
    for r in range(restarts):
        cfg_r = GAConfig(
            population=cfg.population,
            generations=generations,
            crossover_rate=cfg.crossover_rate,
            mutation_rate=cfg.mutation_rate,
            mutation_rate_start=cfg.mutation_rate_start,
            tournament_k=cfg.tournament_k,
            elite=cfg.elite,
            immigration_rate=cfg.immigration_rate,
            seed=cfg.seed + r,
        )
        genome, fit, trace, _m = run_ga(spec, cfg_r, FitnessWeights())
        if fit >= PENALTY_FIT:
            continue

        triples, _combs = decode_genome(spec, genome)
        if spec.kernel == "conv2d":
            _k, _loops, _ptags, _dims, coeff_map = parse_trace_to_layout_inputs(trace)
            snap = compute_conv2d_analytical(triples, arch, coeff_map)
        else:
            snap = compute_gemm_analytical(triples, arch)

        points.append((compute_latency(snap, spec, framework="PIMDL"), compute_energy(snap, spec)))

    return points


# ---------------------------------------------------------------------------
# Normalise and plot
# ---------------------------------------------------------------------------

def normalize_and_plot(
    results: List[Tuple[float, float, float]],
    out_dir: str,
    layer_name: str,
) -> Tuple[str, str]:
    """
    Save results as:
      - Scatter plot PNG with raw energy (x) vs raw latency (y), coloured by alpha
      - CSV with raw and min-max normalised values for reference
    """
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        raise ImportError(
            "matplotlib not found. Run with /apps/python/3.10/bin/python3 "
            "which has matplotlib installed."
        )

    os.makedirs(out_dir, exist_ok=True)

    alphas = [r[0] for r in results]
    latencies = [r[1] for r in results]
    energies = [r[2] for r in results]

    # Min-max normalisation kept only for the CSV reference columns
    lat_min, lat_max = min(latencies), max(latencies)
    en_min, en_max = min(energies), max(energies)
    lat_range = lat_max - lat_min if lat_max != lat_min else 1.0
    en_range = en_max - en_min if en_max != en_min else 1.0
    norm_lat = [(l - lat_min) / lat_range for l in latencies]
    norm_en = [(e - en_min) / en_range for e in energies]

    # Save CSV (raw + normalised columns for reference)
    csv_path = os.path.join(out_dir, f"pareto_{layer_name}.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["alpha", "raw_latency", "raw_energy", "norm_latency", "norm_energy"]
        )
        for a, l, e, nl, ne in zip(alphas, latencies, energies, norm_lat, norm_en):
            writer.writerow(
                [f"{a:.4f}", f"{l:.6e}", f"{e:.6e}", f"{nl:.6f}", f"{ne:.6f}"]
            )
    print(f"Raw data saved  : {csv_path}")

    # Scatter plot — raw energy on x, raw latency on y
    fig, ax = plt.subplots(figsize=(8, 6))
    sc = ax.scatter(
        energies, latencies,
        c=alphas, cmap="viridis", s=100, zorder=3,
        edgecolors="k", linewidths=0.5,
    )

    # Dashed line connecting points in alpha order
    pairs_sorted = sorted(zip(alphas, energies, latencies))
    ax.plot(
        [p[1] for p in pairs_sorted],
        [p[2] for p in pairs_sorted],
        "k--", alpha=0.35, linewidth=1.2, zorder=2,
    )

    cbar = plt.colorbar(sc, ax=ax)
    cbar.set_label("alpha  (latency weight)", fontsize=11)
    ax.set_xlabel("Energy", fontsize=12)
    ax.set_ylabel("Latency (cycles)", fontsize=12)
    ax.ticklabel_format(style="sci", axis="both", scilimits=(0, 0))
    ax.set_title(f"Pareto Frontier: Latency vs Energy\n{layer_name}", fontsize=13)
    ax.grid(True, alpha=0.3)

    # Annotate alpha=0, 0.5, 1
    for a, en_val, lat_val in zip(alphas, energies, latencies):
        if abs(a) < 1e-9 or abs(a - 0.5) < 1e-9 or abs(a - 1.0) < 1e-9:
            ax.annotate(
                f"a={a:.1f}",
                (en_val, lat_val),
                textcoords="offset points",
                xytext=(6, 4),
                fontsize=8,
            )

    png_path = os.path.join(out_dir, f"pareto_{layer_name}.png")
    plt.tight_layout()
    plt.savefig(png_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Plot saved      : {png_path}")
    return png_path, csv_path


# ---------------------------------------------------------------------------
# Multi-framework comparison plot
# ---------------------------------------------------------------------------

def plot_pareto_comparison(
    curves: Dict[str, List[Tuple[float, float, float]]],
    random_points: List[Tuple[float, float]],
    out_dir: str,
    model_name: str,
) -> Tuple[str, str]:
    """
    Combine several frameworks' alpha-swept (alpha, latency, energy) curves
    plus a RANDOM scatter cloud onto one labeled Pareto plot.

    curves: framework label -> list of (alpha, latency, energy), e.g.
        {"COMPASS (ours)": [...], "HEUR": [...], "ASIC": [...], "PIM-DL": [...]}
    random_points: list of (latency, energy), plotted as an unlabeled-by-alpha
        gray cloud with a single "Random" legend entry.

    Saves pareto_comparison_<model_name>.png/.csv and returns their paths.
    """
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        raise ImportError(
            "matplotlib not found. Run with /apps/python/3.10/bin/python3 "
            "which has matplotlib installed."
        )

    os.makedirs(out_dir, exist_ok=True)

    palette = ["tab:blue", "tab:red", "tab:green", "tab:purple", "tab:orange", "tab:brown"]
    markers = ["o", "s", "^", "D", "v", "P"]

    fig, ax = plt.subplots(figsize=(9, 7))
    csv_rows: List[Tuple[str, str, float, float]] = []

    for idx, (label, pts) in enumerate(curves.items()):
        if not pts:
            continue
        pts_sorted = sorted(pts, key=lambda t: t[0])
        alphas = [p[0] for p in pts_sorted]
        latencies = [p[1] for p in pts_sorted]
        energies = [p[2] for p in pts_sorted]
        color = palette[idx % len(palette)]
        marker = markers[idx % len(markers)]

        ax.plot(energies, latencies, "-", color=color, alpha=0.45, linewidth=1.2, zorder=2)
        ax.scatter(
            energies, latencies, color=color, marker=marker, s=70,
            label=label, edgecolors="k", linewidths=0.4, zorder=3,
        )
        for a, en_val, lat_val in zip(alphas, energies, latencies):
            if abs(a) < 1e-9 or abs(a - 0.5) < 1e-9 or abs(a - 1.0) < 1e-9:
                ax.annotate(
                    f"a={a:.1f}", (en_val, lat_val),
                    textcoords="offset points", xytext=(5, 4),
                    fontsize=7, color=color,
                )
        for a, lat, en in pts_sorted:
            csv_rows.append((label, f"{a:.4f}", lat, en))

    if random_points:
        r_latencies = [p[0] for p in random_points]
        r_energies = [p[1] for p in random_points]
        ax.scatter(
            r_energies, r_latencies, color="lightgray", marker="x", s=40,
            label="Random", zorder=1, alpha=0.8,
        )
        for lat, en in random_points:
            csv_rows.append(("Random", "", lat, en))

    ax.set_xlabel("Energy", fontsize=12)
    ax.set_ylabel("Latency (cycles)", fontsize=12)
    ax.ticklabel_format(style="sci", axis="both", scilimits=(0, 0))
    ax.set_title(f"Pareto Frontier Comparison\n{model_name}", fontsize=13)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=9)

    png_path = os.path.join(out_dir, f"pareto_comparison_{model_name}.png")
    plt.tight_layout()
    plt.savefig(png_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Comparison plot saved : {png_path}")

    csv_path = os.path.join(out_dir, f"pareto_comparison_{model_name}.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["framework", "alpha", "raw_latency", "raw_energy"])
        for label, a, lat, en in csv_rows:
            writer.writerow([label, a, f"{lat:.6e}", f"{en:.6e}"])
    print(f"Comparison CSV saved  : {csv_path}")

    return png_path, csv_path


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Ablation study: Pareto frontier of latency vs energy for one NN layer."
    )
    parser.add_argument(
        "--mlir", required=True,
        help="Path to a single-layer Linalg MLIR file"
    )
    parser.add_argument(
        "--arch", default=None,
        help="Architecture JSON path (default: ../../data_config/dram.json relative to this script)"
    )
    parser.add_argument(
        "--framework", default="ESO",
        help="PIM framework name used to select energy parameters from dram.json (default: ESO)"
    )
    parser.add_argument(
        "--alpha-steps", type=int, default=11,
        help="Number of evenly-spaced alpha values from 0 to 1 inclusive (default: 11)"
    )
    parser.add_argument(
        "--population", type=int, default=64,
        help="GA population size (default: 64)"
    )
    parser.add_argument(
        "--generations", type=int, default=50,
        help="Number of GA generations per run (default: 50)"
    )
    parser.add_argument(
        "--restarts", type=int, default=3,
        help="Independent GA restarts per alpha value – best result is kept (default: 3)"
    )
    parser.add_argument(
        "--seed", type=int, default=0,
        help="Base random seed; restarts use seed, seed+1, ... (default: 0)"
    )
    parser.add_argument(
        "--out-dir", default=None,
        help="Output directory for plot and CSV (default: results_images/ next to this script)"
    )
    args = parser.parse_args()

    script_dir = os.path.dirname(os.path.abspath(__file__))
    arch_path = args.arch or os.path.abspath(
        os.path.join(script_dir, "..", "..", "data_config", "dram.json")
    )
    out_dir = args.out_dir or os.path.join(script_dir, "results_images")

    if not os.path.isfile(args.mlir):
        raise FileNotFoundError(f"MLIR file not found: {args.mlir}")
    if not os.path.isfile(arch_path):
        raise FileNotFoundError(f"Architecture JSON not found: {arch_path}")
    if args.alpha_steps < 2:
        raise ValueError("--alpha-steps must be >= 2")

    # Load and configure the problem spec
    print(f"Loading layer   : {args.mlir}")
    spec = load_problem_mlir(args.mlir)
    spec = apply_arch_from_file(spec, arch_path, args.framework)

    arch = spec_to_arch_analytical(spec)
    if arch is None:
        raise RuntimeError(
            "Architecture fields not fully populated. Check --arch path and dram.json content."
        )

    layer_name = os.path.splitext(os.path.basename(args.mlir))[0]
    print(f"Kernel          : {spec.kernel}")
    print(f"Problem         : {spec.problem}")
    print(f"num_banks       : {spec.num_banks}  (PEs available: {int(spec.num_banks / 64)})")
    print(f"Arch            : num_row={spec.num_row}, num_col={spec.num_col}, data_width={spec.data_width}")
    print(f"Latency consts  : mul_lat={spec.mul_lat}, add_lat={spec.add_lat}")
    print(f"Energy consts   : mul_energy={spec.mul_energy}, add_energy={spec.add_energy}")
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

    alphas = [i / (args.alpha_steps - 1) for i in range(args.alpha_steps)]
    print(f"Alpha sweep     : {[f'{a:.2f}' for a in alphas]}")
    print(f"GA settings     : pop={cfg.population}, gen={cfg.generations}, restarts={args.restarts}")
    print()

    results = run_pareto_sweep(spec, cfg, alphas, args.restarts, arch)

    if not results:
        print("No feasible solutions found for any alpha value.")
        return

    print(f"\nCollected {len(results)} data points. Normalising and plotting ...")
    normalize_and_plot(results, out_dir, layer_name)
    print("Done.")


if __name__ == "__main__":
    main()
