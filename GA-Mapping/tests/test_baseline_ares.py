"""P6b-2: ARES = GAMMA's GA (unstated settings from GAMMA) with latency fitness.
Run: python3 -m pytest -q tests/test_baseline_ares.py"""
from __future__ import annotations

import random

from test_baselines_published import CONV, FC, pspec  # noqa: F401
from Genetic_Algorithm.baselines import ares, gamma, published as pb


def test_settings_are_gammas_and_objective_latency():
    assert ares.OBJECTIVE == "latency"
    for k in ("population", "crossover_rate", "reorder_rate", "tile_mutation_rate", "elite_ratio",
              "parents_ratio"):
        assert ares.SETTINGS[k] == gamma.SETTINGS[k]


def test_deterministic_and_seed_dependent():
    s = pspec(CONV, "magic")
    r1 = pb.run_published("ares", s, 4000, seed=1)
    r2 = pb.run_published("ares", s, 4000, seed=1)
    r3 = pb.run_published("ares", s, 4000, seed=7)
    assert r1["genome"] == r2["genome"] and r1["evals"] == 4000
    assert r1["genome"] != r3["genome"]


def test_result_is_least_latency_evaluated():
    s = pspec(FC, "majority")
    fit = pb.PublishedFitness(s, 3000, "latency")
    try:
        ares.search(s, fit, random.Random(0))
    except pb.Exhausted:
        pass
    assert fit.best_f == min(v[1][1] for v in fit.cache.values() if v[1] is not None)


def test_mutation_energy_fitness_changes_result(monkeypatch):
    """Mutation test: ARES with GAMMA's energy objective returns a different mapping."""
    s = pspec(CONV, "majority")
    r1 = pb.run_published("ares", s, 4000, seed=0)
    monkeypatch.setattr(ares, "OBJECTIVE", "energy")
    r2 = pb.run_published("ares", s, 4000, seed=0)
    assert r1["genome"] != r2["genome"]
    assert r1["latency"] <= r2["latency"] and r2["energy"] <= r1["energy"]
