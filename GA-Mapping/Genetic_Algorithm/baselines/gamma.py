"""GAMMA (Kao & Krishna, ICCAD'20; code github.com/maestro-project/gamma, MIT, ``src/GAMMA/gamma.py``,
read 2026-12-08) on our genome and cost model, run as published (D27, ``published.py``).

GAMMA's genome is, per memory level, a parallel dimension with its spatial size plus six
(dimension, tile) pairs whose list order is the loop order. Ours is, per dimension, a factor triple
(L2 = PEs, L1 = columns of a PE, L0 = steps down a column; L2 and L1 are spatial) and, for a
convolution, one loop-order gene per P, Q, R, S that orders the dimension's three levels. Mapping:
  * GAMMA tile sizes of dimension d at every level      = our factor triple of d;
  * GAMMA parallel dimension + spatial size of a level  = which dims carry factors at the spatial
    levels L2 / L1 and how large; mutating it          = re-splitting one dim's factors between a
    spatial level and another level (the plan's "moving a factor between L2 and L1/L0");
  * GAMMA reorder (swap two loops of a level)           = a transposition of one loop-order gene.
Growth and aging (adding / removing a memory level) do not apply to our fixed levels, and are
inactive under GAMMA's default MAESTRO constraint anyway (``gamma.py`` L759).

Operators and their order per generation, from the code (``gamma.py`` L731-772):
  selection   dedupe the population, sort by fitness, keep ``population``; parents = the best
              ``parents_ratio`` (0.4, ``run()``) of the population, at most the valid ones;
              elites = ``int(0.05 * population)``, prepended to the next population unchanged.
              No valid parent -> re-initialise the population (L733).
  crossover   every slot of the (deduplicated, so possibly smaller than ``population``, as in
              GAMMA's code) population is replaced by a child; for each pair of slots two
              distinct parents are drawn uniformly; with probability ``crossover_rate`` one
              dimension is drawn uniformly and the two children swap that dimension's tile sizes
              at every level (= swap the dim's triple gene); order and parallel genes stay.
  reorder     ``len(pop)`` trials; each, with probability ``reorder_rate``, takes a random child
              and a random level (= loop-order gene) and swaps two positions drawn with
              replacement (possibly the same: no change).
  tile mut.   per child ``num_mu_loc`` = 3 tries, each with probability ``tile_rate``, on one
              gene drawn uniformly from the tile genes (one per dimension) and the two parallel
              genes (one per spatial level, L2 and L1). Tile gene: a new tile, uniform over the
              dimension's factorizations (GAMMA draws a uniform integer and clamps; our genes hold
              divisors only). Parallel gene: one dimension is re-split between that spatial level
              and another level, the spatial size a uniform divisor within the level's fanout
              (GAMMA: ``random.choice(get_factors(min(tile, num_pe)))``).
  invalid     fitness -inf in GAMMA (never a parent); here PENALTY_FIT, no repair (GAMMA's
              clamps only restore tile dependencies, which our triples cannot break).
  result      the best mapping ever evaluated (``gamma.py`` L675-681).
Settings: population 200 and all rates 0.5 as published (paper Sec. 4.2; the code's defaults
differ: crossover 0.57, reorder 0.47, tile 0.53); elite ratio 0.05 and parents ratio 0.4 from the
code. Generations: until the equal evaluation budget (D22). Our addition (not GAMMA's): the search
stops when ``STALL_GENERATIONS`` generations in a row evaluate no new distinct mapping (the
population has converged and the budget can never be used). Initial population: uniform random
genomes (GAMMA: random tiles and orders; its two all-ones individuals have no counterpart, since
a tile of 1 at every level is not a factorization of the bound in our encoding).
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Sequence, Tuple

from ..ga_optimizer import PENALTY_FIT, ProblemSpec, random_genome

NAME = "GAMMA"
OBJECTIVE = "energy"
GRADED = False
POPULATION = 200
CROSSOVER_RATE = 0.5
REORDER_RATE = 0.5
TILE_RATE = 0.5
NUM_MU_LOC = 3
ELITE_RATIO = 0.05
PARENTS_RATIO = 0.4
STALL_GENERATIONS = 100
SETTINGS = {"population": POPULATION, "crossover_rate": CROSSOVER_RATE, "reorder_rate": REORDER_RATE,
            "tile_mutation_rate": TILE_RATE, "tile_mutation_tries": NUM_MU_LOC,
            "elite_ratio": ELITE_RATIO, "parents_ratio": PARENTS_RATIO,
            "stall_generations": STALL_GENERATIONS, "objective": "energy incl. weight load (D23, D27)"}

# ----------------------------------------------------------------- encoding helpers (shared)

# Level nesting (outer -> inner) of each loop-order gene, read off coefficients.comb_vectors:
# the coefficient of a level is the product of the sizes of the levels inside it.
# Levels: 0 = L2 (PEs), 1 = L1 (columns), 2 = L0 (column steps), as in the factor triple.
COMB_NEST: Tuple[Tuple[int, int, int], ...] = (
    (2, 1, 0),   # comb 0: (L0 coeff a*b, L1 coeff a, L2 coeff 1) -> L0 outer, L1, L2 inner
    (1, 2, 0),   # comb 1: L1, L0, L2
    (1, 0, 2),   # comb 2: L1, L2, L0
    (0, 1, 2),   # comb 3: L2, L1, L0
    (2, 0, 1),   # comb 4: L0, L2, L1
    (0, 2, 1),   # comb 5: L2, L0, L1
)
NEST_COMB: Dict[Tuple[int, int, int], int] = {p: c for c, p in enumerate(COMB_NEST)}


def transpose_order(comb: int, i: int, j: int) -> int:
    """Swap positions i and j (0..2) of a loop-order gene's level nest."""
    p = list(COMB_NEST[comb])
    p[i], p[j] = p[j], p[i]
    return NEST_COMB[tuple(p)]


def divisors(n: int) -> List[int]:
    return [d for d in range(1, n + 1) if n % d == 0]


def fanout(spec: ProblemSpec, level: int) -> int:
    """Spatial fanout of a level: PEs of the chip (L2) or columns of a PE (L1)."""
    if level == 0:
        return int(spec.pe_budget or spec.hw.max_pe)
    if level == 1:
        return int(spec.hw.num_col)
    raise ValueError(level)


def set_factor(spec: ProblemSpec, genome: List[int], d: int, level: int, partner: int, v: int) -> bool:
    """Set level ``level`` of dim ``d`` to ``v``, taking the change from ``partner`` (the third
    level keeps its factor). False if v does not divide the two levels' product."""
    t = list(spec.triple_choices[d][genome[d]])
    prod = t[level] * t[partner]
    if prod % v:
        return False
    t[level], t[partner] = v, prod // v
    genome[d] = spec.triple_index[d][tuple(t)]
    return True


def swap_dim(a: List[int], b: List[int], d: int) -> None:
    a[d], b[d] = b[d], a[d]


def tile_mutation(spec: ProblemSpec, g: List[int], d: int, rng: random.Random) -> None:
    g[d] = rng.randrange(len(spec.triple_choices[d]))


def parallel_mutation(spec: ProblemSpec, g: List[int], level: int, rng: random.Random) -> None:
    """Re-split one dimension between spatial level ``level`` (0 = L2, 1 = L1) and another level;
    the new spatial size is a uniform divisor of the two levels' product within the fanout."""
    dims = [i for i, b in enumerate(spec.problem) if b > 1]
    if not dims:
        return
    d = rng.choice(dims)
    partner = rng.choice([x for x in (0, 1, 2) if x != level])
    t = spec.triple_choices[d][g[d]]
    prod = t[level] * t[partner]
    cand = [v for v in divisors(prod) if v <= fanout(spec, level)]
    set_factor(spec, g, d, level, partner, rng.choice(cand))


def reorder_mutation(spec: ProblemSpec, g: List[int], rng: random.Random) -> None:
    if not spec.n_order_genes:
        return
    n = len(spec.problem)
    k = n + rng.randrange(spec.n_order_genes)
    i, j = rng.randrange(3), rng.randrange(3)
    g[k] = transpose_order(g[k], i, j)


# ----------------------------------------------------------------- GAMMA's GA (shared by ARES)

def gamma_ga(spec: ProblemSpec, fit, rng: random.Random, *, population: int = POPULATION,
             crossover_rate: float = CROSSOVER_RATE, reorder_rate: float = REORDER_RATE,
             tile_rate: float = TILE_RATE, num_mu_loc: int = NUM_MU_LOC,
             elite_ratio: float = ELITE_RATIO, parents_ratio: float = PARENTS_RATIO,
             stall_generations: int = STALL_GENERATIONS,
             ops: Tuple[str, ...] = ("crossover", "reorder", "tile")) -> List[List[int]]:
    n = len(spec.problem)
    n_elite = int(population * elite_ratio)
    pop = [random_genome(spec, rng) for _ in range(population)]
    f = [fit(g) for g in pop]
    stall = 0
    while True:
        # selection (gamma.py select_parents): dedupe, sort, truncate
        seen, uniq = set(), []
        for g, x in zip(pop, f):
            if tuple(g) not in seen:
                seen.add(tuple(g))
                uniq.append((x, g))
        uniq.sort(key=lambda t: t[0])
        uniq = uniq[:population]
        pop = [g for _x, g in uniq]
        f = [x for x, _g in uniq]
        valid = sum(1 for x in f if x < PENALTY_FIT)
        n_par = min(int(population * parents_ratio), valid)
        if n_par < 1:                      # no valid parent: re-initialise (gamma.py L733)
            evals0 = fit.evals
            pop = [random_genome(spec, rng) for _ in range(population)]
            f = [fit(g) for g in pop]
            stall = stall + 1 if fit.evals == evals0 else 0
            if stall >= stall_generations:
                return [list(fit.best)] if fit.best is not None else []
            continue
        parents = pop[:n_par]
        elites = [g[:] for g in pop[:n_elite]]
        kids: List[List[int]] = []
        while len(kids) < len(pop):
            if n_par > 1:
                i, j = rng.sample(range(n_par), 2)
            else:
                i = j = 0
            a, b = parents[i][:], parents[j][:]
            if "crossover" in ops and rng.random() < crossover_rate:
                swap_dim(a, b, rng.randrange(n))
            kids.append(a)
            if len(kids) < len(pop):
                kids.append(b)
        if "reorder" in ops:
            for _ in range(len(kids)):
                if rng.random() < reorder_rate:
                    reorder_mutation(spec, kids[rng.randrange(len(kids))], rng)
        if "tile" in ops:
            for g in kids:
                for _ in range(num_mu_loc):
                    if rng.random() < tile_rate:
                        pick = rng.randrange(n + 2)
                        if pick < n:
                            tile_mutation(spec, g, pick, rng)
                        else:
                            parallel_mutation(spec, g, pick - n, rng)
        evals0 = fit.evals
        pop = elites + kids
        f = [fit(g) for g in pop]
        stall = stall + 1 if fit.evals == evals0 else 0
        if stall >= stall_generations:
            return [list(fit.best)] if fit.best is not None else []


def search(spec: ProblemSpec, fit, rng: random.Random) -> List[List[int]]:
    return gamma_ga(spec, fit, rng)
