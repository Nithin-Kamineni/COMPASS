"""Session C3 report: CIMWise, PIM-DL (PACT'21) and TriCIM against ours, as published (D27), with
gate D26. (HEUR's gap layers are in tools/compare_baselines.py's HEUR rows.)

From GA-Mapping/ (needs scikit-learn for TriCIM's BO: ``ml python/3.10``):
    python3 tools/c3_report.py            # -> results_rev1/c3/gap_c3.md, gap_c3.json

Per layer (the 11 non-BERT pilot layers, search quality): baseline / ours, energy = the method's
mapping energy per inference (CIMWise: its best mapping, per seed; PIM-DL: its least-energy candidate)
vs the least energy in our archive; latency = that mapping's latency vs the allocator's choice for
the layer alone on the 8 GiB chip (as in pilot gap.md). Both without weight loads.
Per model (every non-BERT model, seed 0), as published:
  * CIMWise: own mapping per layer, its weights loaded before every layer, every inference
    (``compare_baselines.layer_cost``); sum over layers.
  * PIM-DL: its DP over its candidates (``pimdl.plan``): static (resident) or hybrid groups.
  * TriCIM: its own per-layer mapping (CiMLoop template of its code, ``tricim_alloc.TemplateCost``) + its
    allocator (``tricim_alloc.plan``; Bayesian-optimization seed 0, seeds 1, 2 as a spread). Check row "TriCIM (our mappings)":
    the same allocator on the T = 1 forms of our archive mappings (``t1_points``).
  * Ours: ``results_rev1/p3b_ga1024/B_<model>.json`` (the default fit report).
"""
from __future__ import annotations

import json
import os
import statistics as st
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))

import compare_baselines as cb  # noqa: E402
import fit_report as fr  # noqa: E402
import layer_baselines as lb  # noqa: E402
import pilot_baselines as pb  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm.baselines import pimdl, tricim_alloc  # noqa: E402
from Genetic_Algorithm import allocator as al  # noqa: E402
from Genetic_Algorithm.ga_optimizer import archive_add, evaluate_full, load_problem_mlir  # noqa: E402

OUT = lb.OUT
# what each method optimizes (ours: energy per layer, allocator D21), shown in every table row
OBJECTIVE = {"CIMWise": "energy (+ weight load)", "PIM-DL": "energy (+ load when grouped)", "TriCIM": "energy",
             "TriCIM (our mappings)": "energy"}
METHODS = ("CIMWise", "PIM-DL", "TriCIM", "TriCIM (our mappings)")


def tricim_costs(path, sub, exp):
    """TriCIM's own per-layer mapping (CiMLoop template) on the 8 GiB chip's hardware values; the
    allocator applies the capacity. The template needs L3 (temporal output loops)."""
    from Genetic_Algorithm.ga_optimizer import with_passes
    return tricim_alloc.TemplateCost(with_passes(fr.layer_spec(path, sub, dict(exp, passes=False)), True))
log = fr.log


def _sub(s):
    return "MAGIC" if s == "magic" else "SIM-DRAM"


def macs_of(spec):
    m = 1
    for b in spec.problem:
        m *= b
    return float(m)


def t1_points(ours_arc, key, path, sub, exp):
    """TriCIM's per-layer choices: every mapping of our archive in its T = 1 form (L3 folded back
    into L2: same layout, all passes' PEs at once), evaluated and kept non-dominated. Filtering
    the archive for T = 1 alone would lose T = 1 forms whose pass variants dominated them."""
    spec = fr.layer_spec(path, sub, exp)
    arc = {}
    for p in ours_arc[(key, sub)]:
        g = list(p.genome)
        for d in range(len(spec.problem)):
            t = spec.triple_choices[d][g[d]]
            if len(t) == 4 and t[3] > 1:
                g[d] = spec.triple_index[d][(t[0] * t[3], t[1], t[2], 1)]
        ev = evaluate_full(spec, g)
        if ev.feasible:
            archive_add(arc, tuple(g), ev)
    return [q for q in al.points_from_archive(arc) if q.passes == 1]


def load(fn):
    return json.load(open(fn)) if os.path.exists(fn) else None


def main():
    model_names = sys.argv[1].split(",") if len(sys.argv) > 1 else lb.MODELS
    exp = cfg.load_experiment()
    caps = exp["capacity_GiB"]
    log("loading our archives")
    ours_arc = fr.load_archives(lb.OURS, exp)
    pilot = [(fr.shape_key(load_problem_mlir(p)), p) for p in pb.pilot_paths()
             if os.path.relpath(p, os.path.join(ROOT, "nn_models")).split(os.sep)[0] not in lb.EXCLUDE]
    hw8 = {s: fr.layer_spec(pilot[0][1], s, exp).hw for s in fr.SUBSTRATES}
    rows, beats, models = [], [], []
    t1 = {}

    # ---- per layer (pilot)
    for k, p in pilot:
        for s in fr.SUBSTRATES:
            po = ours_arc[(k, s)]
            eo, lo = min(q.energy for q in po), pb._single(po, hw8[s], exp)
            cw = [load(lb.out_path("cimwise", s, k, seed, caps[0])) for seed in lb.SEEDS]
            cw = [r for r in cw if r and r.get("status") == "ok"]
            pd = load(lb.out_path("pimdl", s, k))
            for meth, recs in (("CIMWise", cw), ("PIM-DL", [min(pd["candidates"], key=lambda c: (c["energy_pj"], c["latency_ns"]))] if pd and pd["candidates"] else [])):
                er = [r["energy_pj"] / eo for r in recs]
                lr = [r["latency_ns"] / lo for r in recs]
                rows.append(dict(method=meth, layer=os.path.basename(p), substrate=s, energy=er, latency=lr,
                                 evals=[r.get("evals") for r in recs], seeds=[r.get("seed", 0) for r in recs]))
                for r, e, l in zip(recs, er, lr):
                    for kind, ratio in (("layer energy", e), ("layer latency", l)):
                        if ratio < 1 - 1e-9:
                            beats.append(dict(method=meth, case=os.path.basename(p), substrate=s,
                                              seed=r.get("seed", 0), energy_ratio=e, latency_ratio=l, kind=kind))

    # ---- per model
    for m in model_names:
        files = fr.model_layers(m)
        specs = [load_problem_mlir(f) for f in files]
        keys = [fr.shape_key(sp) for sp in specs]
        for s in fr.SUBSTRATES:
            ours = {x["substrate"]: x for x in json.load(open(os.path.join(ROOT, cb.OURS.format(m=m))))}[s]
            hw0 = fr.layer_spec(files[0], s, exp).hw
            for g in caps:
                hw = cfg.hw_for_capacity(hw0, g)
                po = (ours["plans"].get(str(g)) or {}).get("ours")
                row = dict(model=m, substrate=s, gib=g, ours=po and dict(energy=po["energy"], latency=po["latency"]))
                # CIMWise
                recs = [load(lb.out_path("cimwise", s, k, 0, g)) for k in keys]
                if any(r and r.get("status") != "ok" for r in recs):
                    row["CIMWise"] = dict(error="a layer has no feasible mapping")
                elif all(recs):
                    cs = [cb.layer_cost(dict(r, model=m, layer=os.path.basename(f)), s, g) for r, f in zip(recs, files)]
                    row["CIMWise"] = (dict(energy=sum(c[0] for c in cs), latency=sum(c[1] for c in cs))
                                      if all(cs) else dict(error="a layer does not fit"))
                # PIM-DL
                pds = [load(lb.out_path("pimdl", s, k)) for k in keys]
                if all(pds):
                    cand = [[dict(pe=c["capacity_pes"], energy=c["energy_pj"], latency=c["latency_ns"],
                                  e_filt_once=c["breakdown"]["e_filt_once"], host_bits=c["host_bits"],
                                  array_bits=c["array_bits"], label=c["label"]) for c in d["candidates"]] for d in pds]
                    row["PIM-DL"] = pimdl.plan(cand, hw)
                # TriCIM
                log(f"TriCIM {m} {s} {g:g} GiB")
                if (m, s) not in t1:
                    t1[(m, s)] = [t1_points(ours_arc, k, f, s, exp) for k, f in zip(keys, files)]
                row["TriCIM (our mappings)"] = tricim_alloc.plan(t1[(m, s)], [macs_of(sp) for sp in specs], hw)
                if (m, s, "tpl") not in t1:
                    t1[(m, s, "tpl")] = [tricim_costs(f, s, exp) for f in files]
                for seed in lb.TRICIM_SEEDS:      # seeds of its Bayesian optimization
                    r = tricim_alloc.plan(t1[(m, s, "tpl")], [macs_of(sp) for sp in specs], hw, seed=seed)
                    row["TriCIM" if seed == 0 else f"TriCIM s{seed}"] = r
                models.append(row)
                for meth in METHODS:
                    b = row.get(meth)
                    if po and b and "energy" in b:
                        for kind, ratio in (("energy", b["energy"] / po["energy"]), ("latency", b["latency"] / po["latency"])):
                            if ratio < 1 - 1e-9:
                                beats.append(dict(method=meth, case=f"MODEL {m} {g:g} GiB", substrate=s, seed=0,
                                                  energy_ratio=b["energy"] / po["energy"],
                                                  latency_ratio=b["latency"] / po["latency"], kind=f"model {kind}"))
    write(exp, rows, models, beats)


def write(exp, rows, models, beats):
    caps = exp["capacity_GiB"]
    L = ["# Session C3 baselines vs ours (P6c, gate D26)\n",
         f"Git `{cfg.git_hash()[:10]}`, dram.json sha256 `{cfg._sha(cfg.ARCH)[:12]}`. Ratio = baseline / ours "
         "(> 1: ours better). Baselines as published (D27): no passes, no allocator of ours. BERT left out for now. "
         "Ours optimizes energy (allocator: least latency within 0.1% of the least energy, D21).\n",
         "## Per layer (pilot): search quality, energy per inference and that mapping's latency\n",
         "CIMWise: 5 seeds at the equal budget (D22), median / worst / best; it minimizes energy + the layer's weight load (it reloads every layer), the table shows energy per inference without the load for both. PIM-DL: deterministic (its "
         "least-energy candidate layout). Latency of ours = the allocator's choice for the layer alone (8 GiB).\n",
         "| Method | Objective | Layer | Substrate | Seeds | Energy median | Energy worst | Energy best | Latency median | Latency worst | Latency best |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        e, l = r["energy"], r["latency"]
        if not e:
            L.append(f"| {r['method']} | {OBJECTIVE[r['method']]} | {r['layer']} | {_sub(r['substrate'])} | 0 | - | - | - | - | - | - |")
            continue
        L.append(f"| {r['method']} | {OBJECTIVE[r['method']]} | {r['layer']} | {_sub(r['substrate'])} | {len(e)} | {st.median(e):.3f} | {max(e):.3f} | "
                 f"{min(e):.3f} | {st.median(l):.3f} | {max(l):.3f} | {min(l):.3f} |")
    L.append("\n## Per model, as published\n")
    L.append("CIMWise: own mapping per layer, weights loaded before every layer, every inference. PIM-DL: its DP "
             "(static = resident; hybrid = groups reloaded every inference). TriCIM: its own per-layer mapping (CiMLoop "
             "template: weights mapped once, duplicated over Q, P, N with spare tiles, output positions over time; "
             "BO seed 0, the energy cell shows the range over seeds 0-2) + its allocator "
             "(model-stationary = resident; layer-stationary = groups with overlapped reload, Eq. 8). TriCIM (our "
             "mappings): the same allocator on our GA's mappings with passes removed (check row). "
             "Ours: whole model resident, passes, allocator (`p3b_ga1024`).\n")
    for meth in METHODS:
        L.append(f"\n### {meth}\n")
        L.append("| Model | Substrate | Objective | " + " | ".join(f"{g:g} GiB: energy | {g:g} GiB: latency | {g:g} GiB: mode" for g in caps) + " |")
        L.append("|---|---|---|" + "---|---|---|" * len(caps))
        for m in dict.fromkeys(x["model"] for x in models):
            for s in fr.SUBSTRATES:
                cells = []
                for g in caps:
                    row = next((x for x in models if x["model"] == m and x["substrate"] == s and x["gib"] == g), None)
                    b, o = (row or {}).get(meth), (row or {}).get("ours")
                    if not b:
                        cells += ["missing", "-", "-"]
                    elif "energy" not in b:
                        cells += [b.get("error", "-"), "-", "-"]
                    elif not o:
                        cells += ["ours n/a", "-", "-"]
                    else:
                        e_cell = f"{b['energy'] / o['energy']:.2f}"
                        if meth == "TriCIM":
                            sp = [row[k]["energy"] / o["energy"] for k in ("TriCIM", "TriCIM s1", "TriCIM s2")
                                  if "energy" in (row.get(k) or {})]
                            if len(sp) > 1:
                                e_cell += f" ({min(sp):.2f}-{max(sp):.2f})"
                        cells += [e_cell, f"{b['latency'] / o['latency']:.2f}",
                                  b.get("mode", "per layer, reload")]
                L.append(f"| {m} | {_sub(s)} | {OBJECTIVE[meth]} | " + " | ".join(cells) + " |")
    L.append("\n## Gate D26: cases where a baseline beats ours\n")
    if not beats:
        L.append("None: every ratio is >= 1.")
    else:
        L.append("| Method | Case | Substrate | Seed | Kind | Energy ratio | Latency ratio |")
        L.append("|---|---|---|---|---|---|---|")
        for b in beats:
            L.append(f"| {b['method']} | {b['case']} | {_sub(b['substrate'])} | {b['seed']} | {b['kind']} | "
                     f"{b['energy_ratio']:.4f} | {b['latency_ratio']:.4f} |")
    md = "\n".join(L) + "\n"
    os.makedirs(OUT, exist_ok=True)
    for name, text in (("gap_c3.md", md), ("gap_c3.json", json.dumps(
            {"git": cfg.git_hash(), "provenance": cfg.provenance(exp), "layers": rows, "models": models,
             "beats": beats}, indent=1, default=str))):
        fn = os.path.join(OUT, name)
        with open(fn + ".tmp", "w") as f:
            f.write(text)
        os.replace(fn + ".tmp", fn)
    print(md)


if __name__ == "__main__":
    main()
