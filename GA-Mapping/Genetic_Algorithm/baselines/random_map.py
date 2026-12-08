"""Random mapping baseline (P6a-7).

Uniform samples of our genome on the passes spec (``ga_optimizer.random_genome``: each factor
tuple, L3 included, and each loop-order gene drawn uniformly), repaired exactly as our GA repairs
its children (``ga_optimizer.repair``, F3), evaluated by our cost model, best by energy (D23). It
stops when the equal budget of distinct evaluations (D22) is used, or when the space is smaller
than the budget (``MAX_DRAWS_PER_EVAL`` consecutive draws without a new genome).
The harness (``search_common``) keeps every feasible non-dominated sample, as for ours.
"""
from __future__ import annotations

import random
from typing import List

from ..ga_optimizer import PENALTY_FIT, ProblemSpec, random_genome, repair

NAME = "Random"
OBJECTIVE = "energy"
GRADED = True
# Our choice (not a published setting): a small layer can have fewer distinct repaired genomes
# than the budget; stop after this many draws in a row that hit the fitness cache.
MAX_DRAWS_PER_EVAL = 1000
SETTINGS = {"sampling": "uniform random_genome on the passes spec", "repair": True,
            "max_consecutive_duplicate_draws": MAX_DRAWS_PER_EVAL}


def search(spec: ProblemSpec, fit, rng: random.Random) -> List[List[int]]:
    best, best_f = None, PENALTY_FIT
    dup = 0
    while dup < MAX_DRAWS_PER_EVAL:
        g = random_genome(spec, rng)
        repair(spec, g, rng)
        n0 = fit.evals
        f = fit(g)                       # raises search_common.Exhausted at the budget
        dup = dup + 1 if fit.evals == n0 else 0
        if f < best_f:
            best, best_f = g, f
    return [best] if best is not None else []
