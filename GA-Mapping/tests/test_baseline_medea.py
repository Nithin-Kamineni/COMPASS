"""P6b-3: MEDEA (NSGA-II, 3 objectives, MEDEA's domain operators). Run: python3 -m pytest -q tests/test_baseline_medea.py"""
from __future__ import annotations

import itertools
import random

import numpy as np

from test_baselines_published import CONV, FC, pspec  # noqa: F401
from Genetic_Algorithm.baselines import medea, published as pb
from Genetic_Algorithm.ga_optimizer import random_genome, spec_counts


def rand_g(s, rng):
    return random_genome(s, rng)


def test_compensate_keeps_product_and_absorbs_outer():
    for bound in (12, 64, 96, 147):
        divs = [d for d in range(1, bound + 1) if bound % d == 0]
        for t in itertools.product(divs, repeat=3):
            if t[0] * t[1] * t[2] != bound:
                continue
            for lev in range(3):
                for v in divs:
                    u = medea.compensate(t, lev, v, bound)
                    assert u[0] * u[1] * u[2] == bound and u[lev] == v
                    outer, inner = [x for x in (0, 1, 2) if x != lev]
                    assert t[inner] % u[inner] == 0            # inner only shrinks (gcd)
                    if (bound // v) % t[inner] == 0:
                        assert u[inner] == t[inner]            # outer absorbs when it can


def test_compensate_equals_medea_factor_compensation():
    for bound in (12, 64, 96, 147, 360):
        divs = [d for d in range(1, bound + 1) if bound % d == 0]
        for t in itertools.product(divs, repeat=3):
            if t[0] * t[1] * t[2] != bound:
                continue
            for lev in range(3):
                for v in divs:
                    assert medea.compensate(t, lev, v, bound) == medea.medea_compensation(t, lev, v)


def test_fill_level_distribution():
    rng = random.Random(0)
    n = 20000
    p0 = sum(medea.fill_level(rng) == 2 for _ in range(n)) / n
    assert abs(p0 - (1 - np.exp(-3.5 * 0.5))) < 0.01          # P(floor(2 Exp(3.5)) = 0)


def test_random_individual_counts_capacity_rejections():
    s = pspec(FC, "majority")
    fit = pb.PublishedFitness(s, 10**6, "energy")
    g = medea.random_individual(s, fit, random.Random(0))
    assert medea.valid(s, g) and fit.point(g) is not None
    assert all(medea.fanout_ok(s, k) for k in fit.cache)       # fanout failures never evaluated
    assert sum(1 for v in fit.cache.values() if v[1] is None) >= 1   # capacity rejections cost evals


def tiny_infeasible_spec():
    from dataclasses import replace
    s = pspec(FC, "majority")
    hw = replace(s.hw, num_row=1)                              # nothing fits one row
    return replace(s, hw=hw)


def test_no_valid_mapping_terminates(monkeypatch):
    """Review finding: a layer with no valid mapping must not loop forever."""
    monkeypatch.setattr(medea, "MAX_DRAWS_WITHOUT_NEW_EVAL", 2000)
    s = tiny_infeasible_spec()
    r = pb.run_published("medea", s, 10**9, seed=0)
    assert not r["feasible"] and r["stopped_by"] == "method"


def test_permutation_swap_always_changes_the_gene():
    """Review finding: MEDEA swaps two distinct positions (GAMMA's reorder may draw the same)."""
    s = pspec(CONV, "magic")
    rng = random.Random(0)
    n = len(s.problem)

    class PermBranch(random.Random):
        def random(self):
            return 0.0                                         # always the permutation branch

    pr = PermBranch(1)
    for _ in range(300):
        g = rand_g(s, rng)
        h = g[:]
        medea.random_mutation(s, h, pr)
        assert h[:n] == g[:n] and h != g

def test_crossover_level_exchanges_the_level():
    s = pspec(CONV, "magic")
    rng = random.Random(0)
    for _ in range(100):
        a, b = rand_g(s, rng), rand_g(s, rng)
        lev = rng.randrange(3)
        ca, cb = medea.crossover_level(s, a, b, lev)
        for d in range(len(s.problem)):
            assert s.triple_choices[d][ca[d]][lev] == s.triple_choices[d][b[d]][lev]
            assert s.triple_choices[d][cb[d]][lev] == s.triple_choices[d][a[d]][lev]
        assert ca[len(s.problem):] == a[len(s.problem):]


def test_fill_raises_each_dimension_to_the_largest_fitting_factor():
    """Fill: every dimension in turn gets the largest factor at the level that still fits; the
    level fits afterwards and no changed dimension could take a larger factor at the end."""
    s = pspec(CONV, "majority")
    rng = random.Random(3)
    raised = 0
    for _ in range(200):
        g = rand_g(s, rng)
        h = g[:]
        state = rng.getstate()
        lev = medea.fill_level(rng)
        rng.setstate(state)
        medea.fill_mutation(s, h, rng)
        diff = [d for d in range(len(s.problem)) if g[d] != h[d]]
        for d in diff:
            t0, t1 = s.triple_choices[d][g[d]], s.triple_choices[d][h[d]]
            assert t1[lev] > t0[lev] and t1[lev] % t0[lev] == 0
            assert t1[0] * t1[1] * t1[2] == s.problem[d]
        if diff:
            raised += 1
            assert medea._fits_level(s, h, lev)
            d = diff[-1]
            t1 = s.triple_choices[d][h[d]]
            for v in (v for v in medea.divisors(s.problem[d]) if v > t1[lev] and v % t1[lev] == 0):
                k = h[:]
                k[d] = s.triple_index[d][medea.compensate(t1, lev, v, s.problem[d])]
                assert not medea._fits_level(s, k, lev)
    assert raised > 5


def test_parallel_mutation_keeps_products_and_raises_spatial():
    s = pspec(CONV, "magic")
    rng = random.Random(5)
    grew = 0
    for _ in range(300):
        g = rand_g(s, rng)
        if not medea.fanout_ok(s, g):
            continue
        c0 = spec_counts(s, g)
        medea.parallel_mutation(s, g, rng)
        c = spec_counts(s, g)
        grew += c.n_pe > c0.n_pe or c.col_pe > c0.col_pe
        for d, b in enumerate(s.problem):
            t = s.triple_choices[d][g[d]]
            assert t[0] * t[1] * t[2] == b
    assert grew > 0


def test_valid_matches_violations():
    s = pspec(FC, "majority")
    rng = random.Random(0)
    from Genetic_Algorithm import cost_model as cm
    for _ in range(500):
        g = rand_g(s, rng)
        assert medea.valid(s, g) == cm.violations(spec_counts(s, g), s.hw, None).feasible


def test_nondominated_ranks_brute_force():
    rng = np.random.default_rng(0)
    objs = rng.integers(0, 6, size=(40, 3)).astype(float)
    fronts = medea.nondominated_ranks(objs)
    rank = {i: r for r, f in enumerate(fronts) for i in f}
    assert sorted(rank) == list(range(40))
    dom = lambda a, b: (a <= b).all() and (a < b).any()  # noqa: E731
    for i in range(40):
        for j in range(40):
            if dom(objs[i], objs[j]):
                assert rank[i] < rank[j]
    for f in fronts:
        for i, j in itertools.permutations(f, 2):
            assert not dom(objs[i], objs[j])


def test_deterministic_budget_and_front():
    s = pspec(CONV, "magic")
    r1 = pb.run_published("medea", s, 20000, seed=1)
    r2 = pb.run_published("medea", s, 20000, seed=1)
    r3 = pb.run_published("medea", s, 20000, seed=4)
    assert r1["genome"] == r2["genome"] and r1["evals"] == 20000 and r1["stopped_by"] == "budget"
    assert r1["genome"] != r3["genome"]
    front = r1["front"]
    assert front
    pts = np.array([p for _g, p in front])
    assert len(medea.nondominated_ranks(pts)[0]) == len(pts)        # the returned set is a front
    assert min(p[0] for _g, p in front) == r1["energy"]             # pick = least energy on it


def test_mutation_no_domain_operators_changes_result(monkeypatch):
    s = pspec(CONV, "majority")
    r1 = pb.run_published("medea", s, 20000, seed=0)
    monkeypatch.setattr(medea, "fill_mutation", lambda spec, g, rng: None)
    monkeypatch.setattr(medea, "parallel_mutation", lambda spec, g, rng: None)
    r2 = pb.run_published("medea", s, 20000, seed=0)
    assert r1["genome"] != r2["genome"]
