"""MEDEA (Russo et al., DATE'22; ``Baseline-Papers/MEDEA/GUIDE.md``; code github.com/Haimrich/medea,
``src/mapper.cpp`` + ``src/mapper-thread.cpp``, read 2026-12-08) on our genome and cost model, run as
published (D27, ``published.py``).

MEDEA is NSGA-II over Timeloop mappings with three objectives {energy, cycles, area}. Here:
(energy, latency, PEs used), energy and latency with the weight load (D27); PEs stand for area.
Settings of the published runs (paper Sec. V and ``examples/medea.yaml``): population 120, fill
mutation 0.7, parallel (fanout) mutation 0.7, random mutation 0.4, binary tournament on, no
immigrants; generations: until the equal evaluation budget (D22) or our stall stop.

Our genome per dimension is a factor triple (L2 PEs, L1 columns, L0 column steps), outer -> inner
L2, L1, L0; L2 and L1 are spatial (fanout: the chip's PEs, a PE's columns). L2, the outermost
level, plays MEDEA's DRAM level (it absorbs factor compensation and is not a crossover level).
Loop-order genes order one dimension's levels (P, Q, R, S of a convolution).
  crossover   every pair (MEDEA has no crossover probability). A level other than the outermost
              is drawn uniformly (L1 or L0); the children exchange that level's factors of every
              dimension (``mapper-thread.cpp`` Crossover). Factor compensation
              (``FactorCompensation``): a factor that shrinks multiplies the outermost level; one
              that grows by f takes gcd(f, factor) from the other levels, outermost first
              (``medea_compensation``, literal; ``compensate`` is the closed form, tested equal).
              MEDEA also swaps the level's loop permutation; our loop order is per dimension, not
              per level, so it is not exchanged.
  mutation    in MEDEA's order, each independently: fill (0.7; not in generation 0, where MEDEA's
              stale-engine check skips it), fanout (0.7), random (0.4).
    fill      a storage level ``floor(2 Exp(3.5))`` (MEDEA's distribution for S = 3 levels;
              2 -> 1): 0 = L0 (rows of a column) with probability 0.83, else L1 (columns). Every
              dimension in turn gets the largest factor at that level that still fits the level's
              capacity ("inverting Eq. 1"), with compensation. (MEDEA computes one ratio from the
              previous genome and may over-fill; we check the current genome, so it never does.)
    fanout    for each spatial level (L2, L1) and each dimension with a factor > 1 there, the
              factor becomes the largest the remaining fanout allows, capped at the bound; if it
              does not divide the bound, no change (MEDEA has no divisor search), with
              compensation.
    random    with probability 1/2 a factor swap (one dimension's factors trade two random
              distinct levels), else a permutation swap (two distinct positions of one loop-order
              gene; GEMM: the factor swap).
  validity    a draw whose PE or column product exceeds the fanout fails ``ConstructMapping`` and
              is redrawn without an evaluation; every other mapping is evaluated (counted, D22)
              and rejected if it exceeds the row capacity. A child that fails is replaced by a
              random valid individual; random valid individuals are drawn in an unbounded loop
              (``RandomIndividual`` / ``RandomPopulation``), which ends only at the budget.
  survival    parents + children (2N, duplicates kept, as MEDEA), fast non-dominated sort, then
              rank ascending, crowding descending; boundary crowding 10e14.
  result      the rank-0 front of the final population (``OutputParetoFrontFiles``). With no
              allocator for baselines (D27) the point taken per layer is its least energy (D23).
``run_nsga2`` (F12, 2 objectives, our GA's operators) stays unchanged for R3.8.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

import numpy as np

from .. import cost_model as cm
from ..ga_optimizer import ProblemSpec, random_genome, spec_counts
from .gamma import divisors, fanout, transpose_order
from .search_common import Exhausted

NAME = "MEDEA"
OBJECTIVE = "energy"           # the point taken from the front (D23, D27)
GRADED = False
RETURNS_FRONT = True
POPULATION = 120
FILL_MUTATION_RATE = 0.7
PARALLEL_MUTATION_RATE = 0.7
RANDOM_MUTATION_RATE = 0.4
FILL_EXP_LAMBDA = 3.5
BOUNDARY_CROWDING = 10e14
STALL_GENERATIONS = 100
SETTINGS = {"population": POPULATION, "crossover": "every pair", "fill_mutation_rate": FILL_MUTATION_RATE,
            "parallel_mutation_rate": PARALLEL_MUTATION_RATE, "random_mutation_rate": RANDOM_MUTATION_RATE,
            "fill_level_exp_lambda": FILL_EXP_LAMBDA, "tournament": "binary", "immigrants": 0,
            "stall_generations": STALL_GENERATIONS,
            "objectives": "energy, latency (incl. weight load), PEs", "pick": "least energy on the final front"}

OUTER_TO_INNER = (0, 1, 2)     # L2, L1, L0


def compensate(t: Sequence[int], level: int, v: int, bound: int) -> Tuple[int, int, int]:
    """Closed form of MEDEA's factor compensation: ``level`` set to ``v`` (a divisor of
    ``bound``); the inner of the two other levels keeps gcd(its factor, bound / v), the outer
    takes the rest."""
    outer, inner = [x for x in OUTER_TO_INNER if x != level]
    rest = bound // v
    out = list(t)
    out[level] = v
    out[inner] = math.gcd(t[inner], rest)
    out[outer] = rest // out[inner]
    return tuple(out)


def medea_compensation(t: Sequence[int], level: int, v: int) -> Tuple[int, int, int]:
    """MEDEA's ``FactorCompensation`` step by step (for the test of ``compensate``)."""
    out = list(t)
    old = out[level]
    if v % old and old % v:                      # neither divides: old -> 1 -> new
        out = list(medea_compensation(out, level, 1))
        return medea_compensation(out, level, v)
    if v <= old:                                 # decreased: the outermost level takes old / new
        outer = [x for x in OUTER_TO_INNER if x != level][0]
        out[outer] *= old // v
    else:                                        # increased by f: gcd from outermost down
        f = v // old
        for x in OUTER_TO_INNER:
            if x == level:
                continue
            g = math.gcd(f, out[x])
            out[x] //= g
            f //= g
    out[level] = v
    return tuple(out)


def _set(spec: ProblemSpec, g: List[int], d: int, t: Tuple[int, int, int]) -> None:
    g[d] = spec.triple_index[d][t]


def crossover_level(spec: ProblemSpec, a: List[int], b: List[int], level: int) -> Tuple[List[int], List[int]]:
    ca, cb = a[:], b[:]
    for d, bound in enumerate(spec.problem):
        ta, tb = spec.triple_choices[d][a[d]], spec.triple_choices[d][b[d]]
        _set(spec, ca, d, compensate(ta, level, tb[level], bound))
        _set(spec, cb, d, compensate(tb, level, ta[level], bound))
    return ca, cb


def random_mutation(spec: ProblemSpec, g: List[int], rng: random.Random) -> None:
    if spec.n_order_genes and rng.random() < 0.5:
        # "exchanging the order of two random loops": two distinct positions of one order gene
        k = len(spec.problem) + rng.randrange(spec.n_order_genes)
        i, j = rng.sample(range(3), 2)
        g[k] = transpose_order(g[k], i, j)
        return
    d = rng.randrange(len(spec.problem))
    i, j = rng.sample(range(3), 2)
    t = list(spec.triple_choices[d][g[d]])
    t[i], t[j] = t[j], t[i]
    _set(spec, g, d, tuple(t))


def _fits_level(spec: ProblemSpec, g: Sequence[int], level: int) -> bool:
    c = spec_counts(spec, g)
    if level == 2:
        return c.rows_needed <= spec.hw.num_row
    return c.col_pe <= spec.hw.num_col


def fill_level(rng: random.Random) -> int:
    """MEDEA: level = floor((S - 1) Exp(3.5)), S = 3, S - 1 -> S - 2; returned as a triple
    position (storage level 0 = L0 -> 2, level 1 = L1 -> 1)."""
    lev = min(int(2 * rng.expovariate(FILL_EXP_LAMBDA)), 1)
    return 2 - lev


def fill_mutation(spec: ProblemSpec, g: List[int], rng: random.Random) -> None:
    level = fill_level(rng)
    for d, bound in enumerate(spec.problem):
        t = spec.triple_choices[d][g[d]]
        for v in sorted((v for v in divisors(bound) if v % t[level] == 0 and v > t[level]), reverse=True):
            h = g[:]
            _set(spec, h, d, compensate(t, level, v, bound))
            if _fits_level(spec, h, level):
                g[d] = h[d]
                break


def parallel_mutation(spec: ProblemSpec, g: List[int], rng: random.Random) -> None:
    for level in (0, 1):
        for d, bound in enumerate(spec.problem):
            t = spec.triple_choices[d][g[d]]
            if t[level] <= 1:
                continue
            par = 1
            for i in range(len(spec.problem)):
                par *= spec.triple_choices[i][g[i]][level]
            v = fanout(spec, level) // (par // t[level])
            if v < 1:
                continue
            if bound < v:
                v = bound
            elif bound % v:
                continue
            _set(spec, g, d, compensate(t, level, v, bound))


def fanout_ok(spec: ProblemSpec, g: Sequence[int]) -> bool:
    """Timeloop's ``ConstructMapping`` check: spatial products within the fanout (no evaluation)."""
    n_pe = col = 1
    for d in range(len(spec.problem)):
        t = spec.triple_choices[d][g[d]]
        n_pe *= t[0]
        col *= t[1]
    return n_pe <= fanout(spec, 0) and col <= spec.hw.num_col


def valid(spec: ProblemSpec, g: Sequence[int]) -> bool:
    return fanout_ok(spec, g) and cm.violations(spec_counts(spec, g), spec.hw, spec.pe_budget).feasible


# Our guard (not MEDEA's): draws in a row that add no new evaluation before the search stops (a
# layer whose small mapping space is fully evaluated without a valid mapping would loop forever).
MAX_DRAWS_WITHOUT_NEW_EVAL = 100_000


class NoValidMapping(Exception):
    pass


def random_individual(spec: ProblemSpec, fit, rng: random.Random) -> List[int]:
    """Unbounded loop, as MEDEA: fanout failures are redrawn free, the rest are evaluated. Ends
    at the budget (``Exhausted``) or, our guard, when ``MAX_DRAWS_WITHOUT_NEW_EVAL`` draws in a
    row evaluate nothing new (``NoValidMapping``)."""
    idle = 0
    while True:
        g = random_genome(spec, rng)
        n0 = fit.evals
        if fanout_ok(spec, g) and fit.point(g) is not None:
            return g
        idle = idle + 1 if fit.evals == n0 else 0
        if idle >= MAX_DRAWS_WITHOUT_NEW_EVAL:
            raise NoValidMapping


def nondominated_ranks(objs: np.ndarray) -> List[List[int]]:
    """Fronts of a (n, k) array (minimisation)."""
    le = (objs[:, None, :] <= objs[None, :, :]).all(-1)
    lt = (objs[:, None, :] < objs[None, :, :]).any(-1)
    dom = le & lt                       # dom[i, j]: i dominates j
    cnt = dom.sum(0)
    fronts, left = [], np.ones(len(objs), bool)
    while left.any():
        cur = np.where(left & (cnt == 0))[0]
        fronts.append(cur.tolist())
        left[cur] = False
        cnt = cnt - dom[cur].sum(0)
    return fronts


def crowding(front: List[int], objs: np.ndarray) -> dict:
    d = {i: 0.0 for i in front}
    for m in range(objs.shape[1]):
        srt = sorted(front, key=lambda i: objs[i, m])
        lo, hi = objs[srt[0], m], objs[srt[-1], m]
        d[srt[0]] = d[srt[-1]] = BOUNDARY_CROWDING
        if hi > lo:
            for k in range(1, len(srt) - 1):
                d[srt[k]] += (objs[srt[k + 1], m] - objs[srt[k - 1], m]) / (hi - lo)
    return d


def _objs(fit, pop) -> np.ndarray:
    return np.array([fit.point(g) for g in pop], dtype=float)


def _rank_crowd(objs):
    rank, crowd = {}, {}
    for r, fr in enumerate(nondominated_ranks(objs)):
        for i in fr:
            rank[i] = r
        crowd.update(crowding(fr, objs))
    return rank, crowd


def search(spec: ProblemSpec, fit, rng: random.Random) -> List[List[int]]:
    """NSGA-II until the stall stop; at the budget, the front of the last full population."""
    state = {"pop": []}
    try:
        return _nsga(spec, fit, rng, state)
    except (Exhausted, NoValidMapping):
        return front_of(fit, state["pop"])      # every member is cached: no new evaluation


def _nsga(spec: ProblemSpec, fit, rng: random.Random, state: dict) -> List[List[int]]:
    pop: List[List[int]] = []
    for _ in range(POPULATION):
        pop.append(random_individual(spec, fit, rng))
        state["pop"] = pop
    objs = _objs(fit, pop)
    stall = 0
    gen = 0
    while True:
        rank, crowd = _rank_crowd(objs)

        def tournament():
            b1, b2 = rng.randrange(len(pop)), rng.randrange(len(pop))
            if rank[b1] < rank[b2] or (rank[b1] == rank[b2] and crowd[b1] > crowd[b2]):
                return pop[b1]
            return pop[b2]

        evals0 = fit.evals
        kids: List[List[int]] = []
        while len(kids) < POPULATION:
            a, b = crossover_level(spec, tournament(), tournament(), rng.choice((1, 2)))
            for c in (a, b):
                if gen > 0 and rng.random() < FILL_MUTATION_RATE:
                    fill_mutation(spec, c, rng)
                if rng.random() < PARALLEL_MUTATION_RATE:
                    parallel_mutation(spec, c, rng)
                if rng.random() < RANDOM_MUTATION_RATE:
                    random_mutation(spec, c, rng)
                if not (fanout_ok(spec, c) and fit.point(c) is not None):
                    c = random_individual(spec, fit, rng)
                kids.append(c)
        union = pop + kids[:POPULATION]
        uobjs = _objs(fit, union)
        rank, crowd = _rank_crowd(uobjs)
        keep = sorted(range(len(union)), key=lambda i: (rank[i], -crowd[i]))[:POPULATION]
        pop = [union[i] for i in keep]
        objs = uobjs[keep]
        state["pop"] = pop
        gen += 1
        stall = stall + 1 if fit.evals == evals0 else 0
        if stall >= STALL_GENERATIONS:
            return front_of(fit, pop)


def front_of(fit, pop) -> List[List[int]]:
    if not pop:
        return []
    objs = _objs(fit, pop)
    out, seen = [], set()
    for i in nondominated_ranks(objs)[0]:
        if tuple(pop[i]) not in seen:
            seen.add(tuple(pop[i]))
            out.append(list(pop[i]))
    return out
