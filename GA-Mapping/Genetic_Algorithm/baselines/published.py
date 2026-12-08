"""Search baselines run as published (D27; session C2, P6b).

D27 (2026-12-08) overrides D20's "every baseline gets the same pass loop and allocator": a
baseline has **no whole-model allocator and no weight-stationary passes**. Each layer runs with
the baseline's own mapping on the whole chip, and its weights are written into the arrays before
the layer runs, every inference. Model total = sum over layers. This is the rule
``tools/compare_baselines.py`` applies to the imported baselines (OptiPIM, ASIC, HEUR); this
module applies it to the search baselines (GAMMA, ARES, MEDEA, and any method with the
``search_common`` interface).

What a search baseline gets here:
* Spec: the layer under our row budget, **passes off** (plain (L2, L1, L0) triples + loop-order
  genes), PE budget = the whole chip of the capacity it is run for (``hw_for_capacity``). It is
  searched separately for each capacity, as a mapper is given the hardware it maps onto.
* Cost of a mapping (``published_cost``): our cost model per inference plus the weight load it
  pays every inference: energy ``total + e_filt_once``; latency ``latency + t_load`` with
  ``t_load`` = weight bits on the host link / channel bandwidth + all weight copies / array-write
  bandwidth of the banks the layer occupies (the formula of ``compare_baselines.layer_cost``).
  The method's objective is this energy (or this latency for ARES, D23): the baselines' own cost
  models count weight traffic, and here the weights move every inference.
* Budget (D22): the distinct evaluations our GA spent on the same (shape, substrate)
  (``search_common.our_evals``), counted by ``PublishedFitness`` exactly as ``Fitness.evals``
  (distinct genomes; a cached genome is free), for each capacity.
* Result: the best mapping by the method's objective among every feasible mapping it evaluated
  (GAMMA and ARES keep their best-so-far), or, for a method that returns a set (``RETURNS_FRONT``:
  MEDEA's final front), the best of that set. Nothing else: no archive, no pass variants.

A method module (``baselines/<name>.py``) exposes ``NAME``, ``OBJECTIVE`` ("energy" |
"latency"), ``SETTINGS`` and ``search(spec, fit, rng) -> list[genome]``; ``fit(g)`` returns the
penalized objective, ``fit.point(g)`` the (energy, latency, PEs) triple (None if infeasible) for
multi-objective methods. Both count against the budget and raise ``search_common.Exhausted``.
"""
from __future__ import annotations

import ast
import hashlib
import importlib
import json
import math
import os
import random
import time
from dataclasses import dataclass, replace
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .. import cost_model as cm
from ..ga_optimizer import PENALTY_FIT, ProblemSpec, evaluate_full, penalized, spec_counts, with_passes
from .search_common import Exhausted, load_method, method_seed


def load_time(c: cm.LayerCounts, hw: cm.Hardware) -> float:
    """ns to bring the layer's weights into the arrays before it runs (0 for attention GEMMs,
    whose second operand is already an activation charged in the layer, D12)."""
    if c.operands_are_activations:
        return 0.0
    host = cm._host_bits(c.bits_filt, c.unique_filt_bits, hw)
    banks = max(1, math.ceil(c.n_pe / hw.pes_per_bank))
    return host / (hw.num_channels * hw.ch_bw) + c.bits_filt / (banks * hw.array_write_bw_per_bank)


@dataclass(frozen=True)
class Cost:
    feasible: bool
    energy: float        # pJ per inference incl. the weight load
    latency: float       # ns per inference incl. the weight load
    pe: int
    e_run: float         # cost-model energy per inference (weights resident)
    e_load: float        # e_filt_once
    t_run: float
    t_load: float
    violation: float


def published_cost(spec: ProblemSpec, genome: Sequence[int]) -> Tuple[Cost, Any]:
    ev = evaluate_full(spec, genome)
    b, c = ev.breakdown, ev.counts
    tl = load_time(c, spec.hw)
    return Cost(feasible=ev.feasible, energy=b.total + b.e_filt_once, latency=b.latency + tl,
                pe=int(c.n_pe), e_run=b.total, e_load=b.e_filt_once, t_run=b.latency, t_load=tl,
                violation=ev.viol.total), ev


class PublishedFitness:
    """Budgeted, memoized fitness on ``published_cost``. ``evals`` = distinct genomes evaluated
    (a cached genome is free, as in ``ga_optimizer.Fitness``); a new genome beyond ``budget``
    raises ``Exhausted``. Infeasible genomes get ``PENALTY_FIT`` (graded by the violation when
    ``graded``). Keeps the best feasible genome by ``objective``."""

    def __init__(self, spec: ProblemSpec, budget: int, objective: str, graded: bool = False):
        if objective not in ("energy", "latency"):
            raise ValueError(objective)
        self.spec, self.budget, self.objective, self.graded = spec, int(budget), objective, graded
        self.cache: Dict[Tuple[int, ...], Tuple[float, Optional[Tuple[float, float, int]]]] = {}
        self.evals = 0
        self.calls = 0
        self.best: Optional[Tuple[int, ...]] = None
        self.best_f = PENALTY_FIT

    @property
    def left(self) -> int:
        return self.budget - self.evals

    def _get(self, g: Sequence[int]):
        self.calls += 1
        k = tuple(int(x) for x in g)
        r = self.cache.get(k)
        if r is None:
            if self.evals >= self.budget:
                raise Exhausted
            c, ev = published_cost(self.spec, k)
            if c.feasible:
                f = c.energy if self.objective == "energy" else c.latency
                r = (f, (c.energy, c.latency, c.pe))
                if f < self.best_f:
                    self.best, self.best_f = k, f
            else:
                r = (penalized(ev, self.graded), None)
            self.cache[k] = r
            self.evals += 1
        return r

    def __call__(self, g: Sequence[int]) -> float:
        return self._get(g)[0]

    def point(self, g: Sequence[int]) -> Optional[Tuple[float, float, int]]:
        """(energy, latency, PEs) with the weight load, or None when infeasible."""
        return self._get(g)[1]



def is_valid(spec: ProblemSpec, g: Sequence[int]) -> bool:
    """Capacity check only (rows, columns, PEs); not an evaluation."""
    return cm.violations(spec_counts(spec, g), spec.hw, spec.pe_budget).feasible


def published_spec(spec: ProblemSpec, hw: cm.Hardware) -> ProblemSpec:
    """The baseline's spec: passes off, the chip ``hw``, whole chip as PE budget."""
    s = with_passes(spec, False) if spec.passes else spec
    return replace(s, hw=hw, pe_budget=None)


def run_published(name: str, spec: ProblemSpec, budget: int, seed: int, log=None) -> Dict[str, Any]:
    """Run method ``name`` on ``spec`` (from ``published_spec``) with ``budget`` distinct
    evaluations. Returns the best mapping by the method's objective and its cost."""
    if spec.passes or spec.pe_budget is not None:
        raise ValueError("run_published needs published_spec(...): passes off, whole chip")
    mod = load_method(name)
    fit = PublishedFitness(spec, budget, mod.OBJECTIVE, graded=getattr(mod, "GRADED", False))
    rng = random.Random(method_seed(seed, 0))
    t0 = time.time()
    try:
        out = list(mod.search(spec, fit, rng))
    except Exhausted:
        out = []
    stopped = "budget" if fit.evals >= fit.budget else "method"
    info: Dict[str, Any] = {"method": name, "objective": mod.OBJECTIVE, "seed": seed,
                            "evals": fit.evals, "budget": int(budget), "stopped_by": stopped,
                            "seconds": time.time() - t0, "returned": len(out)}
    pick = fit.best
    front = [tuple(g) for g in out if fit.point(g) is not None] if getattr(mod, "RETURNS_FRONT", False) else []
    if front:
        # a method that returns a set (MEDEA's final front): its best point by the objective
        k = 0 if mod.OBJECTIVE == "energy" else 1
        pick = min(front, key=lambda g: (fit.point(g)[k], fit.point(g)))
    if pick is None:
        info.update(feasible=False, genome=None)
        return info
    c, ev = published_cost(spec, pick)
    info.update(feasible=True, genome=list(pick), energy=c.energy, latency=c.latency, pe=c.pe,
                e_run=c.e_run, e_load=c.e_load, t_run=c.t_run, t_load=c.t_load,
                breakdown=ev.breakdown.as_dict())
    if front:
        info["front"] = [[list(g), list(fit.point(g))] for g in front]
    if log:
        log(f"{name} s{seed}: {fit.evals}/{budget} evals ({stopped}), best E {c.energy:.4g} pJ "
            f"L {c.latency:.4g} ns")
    return info


# ----------------------------------------------------------------- result cache (one run per shape)

# Code a result depends on besides the method's own module: the harness, the shared operators,
# the cost model and the genome machinery.
FINGERPRINT_MODULES = ("Genetic_Algorithm.baselines.published", "Genetic_Algorithm.baselines.search_common",
                       "Genetic_Algorithm.baselines.gamma", "Genetic_Algorithm.cost_model",
                       "Genetic_Algorithm.ga_optimizer", "Genetic_Algorithm.coefficients",
                       "Genetic_Algorithm.divisors")


def _code_hash(modname: str) -> str:
    """sha256 of a module's syntax tree without docstrings: comments, docstrings and formatting
    do not change it; any change to the code does."""
    mod = importlib.import_module(modname)
    tree = ast.parse(open(mod.__file__, encoding="utf-8").read())
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if (isinstance(body, list) and body and isinstance(body[0], ast.Expr)
                and isinstance(getattr(body[0], "value", None), ast.Constant)
                and isinstance(body[0].value.value, str)):
            node.body = body[1:] or [ast.Pass()]
    return hashlib.sha256(ast.dump(tree).encode()).hexdigest()


def fingerprint(method: str, spec: ProblemSpec, budget: int, seed: int) -> str:
    """Everything a result depends on: the method's code and settings, the shared code, the
    layer shape, the hardware (substrate, capacity, row budget, energies: ``spec.hw``), the
    budget and the seed. A cached result is reused only when this is equal, so two layers (of
    one model or of two models) with the same shape run once, and a code or knob change re-runs."""
    mod = load_method(method)
    d = {"method": method, "settings": mod.SETTINGS, "objective": mod.OBJECTIVE,
         "code": {m: _code_hash(m) for m in sorted(set(FINGERPRINT_MODULES) | {mod.__name__})},
         "kernel": spec.kernel, "problem": list(spec.problem), "stride": list(spec.stride),
         "dilation": list(spec.dilation), "depthwise": spec.depthwise,
         "operands_are_activations": spec.operands_are_activations,
         "hw": {k: v for k, v in sorted(vars(spec.hw).items())}, "budget": int(budget), "seed": int(seed)}
    return hashlib.sha256(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()


def cached(fn: str, fp: str) -> bool:
    """A finished result for exactly this fingerprint exists. A stale file (other code or knobs)
    is not an error: it is re-run and overwritten."""
    if not os.path.exists(fn):
        return False
    try:
        with open(fn) as f:
            return json.load(f).get("fingerprint") == fp
    except (OSError, ValueError):
        return False


def write_result(fn: str, d: Dict[str, Any]) -> str:
    os.makedirs(os.path.dirname(fn) or ".", exist_ok=True)
    with open(fn + ".tmp", "w") as f:
        json.dump(d, f)
    os.replace(fn + ".tmp", fn)
    return fn
