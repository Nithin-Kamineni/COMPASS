"""Fig. 12 replacement: analytical vs simulated energy per mapping (session C5).

Reads results_rev1/ramulator/check.json (tools/ramulator_report.py) and writes
results_rev1/ramulator/fig_energy_correlation.{pdf,png}: log-log scatter, one point per simulated
(method, layer shape, capacity, mapping), the 1:1 line, colour + marker = method, and the squared
Pearson correlation of log10 values (the old Fig. 12 reported R^2 = 0.993) with the median and p95
relative error. --metric latency|EDP draws the same panel for those (C5-7 three-panel data).

  python3 tools/ramulator_figure.py [--metric energy]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results_rev1", "ramulator")
# Ours in the text ink; the eight baselines take the categorical slots in fixed order
STYLE = {"Ours": ("#1f1f1f", "*"), "GAMMA": ("#257de0", "o"), "ARES": ("#f47230", "s"),
         "MEDEA": ("#00b894", "^"), "Random": ("#f2a600", "v"), "Timeloop": ("#ee7fac", "D"),
         "OptiPIM": ("#008a17", "P"), "CIMWise": ("#6a4ce2", "X"), "PIM-DL": ("#ec4647", "h")}
KEYS = {"energy": ("en_a", "en_s", "energy (pJ)"),
        "latency": ("lat_a", "lat_s", "latency (ns)"),
        "EDP": ("edp_a", "edp_s", "EDP (pJ·ns)")}


def pearson_r2(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy * sxy / (sxx * syy) if sxx and syy else float("nan")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--metric", default="energy", choices=list(KEYS))
    ap.add_argument("--check", default=os.path.join(OUT, "check.json"))
    a = ap.parse_args(argv)
    rows = json.load(open(a.check))["rows"]
    ka, ks, label = KEYS[a.metric]
    xa = [math.log10(r[ka]) for r in rows]
    xs = [math.log10(r[ks]) for r in rows]
    r2 = pearson_r2(xa, xs)
    err = sorted(abs(r[ks] - r[ka]) / r[ka] for r in rows)
    med = statistics.median(err)
    p95 = err[min(len(err) - 1, math.ceil(0.95 * len(err)) - 1)]

    plt.rcParams.update({"font.size": 8, "axes.linewidth": 0.6, "font.family": "serif"})
    fig, ax = plt.subplots(figsize=(3.4, 3.0))
    lo = min(min(r[ka] for r in rows), min(r[ks] for r in rows)) / 1.6
    hi = max(max(r[ka] for r in rows), max(r[ks] for r in rows)) * 1.6
    ax.plot([lo, hi], [lo, hi], color="#9c9c9c", lw=0.8, ls="--", zorder=1, label="_1:1")
    # least-squares fit in log space: log10(sim) = slope * log10(ana) + icpt (R^2 measures how well the
    # points follow THIS line; the dashed 1:1 line shows the systematic offset)
    mx, my = sum(xa) / len(xa), sum(xs) / len(xs)
    slope = sum((x - mx) * (y - my) for x, y in zip(xa, xs)) / sum((x - mx) ** 2 for x in xa)
    icpt = my - slope * mx
    gm = 10 ** (sum(y - x for x, y in zip(xa, xs)) / len(xa))      # geometric-mean sim / analytical
    ax.plot([lo, hi], [10 ** (icpt + slope * math.log10(lo)), 10 ** (icpt + slope * math.log10(hi))],
            color="#1f1f1f", lw=0.8, zorder=1, label="_fit")
    for m, (c, mk) in STYLE.items():
        pts = [r for r in rows if r["method"] == m]
        if not pts:
            continue
        ax.scatter([r[ka] for r in pts], [r[ks] for r in pts], s=26 if mk == "*" else 14, marker=mk,
                   facecolor=c, edgecolor="white", linewidth=0.4, alpha=0.9, zorder=3 if m == "Ours" else 2,
                   label=f"{m} ({len(pts)})")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_xlabel(f"Analytical {label} per layer")
    ax.set_ylabel(f"Ramulator 2 {label} per layer")
    ax.grid(True, which="major", color="#e6e6e6", lw=0.4)
    ax.set_axisbelow(True)
    ax.text(0.04, 0.96, f"$R^2$ = {r2:.4f} (solid: fit, slope {slope:.3f})\nsim / analytical = {gm:.3f} (geo. mean)\n"
            f"median |err| = {med * 100:.1f}%, p95 = {p95 * 100:.1f}%\nn = {len(rows)} mappings; dashed: 1:1",
            transform=ax.transAxes, va="top", ha="left", fontsize=6.5)
    ax.legend(loc="lower right", fontsize=5.6, frameon=False, handletextpad=0.2, borderaxespad=0.2,
              labelspacing=0.25, ncol=1)
    fig.tight_layout()
    base = os.path.join(OUT, f"fig_{a.metric.lower()}_correlation")
    fig.savefig(base + ".pdf")
    fig.savefig(base + ".png", dpi=300)
    print(base + ".pdf", f"R2={r2:.4f} slope={slope:.4f} geo_ratio={gm:.4f} median={med:.4f} p95={p95:.4f} n={len(rows)}")


if __name__ == "__main__":
    main()
