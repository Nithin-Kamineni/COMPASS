"""Mappings the C5 Ramulator check simulates, with their analytical cost (session C5, task C5-5).

A point = (method, model, layer, substrate, capacity): the mapping that method uses for that layer in
the pilot comparison, its spec, whether its weights are written before the layer (D27 baselines;
PIM-DL in hybrid mode), and its analytical energy / latency with the current cost model.

* ours: the allocator's choice of results_rev1/p3b_ga1024/B_<model>.json (weights resident, passes).
  Archives re-evaluated by fit_report.load_archives (same numbers as the fit report).
* GAMMA, ARES, MEDEA, Random, Timeloop: results_rev1/published/<method>_s0/<GiB>/ (D27).
* CIMWise: results_rev1/c3/cimwise/s0/<GiB>/ (seed 0).
* PIM-DL: results_rev1/c3/pimdl/, the candidate pimdl.plan picks for the model (static mode keeps
  weights resident like ours; hybrid reloads them).
* OptiPIM: Results_rev1/optipim/bank_<sub>.jsonl, the bank-level mapping converted to our genome. Its
  inter-subarray (LISA) copies have no Ramulator command, so they are left out of BOTH sides here.

Baselines' analytical cost = published.published_cost (cost model + weight load, D27).
"""
from __future__ import annotations

import json
import os
import sys
from dataclasses import replace
from typing import Dict, List

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)

import fit_report as fr  # noqa: E402
import layer_baselines as lb  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm import cost_model as cm  # noqa: E402
from Genetic_Algorithm.baselines import pimdl, published  # noqa: E402
from Genetic_Algorithm.baselines import search_common as sc  # noqa: E402
from Genetic_Algorithm.ga_optimizer import evaluate_full, load_problem_mlir  # noqa: E402

PUBLISHED = ("gamma", "ares", "medea", "random_search", "timeloop_mapper")
OURS_ARCH = "results_rev1/archives_p3b_ga1024"
LABEL = {"ours": "Ours", "gamma": "GAMMA", "ares": "ARES", "medea": "MEDEA", "random_search": "Random",
         "timeloop_mapper": "Timeloop", "optipim": "OptiPIM", "cimwise": "CIMWise", "pimdl": "PIM-DL"}


def _rel(p):
    return os.path.relpath(p, ROOT)


def analytical(spec, genome, weight_load: bool) -> Dict:
    ev = evaluate_full(spec, genome)
    b, c = ev.breakdown, ev.counts
    t_load = published.load_time(c, spec.hw) if weight_load else 0.0
    e_load = b.e_filt_once if weight_load else 0.0
    return dict(feasible=bool(ev.feasible), energy=b.total - b.e_intra + e_load, latency=b.latency + t_load,
                e_in=b.e_in, e_out=b.e_out, e_mul=b.e_mul, e_red=b.e_red, e_load=e_load,
                e_intra_excluded=b.e_intra, t_io=b.t_io, t_compute=b.t_compute, t_copy=b.t_copy, t_load=t_load,
                n_pe=c.n_pe, col_pe=c.col_pe, in_col=c.in_col, fil_col=c.fil_col, out_col=c.out_col,
                n_mult=c.n_mult, n_red=c.n_red, passes=c.passes,
                total_no_intra=b.total - b.e_intra + e_load)


class Points:
    """Lazy loader of every method's mapping for (model, substrate, capacity)."""

    def __init__(self, exp=None):
        self.exp = exp or cfg.load_experiment()
        # the C5 block is read directly: config.load_experiment keeps only the GA/allocator knobs,
        # whose values are fingerprinted elsewhere and must not change with the Ramulator settings
        self.rcfg = json.load(open(cfg.EXPERIMENT))["ramulator"]
        self._ours_arc = None
        self._plans = {}

    def ours_arc(self):
        if self._ours_arc is None:
            self._ours_arc = fr.load_archives(os.path.join(ROOT, OURS_ARCH), self.exp)
        return self._ours_arc

    def model_points(self, model: str, sub: str, gib: int, methods) -> List[Dict]:
        files = fr.model_layers(model)
        specs0 = [fr.layer_spec(f, sub, self.exp) for f in files]   # passes per experiment.json
        keys = [fr.shape_key(load_problem_mlir(f)) for f in files]
        hw = cfg.hw_for_capacity(specs0[0].hw, gib)
        out = []
        for m in methods:
            for li, (f, s0, k) in enumerate(zip(files, specs0, keys)):
                r = self.point(m, model, li, f, s0, k, sub, gib, hw)
                if r:
                    out.append(r)
        return out

    def _plan(self, kind, model, sub, gib):
        key = (kind, model, sub, gib)
        if key not in self._plans:
            if kind == "ours":
                B = {x["substrate"]: x for x in json.load(open(os.path.join(ROOT, "results_rev1", "p3b_ga1024",
                                                                          f"B_{model}.json")))}
                self._plans[key] = B[sub]["plans"][str(gib)]["ours"]
            else:  # pimdl
                files = fr.model_layers(model)
                keys = [fr.shape_key(load_problem_mlir(f)) for f in files]
                hw = cfg.hw_for_capacity(fr.layer_spec(files[0], sub, self.exp).hw, gib)
                pds = [json.load(open(lb.out_path("pimdl", sub, k))) for k in keys]
                cand = [[dict(pe=c["capacity_pes"], energy=c["energy_pj"], latency=c["latency_ns"],
                              e_filt_once=c["breakdown"]["e_filt_once"], host_bits=c["host_bits"],
                              array_bits=c["array_bits"], label=c["label"]) for c in d["candidates"]] for d in pds]
                plan = pimdl.plan(cand, hw)
                self._plans[key] = dict(plan=plan, pds=pds)
        return self._plans[key]

    def point(self, m, model, li, f, spec0, key, sub, gib, hw):
        base = dict(method=m, label=LABEL[m], model=model, layer_index=li, layer=_rel(f), key=key,
                    substrate=sub, gib=gib, kernel=spec0.kernel, depthwise=spec0.depthwise,
                    problem=list(spec0.problem))
        if m == "ours":
            plan = self._plan("ours", model, sub, gib)
            pt = self.ours_arc()[(key, sub)][plan["choice"][li]]
            spec = replace(spec0, hw=hw)
            g, wl = list(pt.genome), False
        else:
            spec = published.published_spec(spec0, hw)
            wl = True
            if m in PUBLISHED:
                fn = os.path.join(ROOT, "results_rev1", "published", f"{m}_s0", f"{gib:g}GiB", sc.archive_name(key, sub))
                if not os.path.exists(fn):
                    return None
                g = json.load(open(fn))["genome"]
            elif m == "cimwise":
                fn = lb.out_path("cimwise", sub, key, 0, gib)
                if not os.path.exists(fn):
                    return None
                r = json.load(open(fn))
                if r.get("status", "ok") != "ok":
                    return None
                g = r["genome"]
            elif m == "pimdl":
                P = self._plan("pimdl", model, sub, gib)
                if "choice" not in P["plan"]:          # static did not fit and no hybrid plan exists
                    return None
                lab = P["plan"]["choice"][li]
                g = next(c["genome"] for c in P["pds"][li]["candidates"] if c["label"] == lab)
                wl = P["plan"]["mode"] != "static"
            elif m == "optipim":
                rows = self._optipim(sub)
                r = rows.get((model, os.path.basename(f)))
                if not r or r.get("status") != "ok":
                    return None
                g = r["genome"]
            else:
                raise ValueError(m)
        a = analytical(spec, g, wl)
        if not a["feasible"]:
            return None
        return dict(base, genome=[int(x) for x in g], passes_spec=bool(spec.passes), weight_load=wl,
                    analytical=a)

    def _optipim(self, sub):
        key = ("optipim", sub)
        if key not in self._plans:
            fn = os.path.join(ROOT, "Results_rev1", "optipim", f"bank_{sub}.jsonl")
            self._plans[key] = {(r["model"], r["layer"]): r for r in map(json.loads, open(fn))}
        return self._plans[key]

    def spec_for(self, pt):
        s0 = fr.layer_spec(os.path.join(ROOT, pt["layer"]), pt["substrate"], self.exp)
        hw = cfg.hw_for_capacity(s0.hw, pt["gib"])
        return replace(s0, hw=hw) if pt["method"] == "ours" else published.published_spec(s0, hw)
