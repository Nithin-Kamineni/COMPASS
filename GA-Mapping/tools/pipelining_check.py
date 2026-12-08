"""P7 pipelining check (D14, session C4): the baselines with and without pipelined weight reload.

As published (D27) a baseline loads each layer's weights before the layer runs, every inference:
model latency = sum over layers of (t_load + t_run). The check gives every per-layer baseline the
reload overlap our method has (D4b): layer i+1's weights are written while layer i computes,
**only into banks layer i does not use** (D19: no writes into a computing bank). So the overlap
is allowed when the two layers' banks fit on the chip together,
ceil(PE_i / PEs per bank) + ceil(PE_{i+1} / PEs per bank) <= banks; otherwise the load stays
sequential. Inferences run back to back, so the first layer's load may also overlap the last
layer of the previous inference (as our group plan's cycle does). Pipelined latency per inference
= sum_i t_run_i + sum over the cyclic transitions i -> i+1 (mod L) of
(overlap ? max(0, t_load_{i+1} - t_run_i) : t_load_{i+1}). Energy does not change (the same bits move). Ours: the default fit
report (whole model resident at 8 GiB, so nothing to hide; pipelined groups at 2 GiB) with its
sequential-reload plan as the "without" column.

Inputs (default hardware, scheduler ESO, seed 0): the search baselines as published
(``results_rev1/published/<method>_s0``) and CIMWise (``results_rev1/c3/cimwise/s0``) on the models
whose every layer has a result.

From GA-Mapping/:  python3 tools/pipelining_check.py   # -> results_rev1/pipelining_check.md (+ .json)
"""
from __future__ import annotations

import json
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))

import compare_baselines as cb  # noqa: E402
import fit_report as fr  # noqa: E402
import layer_baselines as lb  # noqa: E402
import published_baselines as pub  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm.ga_optimizer import load_problem_mlir  # noqa: E402

SEARCH = ("gamma", "ares", "medea", "random_search", "timeloop_mapper")
NAMES = {"gamma": "GAMMA", "ares": "ARES", "medea": "MEDEA", "random_search": "Random",
         "timeloop_mapper": "Timeloop", "cimwise": "CIMWise"}
OUT = os.path.join(ROOT, "results_rev1", "pipelining_check")


def pipelined(layers, hw):
    """layers: [(t_run, t_load, pe)] in execution order -> (sequential ns, pipelined ns, overlapped
    transitions, transitions)."""
    banks = hw.num_channels * hw.banks_per_channel
    nb = [max(1, math.ceil(pe / hw.pes_per_bank)) for _, _, pe in layers]
    seq = sum(r + l for r, l, _ in layers)
    pip = sum(r for r, _, _ in layers)
    ov = 0
    L = len(layers)
    for i in range(L):
        j = (i + 1) % L
        r_i, l_next = layers[i][0], layers[j][1]
        if L > 1 and nb[i] + nb[j] <= banks:
            pip += max(0.0, l_next - r_i)
            ov += 1
        else:
            pip += l_next
    return seq, pip, ov, L


def cimwise_layer(r, model, f, sub, g):
    """(t_run, t_load, pe) of a CIMWise layer record (load time as compare_baselines.layer_cost)."""
    e_l = cb.layer_cost(dict(r, model=model, layer=os.path.basename(f)), sub, g)
    if e_l is None:
        return None
    return r["latency_with_intra_ns"], e_l[1] - r["latency_with_intra_ns"], r["capacity_pes"]


def main():  # noqa: C901
    exp = cfg.load_experiment()
    if os.path.abspath(cfg.ARCH) != os.path.abspath(os.path.join(ROOT, "data_config", "dram.json")):
        raise SystemExit("this check reads default-hardware results: unset ESO_ARCH")
    caps = exp["capacity_GiB"]
    rows = []
    for model in fr.MODELS:
        files = fr.model_layers(model)
        keys = [fr.shape_key(load_problem_mlir(f)) for f in files]
        for sub in fr.SUBSTRATES:
            hw0 = fr.layer_spec(files[0], sub, exp).hw
            ours = {x["substrate"]: x for x in json.load(open(os.path.join(ROOT, cb.OURS.format(m=model))))}[sub]
            for g in caps:
                hw = cfg.hw_for_capacity(hw0, g)
                po = ours["plans"].get(str(g))
                if po:
                    rows.append(dict(method="Ours", model=model, substrate=sub, gib=g,
                                     sequential=po["sequential"]["latency"], pipelined=po["ours"]["latency"],
                                     overlapped="resident" if po["ours"]["fits"] else f"{len(po['ours']['groups'])} groups"))
                for m in SEARCH + ("cimwise",):
                    lay = []
                    for k, f in zip(keys, files):
                        if m == "cimwise":
                            fn = lb.out_path("cimwise", sub, k, 0, g)
                            x = json.load(open(fn)) if os.path.exists(fn) else None
                            t = cimwise_layer(x, model, f, sub, g) if x and x.get("status") == "ok" else None
                        else:
                            fn = pub.result_path(m, 0, g, k, sub)
                            x = json.load(open(fn)) if os.path.exists(fn) else None
                            t = (x["t_run"], x["t_load"], x["pe"]) if x and x.get("feasible") else None
                        if t is None:
                            lay = None
                            break
                        lay.append(t)
                    if not lay:
                        continue
                    seq, pip, ov, n = pipelined(lay, hw)
                    rows.append(dict(method=NAMES[m], model=model, substrate=sub, gib=g, sequential=seq,
                                     pipelined=pip, overlapped=f"{ov}/{n}",
                                     ours_latency=po["ours"]["latency"] if po else None))
    L = ["# Pipelining check (D14): baselines with and without pipelined weight reload\n",
         f"Git `{cfg.git_hash()[:10]}`. Tool `tools/pipelining_check.py` (rule in its docstring): layer i+1's "
         "weights load while layer i computes, only into banks layer i does not use (D19). Energy is unchanged. "
         "Default hardware, scheduler ESO, seed 0, models whose every layer has a result. Ratios are against "
         "our latency (default fit report, > 1: ours faster).\n",
         "| Method | Model | Substrate | GiB | Latency without (ms) | Latency with (ms) | Hidden | Overlapped | "
         "Without / ours | With / ours |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        o = r.get("ours_latency")
        L.append(f"| {r['method']} | {r['model']} | {'MAGIC' if r['substrate'] == 'magic' else 'SIM-DRAM'} | "
                 f"{r['gib']:g} | {r['sequential'] / 1e6:.3f} | {r['pipelined'] / 1e6:.3f} | "
                 f"{100 * (1 - r['pipelined'] / r['sequential']):.0f}% | {r['overlapped']} | "
                 + (f"{r['sequential'] / o:.2f} | {r['pipelined'] / o:.2f} |" if o else "- | - |"))
    md = "\n".join(L) + "\n"
    for fn, text in ((OUT + ".md", md), (OUT + ".json", json.dumps({"git": cfg.git_hash(), "rows": rows}, indent=1))):
        with open(fn + ".tmp", "w") as f:
            f.write(text)
        os.replace(fn + ".tmp", fn)
    print(md)


if __name__ == "__main__":
    main()
