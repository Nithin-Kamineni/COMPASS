"""Imported baselines (OptiPIM, ASIC/CoSA, HEUR) vs ours, per model, as the baselines are published.

A baseline has no whole-model allocator and no weight-stationary passes: every layer runs with the
baseline's own mapping, and its weights are loaded into the arrays before the layer runs, every
inference (energy: the weight load ``e_filt_once``; time: host link + writing every copy into the
arrays, as for our layer-group reload). Inter-subarray copies of tall bank-level columns are
counted operation by operation (``import_optipim.operand_copy_schedule``). Model total = sum over
layers. Ours: the default fit report (whole model resident, allocator, D21) from
``results_rev1/p3b_ga1024/B_<model>.json``.

From GA-Mapping/:  python3 tools/compare_baselines.py [--exclude bert] > results_rev1/baselines_vs_ours.md
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))

import fit_report as fr  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm import cost_model as cm  # noqa: E402
from Genetic_Algorithm.ga_optimizer import apply_arch_from_file, load_problem_mlir, spec_counts  # noqa: E402

FILES = {"OptiPIM": "Results_rev1/optipim/bank_{s}.jsonl", "ASIC/CoSA": "Results_rev1/optipim/asic_bank_{s}.jsonl",
         "HEUR-1": "Results_rev1/optipim_heur/heuristic_1_{s}.jsonl",
         "HEUR-2": "Results_rev1/optipim_heur/heuristic_2_{s}.jsonl"}
OURS = "results_rev1/p3b_ga1024/B_{m}.json"
# what each imported baseline optimizes (D23: none of them has an energy mechanism)
OBJECTIVE = {"OptiPIM": "latency (ILP over cycle terms)", "ASIC/CoSA": "utilization + traffic (CoSA)",
             "HEUR-1": "none (fixed rule)", "HEUR-2": "none (fixed rule)"}


def layer_cost(r, sub, gib):
    """(energy pJ, latency ns) of one baseline layer per inference with its weight load, or None
    when the layer does not fit the chip of ``gib`` GiB on its own."""
    path = os.path.join(ROOT, "nn_models", r["model"], "single_layers", "65536banks", r["layer"])
    spec = apply_arch_from_file(load_problem_mlir(path), cfg.ARCH, sub)
    hw = cfg.hw_for_capacity(spec.hw, gib)
    if r["capacity_pes"] > hw.max_pe:
        return None
    c = spec_counts(spec, r["genome"])
    b = r["breakdown"]
    e = r["energy_pj"] + b["e_filt_once"]
    t_load = 0.0
    if not c.operands_are_activations:
        host = cm._host_bits(c.bits_filt, c.unique_filt_bits, hw)
        banks = cm.weight_load_banks(r["capacity_pes"], hw)
        t_load = host / (hw.num_channels * hw.ch_bw) + c.bits_filt / (banks * hw.array_write_bw_per_bank)
    # latency re-scored with the current cost model and knobs (the stored value may predate them),
    # plus the stored inter-subarray copy time, which only the importer computes
    b_now = cm.evaluate(c, hw)
    t_intra = r["latency_with_intra_ns"] - r["breakdown"]["latency"]
    return e, b_now.latency + t_intra + t_load


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exclude", default="")
    a = ap.parse_args()
    skip = set(a.exclude.split(",")) - {""}
    models = [m for m in fr.MODELS if m not in skip]
    exp = cfg.load_experiment()
    caps = exp["capacity_GiB"]
    print("# Imported baselines vs ours, per model (baselines as published)\n")
    print(f"Git `{cfg.git_hash()[:10]}`. Baselines: own mapping per layer, weights loaded before every layer "
          "every inference, no allocator, no passes; inter-subarray copies counted per operation (rows "
          "0-255 = subarray 0). Ours: whole model resident (`results_rev1/p3b_ga1024/B_<model>.json`). "
          "Ratio = baseline / ours (> 1: ours better)."
          + (f" Left out for now: {', '.join(sorted(skip))}." if skip else "") + "\n")
    out = []
    for name, pat in FILES.items():
        print(f"\n## {name}\n")
        print("| Model | Substrate | Objective | Layers | " + " | ".join(f"{g:g} GiB: energy ratio | {g:g} GiB: latency ratio" for g in caps) + " |")
        print("|---|---|---|---|" + "---|---|" * len(caps))
        for sub in fr.SUBSTRATES:
            rows = {}
            for r in map(json.loads, open(os.path.join(ROOT, pat.format(s=sub)))):
                rows.setdefault(r["model"], []).append(r)
            for m in models:
                ours = {x["substrate"]: x for x in json.load(open(os.path.join(ROOT, OURS.format(m=m))))}[sub]
                rs = rows.get(m, [])
                ok = [r for r in rs if r["status"] == "ok"]
                cells = []
                for g in caps:
                    po = ours["plans"].get(str(g))
                    if len(ok) < len(rs):
                        cells += [f"n/a ({len(rs) - len(ok)} layers unmapped)", "-"]
                        continue
                    costs = [layer_cost(r, sub, g) for r in ok]
                    if any(x is None for x in costs) or not po:
                        cells += ["does not fit", "-"]
                        continue
                    e, l = sum(x[0] for x in costs), sum(x[1] for x in costs)
                    eo, lo = po["ours"]["energy"], po["ours"]["latency"]
                    cells += [f"{e / eo:.2f}", f"{l / lo:.2f}"]
                    out.append(dict(baseline=name, model=m, substrate=sub, gib=g, energy=e, latency=l,
                                    ours_energy=eo, ours_latency=lo))
                lab = "MAGIC" if sub == "magic" else "SIM-DRAM"
                print(f"| {m} | {lab} | {OBJECTIVE[name]} | {len(ok)}/{len(rs)} | " + " | ".join(cells) + " |")
    with open(os.path.join(ROOT, "results_rev1", "baselines_vs_ours.json"), "w") as f:
        json.dump({"git": cfg.git_hash(), "rows": out}, f, indent=1)


if __name__ == "__main__":
    main()
