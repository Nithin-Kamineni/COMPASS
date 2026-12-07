#!/usr/bin/env python3
"""Compute average ReRAM-row writes per model from GA mapping results."""

import argparse
import json

# ----------------------------------------------------------------------------
# CONFIG - edit these defaults here, or override via CLI flags / run_lifetime.sh
# ----------------------------------------------------------------------------
JSON_PATH = (
    "/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping/Genetic_Algorithm/"
    "Mapping_Results_MAGIC/ALL/Main_GA_Analytical_Performance.json"
)
WRITES_PER_MUL = 2592   # writes incurred per multiplication
WRITES_PER_RED = 162    # writes incurred per reduction
TOTAL_ROWS = 67108864   # total ReRAM rows across all crossbars (2GB HBM_PIM)
# ----------------------------------------------------------------------------


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json-path", default=JSON_PATH,
                         help="Path to Main_GA_Analytical_Performance.json")
    parser.add_argument("--writes-per-mul", type=float, default=WRITES_PER_MUL,
                         help="Writes incurred per multiplication")
    parser.add_argument("--writes-per-red", type=float, default=WRITES_PER_RED,
                         help="Writes incurred per reduction")
    parser.add_argument("--total-rows", type=float, default=TOTAL_ROWS,
                         help="Total ReRAM rows across all crossbars")
    return parser.parse_args()


def compute_model_writes(layers, writes_per_mul, writes_per_red):
    """Sum total_writes across all layers of a model (no per-layer printing)."""
    total_writes_model = 0.0
    for layer in layers:
        num_banks = layer["numBanks"]
        mul_ops = layer["Mul Operations"]
        red_ops = layer["Red Operations"]

        total_multiplications = mul_ops * num_banks
        total_reductions = red_ops * num_banks
        total_writes_layer = (
            total_multiplications * writes_per_mul
            + total_reductions * writes_per_red
        )
        total_writes_model += total_writes_layer
    return total_writes_model


def main():
    args = parse_args()

    with open(args.json_path) as f:
        data = json.load(f)

    summary = []

    for model in data["model_names"]:
        layers = data[model]
        total_writes_model = compute_model_writes(
            layers, args.writes_per_mul, args.writes_per_red
        )
        average_writes = total_writes_model / args.total_rows

        print(f"=== {model} ===")
        print(f"  total_writes = {total_writes_model:,.0f}")
        print(f"  average_writes = total_writes / TOTAL_ROWS")
        print(f"                  = {total_writes_model:,.0f} / {args.total_rows:,.0f}")
        print(f"                  = {average_writes:,.6f}")
        print()

        summary.append((model, total_writes_model, average_writes))

    header = f"{'model':<16}{'total_writes':>20}{'average_writes':>20}"
    print("=== Summary ===")
    print(header)
    print("-" * len(header))
    for model, total_writes_model, average_writes in summary:
        print(f"{model:<16}{total_writes_model:>20,.0f}{average_writes:>20,.6f}")


if __name__ == "__main__":
    main()
