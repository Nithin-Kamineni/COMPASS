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


def test_fill_raises_to_the_largest_fitting_factor():
    s = pspec(CONV, "majority")
    rng = random.Random(3)
    raised = 0
    for _ in range(200):
        g = rand_g(s, rng)
        h = g[:]
        medea.fill_mutation(s, h, rng)
        diff = [d for d in range(len(s.problem)) if g[d] != h[d]]
        assert len(diff) <= 1
        if diff:
            raised += 1
            d = diff[0]
            t0, t1 = s.triple_choices[d][g[d]], s.triple_choices[d][h[d]]
            lev = 2 if t1[2] > t0[2] else 1
            assert t1[lev] > t0[lev] and t1[lev] % t0[lev] == 0
            assert medea._fits_level(s, h, lev)
            for v in (v for v in medea.divisors(s.problem[d]) if v > t1[lev] and v % t0[lev] == 0):
                k = h[:]
                k[d] = s.triple_index[d][medea.compensate(t0, lev, v, s.problem[d])]
                assert not medea._fits_level(s, k, lev)           # no larger factor fits
    assert raised > 5


def test_parallel_mutation_respects_fanout_when_it_was_respected():
    s = pspec(CONV, "magic")
    rng = random.Random(5)
    for _ in range(200):
        g = medea.random_valid(s, rng)
        medea.parallel_mutation(s, g, rng)
        c = spec_counts(s, g)
        assert c.col_pe <= s.hw.num_col and c.n_pe <= s.hw.max_pe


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
    r1 = pb.run_published("medea", s, 2000, seed=1)
    r2 = pb.run_published("medea", s, 2000, seed=1)
    r3 = pb.run_published("medea", s, 2000, seed=4)
    assert r1["genome"] == r2["genome"] and r1["evals"] == 2000 and r1["stopped_by"] == "budget"
    assert r1["genome"] != r3["genome"]
    front = r1["front"]
    assert front
    pts = np.array([p for _g, p in front])
    assert len(medea.nondominated_ranks(pts)[0]) == len(pts)        # the returned set is a front
    assert min(p[0] for _g, p in front) >= r1["energy"]             # pick = least energy evaluated


def test_mutation_no_domain_operators_changes_result(monkeypatch):
    s = pspec(CONV, "majority")
    r1 = pb.run_published("medea", s, 2000, seed=0)
    monkeypatch.setattr(medea, "fill_mutation", lambda spec, g, rng: None)
    monkeypatch.setattr(medea, "parallel_mutation", lambda spec, g, rng: None)
    r2 = pb.run_published("medea", s, 2000, seed=0)
    assert r1["genome"] != r2["genome"]
