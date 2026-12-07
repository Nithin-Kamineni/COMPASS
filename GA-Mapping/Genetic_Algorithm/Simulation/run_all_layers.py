#!/usr/bin/env python3
"""
GA optimisation of every single-layer MLIR file for one model, run sequentially
in a single process (no SLURM array — avoids per-layer queue wait).

For each layer this script calls run_one_layer() (from run_simulation.py) which:
  1. Loads the layer MLIR file
  2. Runs the GA minimising energy
  3. Writes the best mapping trace to   Result/<model>/GroupN.txt
  4. Writes per-layer analytics to      Result/<model>/GroupN_analytics.json

After each layer, a lightweight record (layer name + energy breakdown) is upserted
into a single Result/AllResults.json shared across all models.

Usage:
  /apps/python/3.10/bin/python3 run_all_layers.py \\
      --model resnet50       required
      --banks 65536banks     default
      --arch ../data_config/dram.json
      --knobs ../data_config/knobs.json
      --framework majority
      --population 64
      --generations 200
      --restarts 3
      --seed 0
      --result-dir Result/<model>/
      --all-results-json Result/AllResults.json
"""
from __future__ import annotations

import argparse
import glob
import os
import sys

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_MAPPING_APPROCH = os.path.abspath(os.path.join(_SCRIPT_DIR, "..", ".."))
_ABLASIAN_STUDIES = os.path.join(_MAPPING_APPROCH, "Genetic_Algorithm", "Ablasian_Studies")
for _p in (_MAPPING_APPROCH, _ABLASIAN_STUDIES, _SCRIPT_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from run_simulation import run_one_layer  # noqa: E402
from Genetic_Algorithm.jsonfile_saving import upsert_ga_result_json  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run GA with energy objective on every layer of one model."
    )
    parser.add_argument("--model", required=True, help="Model name, e.g. resnet50 / efficientnet_b0 / bert")
    parser.add_argument("--banks", default="65536banks", help="Bank-size subfolder (default: 65536banks)")
    parser.add_argument(
        "--layer-dir", default=None,
        help="Override auto path nn_models/<model>/single_layers/<banks>/"
    )
    parser.add_argument(
        "--arch", default=None,
        help="Architecture JSON (default: ../../data_config/dram.json relative to this script)"
    )
    parser.add_argument(
        "--knobs", default=None,
        help="Path to knobs.json with IO weights (default: ../../data_config/knobs.json)"
    )
    parser.add_argument("--framework", default="majority", help="PIM framework name (default: majority)")
    parser.add_argument("--population", type=int, default=64)
    parser.add_argument("--generations", type=int, default=200)
    parser.add_argument("--restarts", type=int, default=3)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument(
        "--result-dir", default=None,
        help="Output directory (default: Result/<model>/ next to this script)"
    )
    parser.add_argument(
        "--all-results-json", default=None,
        help="Consolidated lightweight results JSON (default: Result/AllResults.json)"
    )
    parser.add_argument("--start-idx", type=int, default=1, help="Group{N}.txt numbering start (default: 1)")
    args = parser.parse_args()

    layer_dir = args.layer_dir or os.path.join(
        _MAPPING_APPROCH, "nn_models", args.model, "single_layers", args.banks
    )
    arch_path = args.arch or os.path.abspath(
        os.path.join(_SCRIPT_DIR, "..", "..", "data_config", "dram.json")
    )
    result_dir = args.result_dir or os.path.join(_SCRIPT_DIR, "Result", args.model)
    all_results_path = args.all_results_json or os.path.join(_SCRIPT_DIR, "Result", "AllResults.json")

    if not os.path.isdir(layer_dir):
        raise FileNotFoundError(f"Layer directory not found: {layer_dir}")
    if not os.path.isfile(arch_path):
        raise FileNotFoundError(f"Architecture JSON not found: {arch_path}")

    mlir_files = sorted(glob.glob(os.path.join(layer_dir, "*.mlir")))
    if not mlir_files:
        raise FileNotFoundError(f"No .mlir files found in {layer_dir}")

    print(f"Model       : {args.model} ({args.banks})")
    print(f"Layer dir   : {layer_dir}")
    print(f"Total layers: {len(mlir_files)}")
    print(f"Result dir  : {result_dir}")
    print(f"AllResults  : {all_results_path}")
    print()

    done = 0
    skipped = 0
    for i, mlir_path in enumerate(mlir_files, start=args.start_idx):
        print(f"=== [{i - args.start_idx + 1}/{len(mlir_files)}] {os.path.basename(mlir_path)} ===")
        layer_entry = run_one_layer(
            mlir_path=mlir_path,
            group_idx=i,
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
        if layer_entry is None:
            print("  SKIP: no feasible solution found")
            skipped += 1
            print()
            continue

        upsert_ga_result_json(all_results_path, args.model, {
            "layersname": layer_entry["layersname"],
            "total_energy": layer_entry["energy"],
            "input_energy": layer_entry["input_energy"],
            "output_energy": layer_entry["output_energy"],
            "mul_energy": layer_entry["mul_energy"],
            "red_energy": layer_entry["red_energy"],
        })
        done += 1
        print()

    print(f"Done: {done} layers processed, {skipped} skipped, for model {args.model}.")


if __name__ == "__main__":
    main()
