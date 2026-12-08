"""P8 ReRAM endurance (session C4, report only, D10): writes per cell per inference and lifetime,
with and without rotating the intermediate rows over the freed rows. MAGIC only (DRAM cells
have no write-endurance limit).

Writes counted per crossbar (PE) of each layer, for our default plan (fit report: allocator D21,
default hardware, every capacity), per inference:
  * compute: every MAGIC gate writes its output cell. A 16-bit add = 162 gates (118 NOR + 44 NOT,
    dram.json ``magic._E_add``), a multiply = 16 adds = 2592 gates; per column
    (n_mult * 2592 + n_red * 162) * T writes (T = weight-stationary passes, each pass repeats the
    column's work);
  * operands: each input cell is written once per pass (T), each weight cell once per inference
    only when the plan reloads weights (layer groups), else never.
Gate outputs land in the scheduler's reserved rows (16, ESO). **Without rotation** they stay in
those rows: writes per cell = compute writes / 16 (spread evenly over them, a lower bound for the
hottest row). **With rotation** the intermediate rows move over every row the layer does not
hold data in (numRowPhysical - rows needed; the 16 reserved rows are among them), the freed rows:
compute writes / that count. One switching write per gate: MAGIC initialises the output cell
(SET, needed only when it holds 0) and the gate switches it (RESET, only when the result is 0),
on average one write per gate for random data (the energy rule of dram.json ``magic._E_add``).
The hottest cell of the model = max over layers when the model is resident (one crossbar per
layer, D3); with layer groups the groups reuse the same crossbars in one inference, so the
hottest cell = sum over groups of the group's hottest layer (upper bound). Lifetime = endurance / (hottest writes per
inference x inferences per second), inferences back to back at the model's latency. Endurance:
10^9 and 10^15 writes per cell, FloatPIM's sensitivity values (dram.sources.md M5).

From GA-Mapping/ (compute node: loads every archive):  python3 tools/endurance.py
-> results_rev1/endurance.md (+ .json)
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))

import fit_report as fr  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm.ga_optimizer import evaluate_full, load_problem_mlir  # noqa: E402

GATES_ADD = 162          # dram.json magic._E_add: 118 NOR + 44 NOT
MUL_AS_ADDS = 16         # dram.json mulAsAdds
ENDURANCE = (1e9, 1e15)  # dram.sources.md M5 (FloatPIM Sec. 7.8)
ARCHIVES = os.path.join(ROOT, "results_rev1", "archives_p3b_ga1024")
OUT = os.path.join(ROOT, "results_rev1", "endurance")
YEAR_S = 365.25 * 24 * 3600


def main():  # noqa: C901
    exp = cfg.load_experiment()
    if os.path.abspath(cfg.ARCH) != os.path.abspath(os.path.join(ROOT, "data_config", "dram.json")):
        raise SystemExit("this check reads default-hardware results: unset ESO_ARCH")
    sub = "magic"
    reserved = int(exp["reserved_rows"][sub][exp["scheduler"]])
    phys = int(cfg.dram()["numRowPhysical"])
    fr.log("loading archives")
    arc = fr.load_archives(ARCHIVES, exp)
    rows = []
    for model in fr.MODELS:
        files = fr.model_layers(model)
        specs = [fr.layer_spec(f, sub, exp) for f in files]
        layers = [arc[(fr.shape_key(load_problem_mlir(f)), sub)] for f in files]
        hw0 = specs[0].hw
        for g in exp["capacity_GiB"]:
            hw = cfg.hw_for_capacity(hw0, g)
            fr.log(f"{model} {g:g} GiB")
            pl = fr.plan_row(layers, hw, exp["reload_mode"] == "pipelined", exp)
            hot_fixed = hot_rot = hot_in = 0.0
            hot_layer = None
            per_layer = []
            for f, sp, pts, ci in zip(files, specs, layers, pl.choice):
                p = pts[ci]
                c = evaluate_full(sp, p.genome).counts
                T = c.passes
                w_col = (c.n_mult * MUL_AS_ADDS + c.n_red) * GATES_ADD * T
                fixed = w_col / reserved
                rot = w_col / max(reserved, phys - c.rows_needed)
                w_in = float(T)
                if fixed > hot_fixed:
                    hot_fixed, hot_layer = fixed, os.path.basename(f)
                hot_rot = max(hot_rot, rot)
                hot_in = max(hot_in, w_in)
                per_layer.append((fixed, rot))
            if not pl.fits:
                # groups share the crossbars within one inference: writes add up over groups
                hot_fixed = sum(max(x[0] for x in per_layer[a:b]) for a, b in pl.groups)
                hot_rot = sum(max(x[1] for x in per_layer[a:b]) for a, b in pl.groups)
            reload_w = 1.0 if not pl.fits else 0.0
            inf_s = 1e9 / pl.latency
            r = dict(model=model, gib=g, resident=pl.fits, latency_ns=pl.latency, inferences_per_s=inf_s,
                     hot_layer=hot_layer, writes_fixed=hot_fixed, writes_rotated=hot_rot,
                     input_writes=hot_in, weight_writes=reload_w,
                     lifetime_years={f"{e:.0e}": dict(fixed=e / (hot_fixed * inf_s) / YEAR_S,
                                                       rotated=e / (hot_rot * inf_s) / YEAR_S)
                                     for e in ENDURANCE})
            rows.append(r)
    L = ["# ReRAM endurance (P8, MAGIC, report only)\n",
         f"Git `{cfg.git_hash()[:10]}`. Tool `tools/endurance.py` (rules in its docstring). Our default plan; "
         f"reserved rows {reserved} of {phys}; hottest cell over the model's layers; inferences back to back. "
         "Endurance 10^9 / 10^15 writes per cell (FloatPIM's sensitivity values, dram.sources.md M5).\n",
         "| Model | GiB | Plan | Inferences/s | Hottest layer | Writes/cell/inference, fixed rows | rotated | "
         "Lifetime at 1e9: fixed | rotated | Lifetime at 1e15: fixed | rotated |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lt = r["lifetime_years"]

        def fmt(y):
            return f"{y * 365.25 * 24:.2f} h" if y < 1 / 365.25 else (f"{y * 365.25:.1f} d" if y < 1 else f"{y:.3g} y")
        L.append(f"| {r['model']} | {r['gib']:g} | {'resident' if r['resident'] else 'groups (weights rewritten)'} | "
                 f"{r['inferences_per_s']:.0f} | {r['hot_layer']} | {r['writes_fixed']:.3g} | {r['writes_rotated']:.3g} | "
                 f"{fmt(lt['1e+09']['fixed'])} | {fmt(lt['1e+09']['rotated'])} | {fmt(lt['1e+15']['fixed'])} | "
                 f"{fmt(lt['1e+15']['rotated'])} |")
    md = "\n".join(L) + "\n"
    for fn, text in ((OUT + ".md", md), (OUT + ".json", json.dumps({"git": cfg.git_hash(), "rows": rows}, indent=1))):
        with open(fn + ".tmp", "w") as f:
            f.write(text)
        os.replace(fn + ".tmp", fn)
    print(md)


if __name__ == "__main__":
    main()
