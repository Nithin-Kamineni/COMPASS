"""MEDEA (Russo et al., DATE'22; ``Baseline-Papers/MEDEA/GUIDE.md``, paper Sec. IV) on our genome and
cost model, run as published (D27, ``published.py``).

MEDEA is NSGA-II over Timeloop mappings with three objectives, energy, latency and area, each
mapping evaluated on its "minimal architecture". Here: (energy, latency, PEs used), energy and
latency with the weight load (D27); PEs stand for area (the PEs a mapping occupies). Its operators
(Sec. IV-A, paper_text L206-306), on our genome (factor triple (L2, L1, L0) per dimension, L2 / L1
spatial, L0 the column; level order outer -> inner L2, L1, L0; loop-order genes for P, Q, R, S):
  crossover   "swaps the mapping strategy at the same architectural level between two mappings":
              a level is drawn uniformly and the children exchange that level's factors of every
              dimension. Factor compensation: when a factor changes, the other levels of the same
              dimension absorb the change "starting from the DRAM level" = the outermost other
              level takes the quotient, the inner one keeps the largest part of its factor that
              still divides (``compensate``).
  random mutation (p 0.4): "exchanging the order of two random loops within the same level"
              (a transposition of a loop-order gene) or "exchanging two loops afferent to the same
              dimension between two levels" (two levels of one dimension swap factors); each with
              probability 1/2 (GEMM has no order genes: always the second).
  bottom-up fill (p 0.7): a storage level is drawn with an exponential distribution favouring
              the lower one (L0 the column rows, then L1 the columns of a PE; weights e^0, e^-1,
              rate 1 is our choice), a random dimension's factor there is raised to the largest
              value that still fits the level's capacity ("inverting (1)"), with compensation.
  parallelizing mutation (p 0.7): for each spatial level (L2: PEs, L1: columns) a random
              dimension's spatial factor is set to the largest divisor the level's remaining
              fanout allows (current parallelism / maximum fanout), with compensation.
  invalid     "offsprings that are no longer valid when mutated are replaced by valid individuals
              generated randomly"; the initial population is random valid mappings. Validity is
              the capacity check (rows, columns, PEs), not counted as an evaluation, as for
              Timeloop's mapping validity test; after ``MAX_TRIES`` invalid draws the last draw is
              kept (it gets the infeasible rank).
  selection   NSGA-II: binary tournament on (rank, crowding) (MEDEA's "tournament sel." option;
              size 2 is NSGA-II's), parent + offspring merged, non-dominated sort, crowding cut.
              Infeasible mappings rank behind every feasible one, by total violation.
Settings: population 120 (published); mutation probabilities 0.4 / 0.7 / 0.7 (published);
crossover probability 0.5 (not stated: GAMMA's); generations until the equal budget (D22) or our
stall stop. Result: MEDEA returns its whole front; with no allocator for baselines (D27), the
point taken per layer is the least energy (D23), which NSGA-II keeps (an extreme point).
``run_nsga2`` (F12, 2 objectives, our GA's operators) stays unchanged for R3.8.
"""
from __future__ import annotations

import math
import random
from typing import List, Optional, Sequence, Tuple

import numpy as np

from ..ga_optimizer import PENALTY_FIT, ProblemSpec, random_genome, spec_counts
from .. import cost_model as cm
from .gamma import divisors, fanout, reorder_mutation
from .search_common import Exhausted

NAME = "MEDEA"
OBJECTIVE = "energy"           # the point taken from the front (D23, D27)
GRADED = True
RETURNS_FRONT = True
POPULATION = 120
CROSSOVER_RATE = 0.5
RANDOM_MUTATION_RATE = 0.4
FILL_MUTATION_RATE = 0.7
PARALLEL_MUTATION_RATE = 0.7
FILL_EXP_RATE = 1.0
MAX_TRIES = 1000
STALL_GENERATIONS = 100
SETTINGS = {"population": POPULATION, "crossover_rate": CROSSOVER_RATE,
            "random_mutation_rate": RANDOM_MUTATION_RATE, "fill_mutation_rate": FILL_MUTATION_RATE,
            "parallel_mutation_rate": PARALLEL_MUTATION_RATE, "fill_level_exp_rate": FILL_EXP_RATE,
            "max_valid_draws": MAX_TRIES, "stall_generations": STALL_GENERATIONS,
            "objectives": "energy, latency (incl. weight load), PEs", "pick": "least energy on the front"}

OUTER_TO_INNER = (0, 1, 2)     # L2, L1, L0


def compensate(t: Sequence[int], level: int, v: int, bound: int) -> Tuple[int, int, int]:
    """Factor triple with ``level`` set to ``v`` (a divisor of ``bound``): of the two other
    levels the outer one absorbs the change, the inner keeps gcd(its factor, remaining)."""
    outer, inner = [x for x in OUTER_TO_INNER if x != level]
    rest = bound // v
    out = list(t)
    out[level] = v
    out[inner] = math.gcd(t[inner], rest)
    out[outer] = rest // out[inner]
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
        reorder_mutation(spec, g, rng)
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


def fill_mutation(spec: ProblemSpec, g: List[int], rng: random.Random) -> None:
    w = [math.exp(-FILL_EXP_RATE * k) for k in range(2)]
    level = 2 if rng.random() < w[0] / sum(w) else 1          # L0 (rows) more likely than L1
    d = rng.randrange(len(spec.problem))
    bound = spec.problem[d]
    t = spec.triple_choices[d][g[d]]
    for v in sorted((v for v in divisors(bound) if v % t[level] == 0 and v > t[level]), reverse=True):
        h = g[:]
        _set(spec, h, d, compensate(t, level, v, bound))
        if _fits_level(spec, h, level):
            g[d] = h[d]
            return


def parallel_mutation(spec: ProblemSpec, g: List[int], rng: random.Random) -> None:
    for level in (0, 1):
        d = rng.randrange(len(spec.problem))
        bound = spec.problem[d]
        par = 1
        for i in range(len(spec.problem)):
            par *= spec.triple_choices[i][g[i]][level]
        t = spec.triple_choices[d][g[d]]
        room = fanout(spec, level) // (par // t[level])
        v = max(x for x in divisors(bound) if x <= max(1, room))
        _set(spec, g, d, compensate(t, level, v, bound))


def valid(spec: ProblemSpec, g: Sequence[int]) -> bool:
    """Capacity check (``cost_model.violations``), with the PE and column products tested first
    (they need no counts; same answer, faster)."""
    n_pe = col = 1
    for d in range(len(spec.problem)):
        t = spec.triple_choices[d][g[d]]
        n_pe *= t[0]
        col *= t[1]
    if n_pe > fanout(spec, 0) or col > spec.hw.num_col:
        return False
    return cm.violations(spec_counts(spec, g), spec.hw, spec.pe_budget).feasible


def random_valid(spec: ProblemSpec, rng: random.Random) -> List[int]:
    g = random_genome(spec, rng)
    for _ in range(MAX_TRIES - 1):
        if valid(spec, g):
            return g
        g = random_genome(spec, rng)
    return g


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
        d[srt[0]] = d[srt[-1]] = math.inf
        if hi > lo:
            for k in range(1, len(srt) - 1):
                d[srt[k]] += (objs[srt[k + 1], m] - objs[srt[k - 1], m]) / (hi - lo)
    return d


def _objs(fit, pop) -> np.ndarray:
    out = []
    for g in pop:
        p = fit.point(g)
        if p is None:
            pen = fit(g)               # PENALTY_FIT * (1 + violation)
            out.append((pen, pen, pen))
        else:
            out.append(p)
    return np.array(out, dtype=float)


def search(spec: ProblemSpec, fit, rng: random.Random) -> List[List[int]]:
    """NSGA-II until the stall stop; at the budget, the front of the last full population."""
    state = {"pop": []}
    try:
        return _nsga(spec, fit, rng, state)
    except Exhausted:
        return front_of(fit, state["pop"])          # every member is cached: no new evaluation


def _nsga(spec: ProblemSpec, fit, rng: random.Random, state: dict) -> List[List[int]]:
    pop = [random_valid(spec, rng) for _ in range(POPULATION)]
    objs = _objs(fit, pop)
    state["pop"] = pop
    stall = 0
    while True:
        fronts = nondominated_ranks(objs)
        rank, crowd = {}, {}
        for r, fr in enumerate(fronts):
            for i in fr:
                rank[i] = r
            crowd.update(crowding(fr, objs))

        def select():
            i, j = rng.randrange(len(pop)), rng.randrange(len(pop))
            return pop[i] if (rank[i], -crowd[i]) <= (rank[j], -crowd[j]) else pop[j]

        kids: List[List[int]] = []
        while len(kids) < POPULATION:
            a, b = select(), select()
            if rng.random() < CROSSOVER_RATE:
                a, b = crossover_level(spec, a, b, rng.randrange(3))
            else:
                a, b = a[:], b[:]
            for c in (a, b):
                if rng.random() < RANDOM_MUTATION_RATE:
                    random_mutation(spec, c, rng)
                if rng.random() < FILL_MUTATION_RATE:
                    fill_mutation(spec, c, rng)
                if rng.random() < PARALLEL_MUTATION_RATE:
                    parallel_mutation(spec, c, rng)
                if not valid(spec, c):
                    c[:] = random_valid(spec, rng)
                kids.append(c)
        kids = kids[:POPULATION]
        evals0 = fit.evals
        seen, union = set(), []
        for g in pop + kids:
            if tuple(g) not in seen:
                seen.add(tuple(g))
                union.append(g)
        uobjs = _objs(fit, union)
        nxt: List[int] = []
        for fr in nondominated_ranks(uobjs):
            if len(nxt) + len(fr) <= POPULATION:
                nxt += fr
            else:
                cd = crowding(fr, uobjs)
                nxt += sorted(fr, key=lambda i: -cd[i])[: POPULATION - len(nxt)]
                break
        pop = [union[i] for i in nxt]
        objs = uobjs[nxt]
        state["pop"] = pop
        stall = stall + 1 if fit.evals == evals0 else 0
        if stall >= STALL_GENERATIONS:
            return front_of(fit, pop)


def front_of(fit, pop) -> List[List[int]]:
    objs = _objs(fit, pop)
    out = []
    for i in nondominated_ranks(objs)[0]:
        if objs[i, 0] < PENALTY_FIT:
            out.append(list(pop[i]))
    return out
