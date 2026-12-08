"""Shared harness for the search-based mapping baselines (P6a-6; sessions C, C2, C3).

Every search baseline runs on **our** layer spec (same layers, same 4-tuple genome with L3
passes, same row budget) and is scored by **our** cost model, so it tests search quality only.
The harness gives every method the same treatment as our GA in ``tools/fit_report.py archive``:

* PE budgets chip >> k, k = 0 .. budget_steps-1 (as ours).
* Equal budget (D22): the distinct evaluations (``Fitness.evals``) our GA spent on the same
  (shape, substrate), read from our archive file's ``evals``, split evenly over the PE budgets
  (the remainder goes to the first ones).
* Every evaluation goes through ``BudgetFitness`` (a ``ga_optimizer.Fitness``): it counts
  distinct genomes and raises ``Exhausted`` when a new one would exceed the budget.
* The archive rule of ours (F13): every feasible evaluated mapping that is non-dominated in
  (energy, energy + weight load, PEs, latency), plus the genomes the method returns, merged over
  the budgets and then expanded into its pass variants (``ga_optimizer.expand_archive``).
* The same output file as ours (``write_archive``), so ``fit_report.py report`` and the
  allocator read it unchanged. Scoring after that (``method_archive`` -> ``plan_model``) is the
  same for every method; baselines use sequential reload (D14).

A method is a module ``Genetic_Algorithm/baselines/<name>.py`` with ``NAME``, ``OBJECTIVE``
("energy" | "latency"), ``SETTINGS`` (dict, recorded in the file) and
``search(spec, fit, rng) -> list[genome]``: ``spec`` carries the PE budget, ``fit`` is the budgeted
fitness to call for every evaluation, ``rng`` a ``random.Random``. ``search`` may stop on its own
(e.g. a victory condition) or let ``Exhausted`` propagate.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import os
import random
import time
from dataclasses import replace
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .. import cost_model as cm  # noqa: F401  (re-exported for methods)
from ..ga_optimizer import (Fitness, ProblemSpec, archive_add, evaluate_full, expand_archive)


class Exhausted(Exception):
    """The evaluation budget is used up."""


class BudgetFitness(Fitness):
    """``Fitness`` with the F13 archive on and a cap on distinct evaluations. Cached genomes are
    free (as in our GA, where ``evals`` counts distinct genomes)."""

    def __init__(self, spec: ProblemSpec, budget: int, graded: bool = True):
        super().__init__(spec, graded=graded, archive=True)
        self.budget = int(budget)

    @property
    def left(self) -> int:
        return self.budget - self.evals

    def __call__(self, g: Sequence[int]) -> float:
        if tuple(g) not in self.cache and self.evals >= self.budget:
            raise Exhausted
        return super().__call__(g)


def load_method(name: str):
    mod = importlib.import_module(f"{__package__}.{name}")
    for attr in ("NAME", "OBJECTIVE", "SETTINGS", "search"):
        if not hasattr(mod, attr):
            raise AttributeError(f"baseline {name!r} has no {attr}")
    if mod.OBJECTIVE not in ("energy", "latency", "energy_reload"):
        raise ValueError(f"{name}: OBJECTIVE {mod.OBJECTIVE!r}")
    return mod


def archive_name(key: str, sub: str) -> str:
    """File name of a (shape, substrate) archive, as ``fit_report.py archive`` writes it."""
    return f"{sub}__{hashlib.sha1(key.encode()).hexdigest()[:16]}.json"


def our_evals(ours_dir: str, key: str, sub: str) -> int:
    """D22: the distinct evaluations our GA spent on this (shape, substrate)."""
    fn = os.path.join(ours_dir, archive_name(key, sub))
    with open(fn) as f:
        x = json.load(f)
    if x["key"] != key or x["substrate"] != sub:
        raise ValueError(f"{fn}: holds {x['key']} {x['substrate']}")
    return int(x["evals"])


def split_budget(total: int, steps: int) -> List[int]:
    q, r = divmod(int(total), int(steps))
    return [q + (1 if k < r else 0) for k in range(steps)]


def method_seed(seed: int, k: int) -> int:
    """Seed of PE budget k for a method run with ``seed`` (independent of the method)."""
    return 1_000_003 * int(seed) + int(k)


def run_method(name: str, spec: ProblemSpec, total_budget: int, budget_steps: int, seed: int,
               log=None) -> Tuple[Dict[Tuple[int, ...], Tuple[float, ...]], Dict[str, Any]]:
    """Run baseline ``name`` on ``spec`` (whole-chip spec, passes as in the experiment) at every
    PE budget with the equal budget split. Returns (archive genome -> point, run info)."""
    mod = load_method(name)
    merged: Dict[Tuple[int, ...], Tuple[float, ...]] = {}
    budgets = split_budget(total_budget, budget_steps)
    info: Dict[str, Any] = {"evals": 0, "evals_per_budget": [], "stopped_by": [], "returned": 0}
    t0 = time.time()
    for k, b in enumerate(budgets):
        sk = replace(spec, pe_budget=max(1, spec.hw.max_pe >> k), objective=mod.OBJECTIVE)
        fit = BudgetFitness(sk, b, graded=getattr(mod, "GRADED", True))
        rng = random.Random(method_seed(seed, k))
        try:
            out = list(mod.search(sk, fit, rng))
            info["stopped_by"].append("method")
        except Exhausted:
            out = []
            info["stopped_by"].append("budget")
        info["evals"] += fit.evals
        info["evals_per_budget"].append(fit.evals)
        info["returned"] += len(out)
        cand = list(fit.archive) + [tuple(g) for g in out]
        for g in cand:
            ev = evaluate_full(spec, g)
            if ev.feasible:
                archive_add(merged, tuple(g), ev)
        if log:
            log(f"{name} k={k}: {fit.evals}/{b} evals ({info['stopped_by'][-1]}), archive {len(merged)}")
    info["pass_variants_evaluated"] = expand_archive(spec, merged) if spec.passes else 0
    info["seconds"] = time.time() - t0
    info["budget"] = int(total_budget)
    info["budgets"] = budgets
    return merged, info


def write_archive(fn: str, *, key: str, layer: str, sub: str,
                  archive: Dict[Tuple[int, ...], Tuple[float, ...]], evals: int, seconds: float,
                  settings: Dict[str, Any], provenance: Dict[str, Any],
                  extra: Optional[Dict[str, Any]] = None) -> str:
    """The archive file format of ``tools/fit_report.py archive`` (written atomically)."""
    d = {"key": key, "layer": layer, "substrate": sub,
         "archive": [[list(g), list(v)] for g, v in archive.items()],
         "evals": evals}
    d.update(extra or {})
    d.update({"seconds": seconds, "ga": settings, "provenance": provenance})
    os.makedirs(os.path.dirname(fn) or ".", exist_ok=True)
    with open(fn + ".tmp", "w") as f:
        json.dump(d, f)
    os.replace(fn + ".tmp", fn)
    return fn
