#!/usr/bin/env python3
"""
Post-processing analysis for the ResNet50 scalability study.

Reads per-layer CSVs produced by ablasian_scalability.py, identifies layers
where the GA objective improves *gradually* across generations (as opposed to
converging within the first few generations), and produces overlay comparison
plots for those layers.

Gradual convergence criterion
------------------------------
For each layer's best_energy (or best_latency) curve:

    total_improvement  = values[0] - values[-1]
    second_half_impr   = values[midpoint] - values[-1]
    fraction           = second_half_impr / total_improvement

A layer is "gradual" when fraction >= --gradual-threshold (default 0.15).
That is, at least 15% of the total improvement occurs after the halfway
point in generations.

Outputs (all written to --out-dir)
------------------------------------
  gradual_layers_summary.txt  — ranked list of gradual layers with metrics
  gradual_overlay_vs_gen.png  — normalised curves overlaid, x = norm generation
  gradual_overlay_vs_time.png — normalised curves overlaid, x = wall-clock seconds

Usage:
  /apps/python/3.10/bin/python3 analyze_gradual_convergence.py \\
      --results-dir  results_images/   [default: results_images/ next to this script]
      --objective    energy            [default: energy]
      --gradual-threshold 0.15         [default: 0.15]
      --out-dir      results_images/   [default: same as --results-dir]
"""
from __future__ import annotations

import argparse
import csv
import glob
import math
import os
import sys
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# CSV loading
# ---------------------------------------------------------------------------

def load_csv(csv_path: str, objective: str) -> Tuple[List[float], List[float], List[float]]:
    """
    Load a scalability CSV produced by ablasian_scalability.py.

    Returns (generations, time_s, obj_values) where obj_values are the
    best_energy or best_latency column values (NaN rows excluded).
    """
    col = "best_energy" if objective == "energy" else "best_latency"
    generations: List[float] = []
    times: List[float] = []
    values: List[float] = []

    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            v = row[col]
            if v.strip().lower() == "nan":
                continue
            generations.append(float(row["generation"]))
            times.append(float(row["time_s"]))
            values.append(float(v))

    return generations, times, values


# ---------------------------------------------------------------------------
# Gradual convergence detection
# ---------------------------------------------------------------------------

def gradual_fraction(values: List[float]) -> Optional[float]:
    """
    Fraction of total improvement that occurs in the second half of generations.
    Returns None if there is no improvement (flat or empty curve).
    """
    if len(values) < 4:
        return None
    total = values[0] - values[-1]
    if total <= 0:
        return None
    mid = len(values) // 2
    second_half = values[mid] - values[-1]
    return second_half / total


def is_gradual(values: List[float], threshold: float) -> bool:
    frac = gradual_fraction(values)
    if frac is None:
        return False
    return frac >= threshold


# ---------------------------------------------------------------------------
# Normalisation helpers for overlay plots
# ---------------------------------------------------------------------------

def normalise_values(values: List[float]) -> List[float]:
    """Map values so that start=1.0 and end=0.0 (improvement shown as descent from 1 to 0)."""
    v0, vf = values[0], values[-1]
    span = v0 - vf
    if span == 0:
        return [0.0] * len(values)
    return [(v - vf) / span for v in values]


def normalise_generations(gens: List[float]) -> List[float]:
    """Map generation index so that first=0.0 and last=1.0."""
    if not gens:
        return []
    g0, gf = gens[0], gens[-1]
    span = gf - g0
    if span == 0:
        return [0.0] * len(gens)
    return [(g - g0) / span for g in gens]


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------

def plot_overlay(
    layer_data: Dict[str, Tuple[List[float], List[float], List[float]]],
    x_mode: str,  # "gen" or "time"
    objective: str,
    out_path: str,
) -> None:
    """
    Overlay plot of normalised convergence curves.

    x_mode="gen"  → x = normalised generation (0–1)
    x_mode="time" → x = raw wall-clock seconds
    """
    try:
        import matplotlib.pyplot as plt
        import matplotlib.cm as cm
    except ImportError:
        raise ImportError("matplotlib not found. Use /apps/python/3.10/bin/python3.")

    fig, ax = plt.subplots(figsize=(10, 6))
    cmap = cm.get_cmap("tab20", max(len(layer_data), 1))

    obj_label = "Energy" if objective == "energy" else "Latency"

    for idx, (layer_name, (gens, times, values)) in enumerate(sorted(layer_data.items())):
        norm_y = normalise_values(values)
        if x_mode == "gen":
            x_vals = normalise_generations(gens)
            x_label = "Normalised Generation (0 = start, 1 = end)"
        else:
            x_vals = times
            x_label = "Wall-clock time (s)"

        short_name = layer_name.replace("layerinfo.resnet50.", "").replace(".linalg", "")
        ax.plot(
            x_vals, norm_y,
            label=short_name,
            color=cmap(idx),
            linewidth=1.8,
            alpha=0.85,
        )

    ax.set_xlabel(x_label, fontsize=12)
    ax.set_ylabel(f"Normalised {obj_label}  (1=start, 0=end)", fontsize=12)
    title_suffix = "vs Normalised Generation" if x_mode == "gen" else "vs Wall-clock Time"
    ax.set_title(
        f"Gradual-Convergence Layers — {obj_label} {title_suffix}\n"
        f"({len(layer_data)} layers shown)",
        fontsize=13,
    )
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8, loc="upper right", ncol=2)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Plot saved: {out_path}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_results = os.path.join(script_dir, "results_images")

    parser = argparse.ArgumentParser(
        description="Identify gradually-converging ResNet50 layers and plot overlays."
    )
    parser.add_argument(
        "--results-dir", default=default_results,
        help="Directory containing scalability CSVs (default: results_images/ next to this script)"
    )
    parser.add_argument(
        "--objective", default="energy", choices=["energy", "latency"],
        help="Objective column to analyse (default: energy)"
    )
    parser.add_argument(
        "--gradual-threshold", type=float, default=0.15,
        help="Min fraction of improvement in second half to qualify as gradual (default: 0.15)"
    )
    parser.add_argument(
        "--out-dir", default=None,
        help="Output directory for summary and overlay plots (default: same as --results-dir)"
    )
    args = parser.parse_args()

    results_dir = os.path.abspath(args.results_dir)
    out_dir = os.path.abspath(args.out_dir) if args.out_dir else results_dir
    os.makedirs(out_dir, exist_ok=True)

    # Discover CSVs
    pattern = os.path.join(results_dir, f"scalability_{args.objective}_*.csv")
    csv_paths = sorted(glob.glob(pattern))

    if not csv_paths:
        print(f"No CSVs found matching: {pattern}")
        sys.exit(1)

    print(f"Found {len(csv_paths)} CSV(s) in {results_dir}")
    print(f"Objective       : {args.objective}")
    print(f"Gradual threshold: {args.gradual_threshold:.2f} ({args.gradual_threshold*100:.0f}%)")
    print()

    # Load and classify
    gradual: Dict[str, Tuple[List[float], List[float], List[float]]] = {}
    fast: List[str] = []
    skipped: List[str] = []

    for path in csv_paths:
        csv_name = os.path.basename(path)
        # Strip prefix and suffix to get layer name
        prefix = f"scalability_{args.objective}_"
        layer_name = csv_name[len(prefix):].removesuffix(".csv")

        try:
            gens, times, values = load_csv(path, args.objective)
        except Exception as e:
            print(f"  SKIP {csv_name}: {e}")
            skipped.append(layer_name)
            continue

        if len(values) < 4:
            skipped.append(layer_name)
            continue

        frac = gradual_fraction(values)
        if frac is None:
            # No improvement at all
            fast.append(layer_name)
            continue

        if frac >= args.gradual_threshold:
            gradual[layer_name] = (gens, times, values)
        else:
            fast.append(layer_name)

    print(f"Gradual layers : {len(gradual)}")
    print(f"Fast layers    : {len(fast)}")
    print(f"Skipped        : {len(skipped)}")
    print()

    # Summary text file
    summary_path = os.path.join(out_dir, "gradual_layers_summary.txt")
    with open(summary_path, "w") as f:
        f.write(f"Gradual convergence analysis — objective: {args.objective}\n")
        f.write(f"Threshold: {args.gradual_threshold:.2f} ({args.gradual_threshold*100:.0f}% of improvement in second half)\n")
        f.write(f"Total CSVs scanned: {len(csv_paths)}\n\n")

        f.write(f"{'Layer':<55}  {'fraction':>8}  {'total_impr':>12}  {'start':>12}  {'end':>12}\n")
        f.write("-" * 105 + "\n")

        # Sort gradual by fraction descending
        sorted_gradual = sorted(
            gradual.items(),
            key=lambda kv: gradual_fraction(kv[1][2]) or 0,
            reverse=True,
        )
        for layer_name, (_, _, values) in sorted_gradual:
            frac = gradual_fraction(values)
            total_impr = values[0] - values[-1]
            f.write(
                f"{layer_name:<55}  {frac:>8.3f}  {total_impr:>12.4e}  "
                f"{values[0]:>12.4e}  {values[-1]:>12.4e}\n"
            )

        if fast:
            f.write(f"\n\nFast-converging layers ({len(fast)}):\n")
            for name in sorted(fast):
                f.write(f"  {name}\n")

        if skipped:
            f.write(f"\nSkipped ({len(skipped)}):\n")
            for name in sorted(skipped):
                f.write(f"  {name}\n")

    print(f"Summary saved  : {summary_path}")

    # Print gradual layers to stdout
    if sorted_gradual:
        print(f"\n{'Layer':<55}  {'2nd-half fraction':>18}  {'total improvement':>18}")
        print("-" * 95)
        for layer_name, (_, _, values) in sorted_gradual:
            frac = gradual_fraction(values)
            total_impr = values[0] - values[-1]
            print(f"{layer_name:<55}  {frac:>18.3f}  {total_impr:>18.4e}")
    else:
        print("No gradually-converging layers found. Try lowering --gradual-threshold.")
        return

    print()

    # Overlay plots
    plot_overlay(
        gradual,
        x_mode="gen",
        objective=args.objective,
        out_path=os.path.join(out_dir, f"gradual_overlay_{args.objective}_vs_gen.png"),
    )
    plot_overlay(
        gradual,
        x_mode="time",
        objective=args.objective,
        out_path=os.path.join(out_dir, f"gradual_overlay_{args.objective}_vs_time.png"),
    )

    print("\nDone.")


if __name__ == "__main__":
    main()
