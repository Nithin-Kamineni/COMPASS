"""Timeloop mapper baseline (P6a-8): Timeloop's ``random_pruned`` search (Parashar et al.,
ISPASS'19, Sec. V-E; code github.com/NVlabs/timeloop, ``src/search/random-pruned.cpp`` and
``src/applications/mapper/mapper-thread.cpp``, read 2026-12-08), on our genome and cost model.

What Timeloop does, and how it maps onto our genome:
* IndexFactorization (IF): a uniformly random factorization of every loop bound over the levels
  = one random choice per factor-tuple gene (L3 passes included, passes spec).
* Pruning (``uber.cpp`` ``InitPruned``): loops whose factor is 1 at a level are removed before
  permutations are drawn, so permutations that differ only in where unit-factor loops sit are
  one mapping. Ours: the loop-order gene of P, Q, R, S sets the coefficients of the dimension's
  three levels (``coefficients.comb_vectors``); two orders whose coefficients differ only on
  levels with factor 1 give the same layout and are one choice here.
* LoopPermutation (LP): per IF, ``max_permutations_per_if_visit`` (default 16, capped at the
  pruned LP size) random permutations drawn from the pruned space; then a new random IF.
* Invalid mappings are rejected (no repair). On an evaluation failure Timeloop abandons the IF.
* Termination per thread: ``victory_condition`` (default 500) valid mappings since the last
  improvement of the thread's best (improvement = more than 0.1% better, equal = not better), or
  ``timeout`` (default 1000) invalid mappings in a row since the last valid one.
* Objective: energy (Timeloop's ``optimization_metrics`` accepts energy, D23).
* Threads: Timeloop runs one search per hardware thread and keeps the best. Here threads run one
  after another, each with its own counters, until the equal evaluation budget (D22) is used:
  as many threads as the budget pays for (our choice; Timeloop's thread count is the machine's).
  A thread that adds no new distinct evaluation ends the search (the space is exhausted).
"""
from __future__ import annotations

import random
from typing import Dict, List, Sequence, Tuple

from ..coefficients import comb_vectors
from ..ga_optimizer import PENALTY_FIT, ProblemSpec

NAME = "Timeloop mapper"
OBJECTIVE = "energy"
GRADED = False
VICTORY_CONDITION = 500          # timeloop mapper.cpp: victory_condition_ = 500
TIMEOUT = 1000                   # timeloop mapper.cpp: timeout_ = 1000
MAX_PERMUTATIONS_PER_IF = 16     # timeloop random-pruned.cpp: max_permutations_per_if_visit 16
IMPROVEMENT_TOL = 1e-3           # timeloop UpdateIfBetter: 0.001 relative tolerance
SETTINGS = {"algorithm": "random_pruned", "victory_condition": VICTORY_CONDITION,
            "timeout": TIMEOUT, "max_permutations_per_if_visit": MAX_PERMUTATIONS_PER_IF,
            "improvement_tolerance": IMPROVEMENT_TOL, "threads": "sequential until the budget"}

ORDER_DIMS = (2, 3, 5, 6)        # genome order genes act on P, Q, R, S (conv)


def _layout(t: Sequence[int]) -> Tuple[int, int, int]:
    """(L2 x L3, L1, L0): the data layout of a factor tuple (cost_model: L3 slices L2)."""
    return (t[0] * (t[3] if len(t) == 4 else 1), t[1], t[2])


def pruned_orders(t: Sequence[int]) -> List[int]:
    """Loop-order genes (0..5) of one dimension with distinct layouts once the coefficients of
    unit-factor levels are ignored; the first order of each class represents it."""
    l2, l1, l0 = _layout(t)
    seen: Dict[Tuple[int, ...], int] = {}
    for comb, (c0, c1, c2) in enumerate(comb_vectors(l2, l1, l0)):
        key = (c0 if l0 > 1 else 0, c1 if l1 > 1 else 0, c2 if l2 > 1 else 0)
        seen.setdefault(key, comb)
    return sorted(seen.values())


def random_if(spec: ProblemSpec, rng: random.Random) -> List[int]:
    return [rng.randrange(len(opts)) for opts in spec.triple_choices]


def search(spec: ProblemSpec, fit, rng: random.Random, victory: int = VICTORY_CONDITION,
           one_thread: bool = False) -> List[List[int]]:
    """``victory`` and ``one_thread`` let a caller use another tool's Timeloop settings (TriCIM's
    mapper.yaml: victory_condition 100, one search of search_size mappings)."""
    best_all, best_all_f = None, PENALTY_FIT
    while True:
        evals0 = fit.evals
        best, best_f = None, PENALTY_FIT           # thread-local best
        since_best = invalid = 0
        done = False
        while not done:
            ifg = random_if(spec, rng)
            if spec.n_order_genes:
                classes = [pruned_orders(spec.triple_choices[d][ifg[d]]) for d in ORDER_DIMS]
                size = 1
                for c in classes:
                    size *= len(c)
                perms = [[rng.choice(c) for c in classes]
                         for _ in range(min(MAX_PERMUTATIONS_PER_IF, size))]
            else:
                perms = [[]]
            for lp in perms:
                g = ifg + lp
                f = fit(g)                     # raises search_common.Exhausted at the budget
                if f >= PENALTY_FIT:           # invalid: abandon this IF
                    invalid += 1
                    if invalid >= TIMEOUT:
                        done = True
                    break
                invalid = 0
                if f < best_f * (1.0 - IMPROVEMENT_TOL) or best is None:
                    best, best_f, since_best = g, f, 0
                else:
                    since_best += 1
                    if since_best >= victory:
                        done = True
                        break
        if best is not None and best_f < best_all_f:
            best_all, best_all_f = best, best_f
        if fit.evals == evals0 or one_thread:  # nothing new (space exhausted), or one search only
            break
    return [best_all] if best_all is not None else []

