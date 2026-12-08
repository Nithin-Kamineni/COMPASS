"""P6b-1: GAMMA. Run: python3 -m pytest -q tests/test_baseline_gamma.py"""
from __future__ import annotations

import itertools
import random

import pytest

from test_baselines_published import CONV, FC, pspec  # noqa: F401
from Genetic_Algorithm.baselines import gamma, published as pb
from Genetic_Algorithm.coefficients import comb_vectors


def test_comb_nest_matches_coefficients():
    """Each loop-order gene's level nest: a level's coefficient is the product of the sizes of
    the levels inside it (sizes L2 = a, L1 = b, L0 = j; triple positions 0, 1, 2)."""
    a, b, j = 2, 3, 5
    size = (a, b, j)
    for comb, nest in enumerate(gamma.COMB_NEST):
        coef = {}
        for k, lev in enumerate(nest):
            coef[lev] = 1
            for inner in nest[k + 1:]:
                coef[lev] *= size[inner]
        l0, l1, l2 = comb_vectors(a, b, j)[comb]
        assert (coef[2], coef[1], coef[0]) == (l0, l1, l2)
    assert sorted(gamma.COMB_NEST) == sorted(itertools.permutations(range(3)))


def test_transpose_order():
    for c in range(6):
        assert gamma.transpose_order(c, 1, 1) == c
        for i, k in itertools.combinations(range(3), 2):
            t = gamma.transpose_order(c, i, k)
            assert t != c and gamma.transpose_order(t, i, k) == c


def test_parallel_mutation_keeps_product_and_fanout():
    s = pspec(CONV, "magic")
    rng = random.Random(0)
    for _ in range(300):
        g = [rng.randrange(len(o)) for o in s.triple_choices] + [rng.randrange(6) for _ in range(4)]
        h = g[:]
        lev = rng.randrange(2)
        gamma.parallel_mutation(s, h, lev, rng)
        diff = [d for d in range(len(s.problem)) if g[d] != h[d]]
        assert len(diff) <= 1 and h[len(s.problem):] == g[len(s.problem):]
        for d in diff:
            t0, t1 = s.triple_choices[d][g[d]], s.triple_choices[d][h[d]]
            other = [x for x in range(3) if x != lev and t0[x] == t1[x]]
            assert other                                    # one level is untouched
            assert t1[lev] <= gamma.fanout(s, lev)


def test_crossover_swaps_one_dimension():
    a, b = [1, 2, 3, 4], [5, 6, 7, 8]
    gamma.swap_dim(a, b, 2)
    assert a == [1, 2, 7, 4] and b == [5, 6, 3, 8]


def test_deterministic_and_seed_dependent(method="gamma"):
    s = pspec(CONV, "magic")
    r1 = pb.run_published(method, s, 4000, seed=1)
    r2 = pb.run_published(method, s, 4000, seed=1)
    r3 = pb.run_published(method, s, 4000, seed=7)
    assert r1["genome"] == r2["genome"] and r1["evals"] == r2["evals"] == 4000
    assert r1["genome"] != r3["genome"]


def test_result_is_best_of_everything_evaluated():
    s = pspec(FC, "magic")
    fit = pb.PublishedFitness(s, 3000, "energy")
    try:
        gamma.search(s, fit, random.Random(0))
    except pb.Exhausted:
        pass
    best = min(v[1][0] for v in fit.cache.values() if v[1] is not None)
    assert fit.best_f == best == fit.point(fit.best)[0]


def test_mutation_no_operators_changes_result(monkeypatch):
    """Mutation test: GAMMA with crossover and both mutations disabled is only its initial
    population (plus elites), so it stops at the stall rule with a different, worse result."""
    s = pspec(CONV, "majority")
    r1 = pb.run_published("gamma", s, 6000, seed=0)
    monkeypatch.setattr(gamma, "search", lambda sp, fit, rng: gamma.gamma_ga(
        sp, fit, rng, ops=(), stall_generations=5))
    r2 = pb.run_published("gamma", s, 6000, seed=0)
    assert r2["evals"] < 6000 and r2["stopped_by"] == "method"
    assert r2["energy"] > r1["energy"]


def test_no_valid_mapping_terminates():
    """Review finding: no feasible genome in the space -> the re-init loop must stop."""
    from test_baseline_medea import tiny_infeasible_spec
    s = tiny_infeasible_spec()
    fit = pb.PublishedFitness(s, 10**9, "energy")
    out = gamma.gamma_ga(s, fit, random.Random(0), stall_generations=3)
    assert out == [] and fit.best is None


def test_tile_mutation_broken_changes_result(monkeypatch):
    s = pspec(CONV, "magic")
    r1 = pb.run_published("gamma", s, 4000, seed=0)
    monkeypatch.setattr(gamma, "tile_mutation", lambda spec, g, d, rng: None)
    r2 = pb.run_published("gamma", s, 4000, seed=0)
    assert (r1["genome"], r1["evals"]) != (r2["genome"], r2["evals"])
