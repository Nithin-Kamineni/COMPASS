#!/usr/bin/env python3
"""
GA optimisation of a single NN layer's memory layout with energy ("ALL") objective.

For each SLURM array task this script:
  1. Loads a single-layer MLIR file
  2. Runs the GA minimising energy = input_loadings*dw + output_transmissions*dw
                                     + mul_ops*banks*mul_energy + red_ops*banks*add_energy
  3. Writes the best mapping trace to  Result/GroupN.txt
  4. Writes per-layer analytics to     Result/GroupN_analytics.json

After all SLURM tasks finish, run merge_analytics.py to combine per-layer JSONs into
Result/Simulation_Performance.json.

Usage (single layer):
  /apps/python/3.10/bin/python3 run_simulation.py \\
      --mlir <layer.mlir>   required
      --group-idx N         required (1-based → GroupN.txt)
      --model resnet50      default
      --arch ../data_config/dram.json
      --framework ESO
      --population 64
      --generations 200
      --restarts 3
      --seed 0
      --result-dir Result/
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
from typing import List, Optional, Tuple

# ---------------------------------------------------------------------------
# sys.path: script lives at  GA-Mapping/Genetic_Algorithm/Simulation/
#           so go up 2 levels to reach GA-Mapping/
# ---------------------------------------------------------------------------
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_MAPPING_APPROCH = os.path.abspath(os.path.join(_SCRIPT_DIR, "..", ".."))
_ABLASIAN_STUDIES = os.path.join(_MAPPING_APPROCH, "Genetic_Algorithm", "Ablasian_Studies")
for _p in (_MAPPING_APPROCH, _ABLASIAN_STUDIES):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from Genetic_Algorithm.ga_optimizer import (  # noqa: E402
    GAConfig,
    PENALTY_FIT,
    apply_arch_from_file,
    crossover,
    decode_genome,
    load_problem_mlir,
    mutate,
    random_genome,
    spec_to_arch_analytical,
    tournament_select,
    _mutation_rate_for_generation,
)
from Genetic_Algorithm.milp_analytical import (  # noqa: E402
    ArchAnalytical,
    compute_conv2d_analytical,
    compute_gemm_analytical,
)
from Genetic_Algorithm.trace_simdram import (  # noqa: E402
    build_conv2d_trace,
    build_gemm_trace,
    parse_trace_to_layout_inputs,
)
from Genetic_Algorithm.jsonfile_saving import upsert_ga_result_json  # noqa: E402

# Reuse the objective helpers from ablation_study (tested, correct legality checks)
from ablation_study import (  # noqa: E402
    compute_energy,
    compute_energy_breakdown,
    compute_latency,
    evaluate_genome_ablation,
)


# ---------------------------------------------------------------------------
# IO weight loader
# ---------------------------------------------------------------------------

def _load_io_weights(knobs_path: str) -> Tuple[float, float]:
    """Return (in_loading_weight, out_trans_weight) from knobs.json; default 1.0 each."""
    try:
        with open(knobs_path) as f:
            k = json.load(f)
        return float(k.get("inLoadingWeight", 1.0)), float(k.get("outTransWeight", 1.0))
    except (FileNotFoundError, KeyError, ValueError):
        return 1.0, 1.0


# ---------------------------------------------------------------------------
# GA loop with energy objective (alpha=0)
# ---------------------------------------------------------------------------

def _run_ga_energy_once(
    spec,
    cfg: GAConfig,
    arch: ArchAnalytical,
    in_loading_weight: float = 3.98,
    out_trans_weight: float = 3.98,
) -> Tuple[Optional[List[int]], Optional[float], Optional[float]]:
    """
    Run one GA pass with alpha=0 (pure energy).
    Returns (best_genome, best_energy, best_latency), or (None, None, None) if no
    feasible solution was found.
    """
    rng = random.Random(cfg.seed)
    pop = [random_genome(spec, rng) for _ in range(cfg.population)]
    fit = [
        evaluate_genome_ablation(spec, g, 0.0, arch, 1.0, 1.0,
                                 in_loading_weight=in_loading_weight,
                                 out_trans_weight=out_trans_weight)[0]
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
            evaluate_genome_ablation(spec, g, 0.0, arch, 1.0, 1.0,
                                     in_loading_weight=in_loading_weight,
                                     out_trans_weight=out_trans_weight)[0]
            for g in pop
        ]

        if gen % 20 == 0 or gen == cfg.generations - 1:
            valid = [f for f in fit if f < PENALTY_FIT]
            best_val = min(valid) if valid else None
            val_str = "N/A" if best_val is None else f"{best_val:.4e}"
            print(f"  gen {gen:4d}/{cfg.generations - 1}: best energy = {val_str}")

    best_i = min(range(len(pop)), key=lambda i: fit[i])
    if fit[best_i] >= PENALTY_FIT:
        return None, None, None

    best_genome = pop[best_i]
    _, best_latency, best_energy = evaluate_genome_ablation(
        spec, best_genome, 0.0, arch, 1.0, 1.0,
        in_loading_weight=in_loading_weight,
        out_trans_weight=out_trans_weight,
    )
    return best_genome, best_energy, best_latency


def run_energy_with_restarts(
    spec,
    cfg: GAConfig,
    arch: ArchAnalytical,
    restarts: int,
    in_loading_weight: float = 3.98,
    out_trans_weight: float = 3.98,
) -> Tuple[Optional[List[int]], Optional[float], Optional[float]]:
    """Run GA `restarts` times; return the (genome, energy, latency) of the best restart."""
    best_energy: float = float("inf")
    best_genome: Optional[List[int]] = None
    best_latency: Optional[float] = None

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
        genome, energy, latency = _run_ga_energy_once(
            spec, cfg_r, arch,
            in_loading_weight=in_loading_weight,
            out_trans_weight=out_trans_weight,
        )
        if energy is not None and energy < best_energy:
            best_energy = energy
            best_genome = genome
            best_latency = latency

    return best_genome, best_energy if best_energy < float("inf") else None, best_latency


# ---------------------------------------------------------------------------
# Main per-layer driver
# ---------------------------------------------------------------------------

def run_one_layer(
    mlir_path: str,
    group_idx: int,
    model: str,
    arch_path: str,
    framework: str,
    population: int,
    generations: int,
    restarts: int,
    seed: int,
    result_dir: str,
    knobs_path: Optional[str] = None,
) -> Optional[dict]:
    layer_name = os.path.splitext(os.path.basename(mlir_path))[0]
    print(f"Layer           : {layer_name}")
    print(f"Group index     : {group_idx}")

    spec = load_problem_mlir(mlir_path)
    spec = apply_arch_from_file(spec, arch_path, framework)
    arch = spec_to_arch_analytical(spec)
    if arch is None:
        raise RuntimeError(
            "Architecture fields not fully populated. Check --arch and dram.json."
        )

    _knobs_path = knobs_path or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "..", "data_config", "knobs.json"
    )
    in_loading_weight, out_trans_weight = _load_io_weights(_knobs_path)

    print(f"Kernel          : {spec.kernel}")
    print(f"Problem         : {spec.problem}")
    print(f"num_banks (HW)  : {spec.num_banks}")
    print(f"data_width      : {spec.data_width}")
    print(f"IO weights      : in={in_loading_weight}, out={out_trans_weight}")
    print()

    cfg = GAConfig(
        population=population,
        generations=generations,
        mutation_rate=0.12,
        mutation_rate_start=0.25,
        crossover_rate=0.85,
        tournament_k=3,
        elite=5,
        immigration_rate=0.1,
        seed=seed,
    )

    print(f"GA settings     : pop={population}, gen={generations}, restarts={restarts}")
    best_genome, best_energy, best_latency = run_energy_with_restarts(
        spec, cfg, arch, restarts,
        in_loading_weight=in_loading_weight,
        out_trans_weight=out_trans_weight,
    )

    if best_genome is None or best_energy is None:
        print(f"\nERROR: No feasible solution found for {layer_name}")
        return None

    print(f"\nBest energy     : {best_energy:.6e}")
    if best_latency is not None:
        print(f"Best latency    : {best_latency:.6e}")

    # ---------- Generate trace text for GroupN.txt ----------
    triples, combs = decode_genome(spec, best_genome)
    if spec.kernel == "conv2d":
        assert combs is not None
        trace = build_conv2d_trace(
            spec.problem, spec.dilation, spec.stride, triples, combs
        )
    else:
        trace = build_gemm_trace(spec.problem, triples)

    # ---------- Write GroupN.txt ----------
    os.makedirs(result_dir, exist_ok=True)
    group_path = os.path.join(result_dir, f"Group{group_idx}.txt")
    with open(group_path, "w", encoding="utf-8") as f:
        f.write(trace)
    print(f"Mapping saved   : {group_path}")

    # ---------- Compute MILP snapshot for analytics ----------
    from Genetic_Algorithm.ga_optimizer import evaluate_full as _ef
    from Genetic_Algorithm.milp_analytical import snapshot_from_counts as _sfc
    _ev = _ef(spec, best_genome)
    snap = _sfc(_ev.counts, spec.hw)

    _b = _ev.breakdown
    breakdown = {"input_energy": _b.e_in, "output_energy": _b.e_out, "mul_energy": _b.e_mul,
                 "red_energy": _b.e_red, "total_energy": _b.total, "cost": _b.as_dict()}
    energy_check = breakdown["total_energy"]

    # ---------- Write Group{N}_analytics.json ----------
    layer_entry = {
        "layersname": layer_name,
        "mlir_path": os.path.abspath(mlir_path),
        "result_file": f"Group{group_idx}.txt",
        "kernel": spec.kernel,
        "fitness": best_energy,
        "energy": energy_check,
        "latency": best_latency,
        "seed": seed,
        "generations": generations,
        "population": population,
        "restarts": restarts,
        "mapping_framework": "ALL",
        "pim_framework": framework,
        "Problem": list(spec.problem),
        "DilationStride": [
            spec.dilation[0], spec.dilation[1],
            spec.stride[0],   spec.stride[1],
        ],
        "numBanks": snap.num_banks,
        "crossbarRows-total": snap.crossbar_rows_total,
        "crossbarColumns-total": snap.crossbar_cols_total,
        "Mul Operations": snap.mul_operations,
        "Red Operations": snap.red_operations,
        "Output Transmissions": snap.output_transmissions,
        "Input Loadings": snap.input_loadings,
        "finalOutCostVar": snap.final_out_cost_var,
        "finalInCostVar": snap.final_in_cost_var,
        "inLoadingWeight": in_loading_weight,
        "outTransWeight": out_trans_weight,
        "input_energy": breakdown["input_energy"],
        "output_energy": breakdown["output_energy"],
        "mul_energy": breakdown["mul_energy"],
        "red_energy": breakdown["red_energy"],
        "cost": breakdown["cost"],
    }

    analytics_path = os.path.join(result_dir, f"Group{group_idx}_analytics.json")
    with open(analytics_path, "w", encoding="utf-8") as f:
        json.dump({"model_name": model, "entry": layer_entry}, f, indent=2)
        f.write("\n")
    print(f"Analytics saved : {analytics_path}")
    return layer_entry


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run GA with energy objective on a single NN layer."
    )
    parser.add_argument("--mlir", required=True, help="Path to single-layer Linalg MLIR file")
    parser.add_argument(
        "--group-idx", type=int, required=True,
        help="1-based group index → writes Result/Group{N}.txt"
    )
    parser.add_argument("--model", default="resnet50", help="Model name for JSON key (default: resnet50)")
    parser.add_argument(
        "--arch", default=None,
        help="Architecture JSON (default: ../../data_config/dram.json relative to this script)"
    )
    parser.add_argument("--framework", default="ESO", help="PIM framework name (default: ESO)")
    parser.add_argument("--population", type=int, default=64)
    parser.add_argument("--generations", type=int, default=200)
    parser.add_argument("--restarts", type=int, default=3)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument(
        "--result-dir", default=None,
        help="Output directory (default: Result/ next to this script)"
    )
    parser.add_argument(
        "--knobs", default=None,
        help="Path to knobs.json with IO weights (default: ../../data_config/knobs.json)"
    )
    args = parser.parse_args()

    arch_path = args.arch or os.path.abspath(
        os.path.join(_SCRIPT_DIR, "..", "..", "data_config", "dram.json")
    )
    result_dir = args.result_dir or os.path.join(_SCRIPT_DIR, "Result")

    if not os.path.isfile(args.mlir):
        raise FileNotFoundError(f"MLIR file not found: {args.mlir}")
    if not os.path.isfile(arch_path):
        raise FileNotFoundError(f"Architecture JSON not found: {arch_path}")
    if args.group_idx < 1:
        raise ValueError("--group-idx must be >= 1")

    run_one_layer(
        mlir_path=args.mlir,
        group_idx=args.group_idx,
        model=args.model,
        arch_path=arch_path,
        framework=args.framework,
        population=args.population,
        generations=args.generations,
        restarts=args.restarts,
        seed=args.seed,
        result_dir=result_dir,
        knobs_path=args.knobs,
    )
    print("\nDone.")


if __name__ == "__main__":
    main()
