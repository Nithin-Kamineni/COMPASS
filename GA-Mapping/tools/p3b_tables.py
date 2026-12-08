"""P3b tables: option A (no passes) vs option B (weight-stationary passes), from fit-report JSONs.

From GA-Mapping/:
    python3 tools/p3b_tables.py --A results_rev1/fit_report_p3b_A.json \
        --B results_rev1/fit_report_p3b_B.json --fixed results_rev1/fit_report_p3b_B_fixed.json \
        [--ablation name=path ...] > results_rev1/p3b_tables.md

Energy and latency are per inference with the plan's own choice (resident or layer groups).
"""
from __future__ import annotations

import argparse
import json


def load(p):
    """One fit-report JSON, or a glob of per-model JSONs (reports sharded with --models)."""
    import glob
    out = {}
    for f in sorted(glob.glob(p)) or [p]:
        out.update({(r["model"], r["substrate"]): r for r in json.load(open(f))})
    return out


def plan(r, gib, which="ours"):
    p = r["plans"].get(str(gib))
    return None if p is None else p[which]


def fmt_fit(p):
    if p is None:
        return "no"
    return "yes" if p["fits"] else f"no ({len(p['groups'])} groups)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--A", required=True)
    ap.add_argument("--B", required=True)
    ap.add_argument("--fixed", required=True)
    ap.add_argument("--ablation", action="append", default=[])
    a = ap.parse_args()
    A, B, F = load(a.A), load(a.B), load(a.fixed)
    caps = [k for k in next(iter(B.values()))["plans"]]
    sub_name = {"majority": "SIM-DRAM", "magic": "MAGIC"}
    for g in caps:
        print(f"\n### {float(g):g} GiB\n")
        print("| Model | Substrate | Fits A | Fits B | Energy B/A | Energy B / per-layer opt | Latency B/A fixed T -> searched T "
              "| EDP B/A fixed -> searched | Layers with T>1 | max T | ReRAM reload writes A -> B (GB/inf) |")
        print("|---|---|---|---|---|---|---|---|---|---|---|")
        for key in B:
            m, sub = key
            pa, pb, pf = plan(A[key], g), plan(B[key], g), plan(F[key], g)
            if pb is None:
                print(f"| {m} | {sub_name[sub]} | {fmt_fit(pa)} | no | | | | | | | |")
                continue
            T = pb["passes"]
            wr = lambda p: "-" if p is None else f"{p['reload_array_bits'] / 8e9:.1f}" if sub == "magic" else "-"
            if pa is None:
                ratio = "A cannot run"
                print(f"| {m} | {sub_name[sub]} | no | {fmt_fit(pb)} | {ratio} | {pb['energy'] / B[key]['best_sum']:.3f} | | | "
                      f"{sum(t > 1 for t in T)}/{len(T)} | {max(T)} | - -> {wr(pb)} |")
                continue
            ea, la = pa["energy"], pa["latency"]
            eb, lb, lf, ef = pb["energy"], pb["latency"], pf["latency"], pf["energy"]
            print(f"| {m} | {sub_name[sub]} | {fmt_fit(pa)} | {fmt_fit(pb)} | {eb / ea:.3f} | {eb / B[key]['best_sum']:.3f} "
                  f"| {lf / la:.2f} (T={pf.get('fixed_T')}) -> {lb / la:.2f} | {ef * lf / (ea * la):.2f} -> {eb * lb / (ea * la):.2f} "
                  f"| {sum(t > 1 for t in T)}/{len(T)} | {max(T)} | {wr(pa)} -> {wr(pb)} |")
    for spec in a.ablation:
        name, path = spec.split("=", 1)
        X = load(path)
        g = caps[0]
        print(f"\n### Ablation `{name}` ({float(g):g} GiB): energy and latency relative to B (default)\n")
        print("| Model | Substrate | Fits | Energy x/B | Latency x/B | max T |")
        print("|---|---|---|---|---|---|")
        for key in B:
            px, pb = plan(X[key], g), plan(B[key], g)
            if px is None or pb is None:
                print(f"| {key[0]} | {sub_name[key[1]]} | {fmt_fit(px)} | | | |")
                continue
            print(f"| {key[0]} | {sub_name[key[1]]} | {fmt_fit(px)} | {px['energy'] / pb['energy']:.3f} "
                  f"| {px['latency'] / pb['latency']:.2f} | {max(px['passes'])} |")


if __name__ == "__main__":
    main()
