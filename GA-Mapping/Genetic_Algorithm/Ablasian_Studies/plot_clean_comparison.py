#!/usr/bin/env python3
"""
Re-plot the COMPASS-vs-baselines comparison from the already-computed CSV
(pareto_comparison_<model>.csv) — no GA, no energy/latency recomputation.

Only COMPASS gets a connecting curve, extended all the way to the edges of
the plot (not just past its first/last real point) so it reads as an
open-ended frontier rather than a line segment. HEUR, ASIC, PIM-DL, and
Random are drawn as bare points with no connecting line.

Usage:
  /apps/python/3.10/bin/python3 plot_clean_comparison.py [options]

  Options:
    --model NAME        Model name (default: efficientnet_b0)
    --csv PATH          Input CSV (default: results_images/aggregate/<model>/pareto_comparison_<model>.csv)
    --out PATH          Output PNG (default: results_images/aggregate/<model>/pareto_comparison_clean_<model>.png)
    --xlim-right F      Truncate the energy axis at this value (default: 2e12)
    --ylim-top F        Truncate the latency axis at this value (default: 3e7)
    --pimdl-max-energy F  Drop PIM-DL points with energy above this value (default: 1e12)
    --hide-pimdl          Remove PIM-DL entirely from the graph
"""
from __future__ import annotations

import argparse
import csv
import os
from typing import Dict, List, Optional, Tuple

# label -> (color, marker)
STYLE = {
    "COMPASS (ours)": ("tab:blue", "o"),
    "HEUR": ("tab:red", "s"),
    "ASIC": ("tab:green", "^"),
    "PIM-DL": ("tab:purple", "D"),
    "Random": ("black", "x"),
}

# All text sizes for the plot, in one place — edit freely.
FONT_SIZES = {
    "title": 13,
    "axis_label": 28,
    "tick_label": 28,
    "legend": 24,
    "annotation": 28,
}


def load_points(csv_path: str) -> Dict[str, List[Tuple[float, float, float]]]:
    """framework -> list of (alpha_or_nan, latency, energy)."""
    points: Dict[str, List[Tuple[float, float, float]]] = {}
    with open(csv_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            label = row["framework"]
            alpha = float(row["alpha"]) if row["alpha"].strip() else float("nan")
            latency = float(row["raw_latency"])
            energy = float(row["raw_energy"])
            points.setdefault(label, []).append((alpha, latency, energy))
    return points


def extend_to_box(
    p_near: Tuple[float, float],
    p_far: Tuple[float, float],
    x_left: float,
    x_right: float,
    y_bottom: float,
    y_top: float,
) -> Tuple[float, float]:
    """
    Extrapolate p_far outward, continuing the direction from p_near to p_far,
    until the ray exits the [x_left, x_right] x [y_bottom, y_top] box —
    i.e. extend exactly to whichever box edge is hit first, no further.
    """
    dx = p_far[0] - p_near[0]
    dy = p_far[1] - p_near[1]
    if dx == 0 and dy == 0:
        return p_far

    candidates: List[float] = []
    if dx > 0:
        candidates.append((x_right - p_far[0]) / dx)
    elif dx < 0:
        candidates.append((x_left - p_far[0]) / dx)
    if dy > 0:
        candidates.append((y_top - p_far[1]) / dy)
    elif dy < 0:
        candidates.append((y_bottom - p_far[1]) / dy)

    candidates = [t for t in candidates if t > 0]
    if not candidates:
        return p_far
    t = min(candidates)
    return (p_far[0] + t * dx, p_far[1] + t * dy)


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean COMPASS-vs-baselines Pareto plot from existing CSV.")
    parser.add_argument("--model", default="efficientnet_b0", help="Model name (default: efficientnet_b0)")
    parser.add_argument("--csv", default=None, help="Input CSV path (default: results_images/aggregate/<model>/pareto_comparison_<model>.csv)")
    parser.add_argument("--out", default=None, help="Output PNG path (default: results_images/aggregate/<model>/pareto_comparison_clean_<model>.png)")
    parser.add_argument("--xlim-right", type=float, default=2e12, help="Truncate the energy axis at this value (default: 2e12)")
    parser.add_argument("--ylim-top", type=float, default=3e7, help="Truncate the latency axis at this value (default: 3e7)")
    parser.add_argument("--pimdl-max-energy", type=float, default=1e12, help="Drop PIM-DL points with energy above this value, plotting only (default: 1e12)")
    parser.add_argument("--hide-pimdl", action="store_true", help="Remove PIM-DL entirely from the graph")
    args = parser.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    model_dir = os.path.join(here, "results_images", "aggregate", args.model)
    csv_path = args.csv or os.path.join(model_dir, f"pareto_comparison_{args.model}.csv")
    out_path = args.out or os.path.join(model_dir, f"pareto_comparison_clean_{args.model}.png")

    if not os.path.isfile(csv_path):
        raise FileNotFoundError(f"Input CSV not found: {csv_path}")

    try:
        import matplotlib.pyplot as plt
    except ImportError:
        raise ImportError(
            "matplotlib not found. Run with /apps/python/3.10/bin/python3 which has matplotlib installed."
        )

    points = load_points(csv_path)

    if args.hide_pimdl:
        points.pop("PIM-DL", None)
    elif "PIM-DL" in points:
        points["PIM-DL"] = [p for p in points["PIM-DL"] if p[2] <= args.pimdl_max_energy]

    # Plot box used both to clip/truncate the view and as the target for the
    # COMPASS line's extension (so the line is computed to land exactly on
    # the box edge, rather than relying on matplotlib to clip an overshoot).
    all_energies = [p[2] for pts in points.values() for p in pts]
    all_latencies = [p[1] for pts in points.values() for p in pts]
    margin = 0.05 * (max(all_energies) - min(all_energies))
    x_left = min(all_energies) - margin
    x_right = args.xlim_right
    y_bottom = 0.0
    y_top = args.ylim_top

    fig, ax = plt.subplots(figsize=(9, 7))

    for label, (color, marker) in STYLE.items():
        pts = points.get(label)
        if not pts:
            continue

        if label == "COMPASS (ours)":
            pts_sorted = sorted(pts, key=lambda t: t[0])
            energies = [p[2] for p in pts_sorted]
            latencies = [p[1] for p in pts_sorted]

            start_ext = extend_to_box(
                (energies[1], latencies[1]), (energies[0], latencies[0]),
                x_left, x_right, y_bottom, y_top,
            ) if len(pts_sorted) > 1 else (energies[0], latencies[0])
            end_ext = extend_to_box(
                (energies[-2], latencies[-2]), (energies[-1], latencies[-1]),
                x_left, x_right, y_bottom, y_top,
            ) if len(pts_sorted) > 1 else (energies[-1], latencies[-1])

            ax.plot(
                [start_ext[0]] + energies + [end_ext[0]],
                [start_ext[1]] + latencies + [end_ext[1]],
                "-", color=color, linewidth=1.5, zorder=2,
            )
            ax.scatter(
                energies, latencies, color=color, marker=marker, s=70,
                label=label, edgecolors="k", linewidths=0.4, zorder=3,
            )
            for a, en_val, lat_val in pts_sorted:
                if abs(a) < 1e-9 or abs(a - 0.5) < 1e-9 or abs(a - 1.0) < 1e-9:
                    ax.annotate(
                        f"a={a:.1f}", (en_val, lat_val),
                        textcoords="offset points", xytext=(5, 4),
                        fontsize=FONT_SIZES["annotation"], color=color,
                    )
        elif label == "Random":
            energies = [p[2] for p in pts]
            latencies = [p[1] for p in pts]
            ax.scatter(
                energies, latencies, color=color, marker=marker, s=110,
                label=label, linewidths=2.5, zorder=4,
            )
        else:
            energies = [p[2] for p in pts]
            latencies = [p[1] for p in pts]
            ax.scatter(
                energies, latencies, color=color, marker=marker, s=70,
                label=label, edgecolors="k", linewidths=0.4, zorder=3,
                alpha=0.85,
            )

    ax.set_xlim(x_left, x_right)
    ax.set_ylim(y_bottom, y_top)
    ax.set_xlabel("Energy (pJ)", fontsize=FONT_SIZES["axis_label"])
    ax.set_ylabel("Latency (cycles)", fontsize=FONT_SIZES["axis_label"])
    ax.ticklabel_format(style="sci", axis="both", scilimits=(0, 0))
    # ax.set_title(f"Pareto Frontier Comparison\n{args.model}", fontsize=FONT_SIZES["title"])
    ax.tick_params(axis="both", labelsize=FONT_SIZES["tick_label"])
    ax.grid(True, alpha=0.3)
    ax.legend(loc="best", fontsize=FONT_SIZES["legend"])
    ax.xaxis.get_offset_text().set_fontsize(28)
    ax.yaxis.get_offset_text().set_fontsize(28)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Plot saved: {out_path}")


if __name__ == "__main__":
    main()
