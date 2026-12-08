"""Random search as published (D27): uniform samples of the genome, evaluated by the cost model,
invalid samples rejected, best by energy (D23), equal budget (D22).

Same sampling as ``random_map`` (session C) but **without our repair** (``ga_optimizer.repair``,
F3, is part of our GA and is not given to baselines). Stops at the budget, or when
``MAX_DRAWS_PER_EVAL`` draws in a row add no new evaluation (the space is exhausted).
"""
from __future__ import annotations

import random
from typing import List

from ..ga_optimizer import PENALTY_FIT, ProblemSpec, random_genome

NAME = "Random"
OBJECTIVE = "energy"
GRADED = False
MAX_DRAWS_PER_EVAL = 1000
SETTINGS = {"sampling": "uniform random_genome", "repair": False,
            "max_consecutive_duplicate_draws": MAX_DRAWS_PER_EVAL}


def search(spec: ProblemSpec, fit, rng: random.Random) -> List[List[int]]:
    best, best_f = None, PENALTY_FIT
    dup = 0
    while dup < MAX_DRAWS_PER_EVAL:
        g = random_genome(spec, rng)
        n0 = fit.evals
        f = fit(g)                       # raises search_common.Exhausted at the budget
        dup = dup + 1 if fit.evals == n0 else 0
        if f < best_f:
            best, best_f = g, f
    return [best] if best is not None else []
