"""CIMWise baseline (P6c-1): the two-stage (nested) simulated annealing of Mai, Wang et al.,
"CIMWise: An IREE-based End-to-End AI Compiler with Auto-Tuning for CIM Processors", ICCAD'25
(``Baseline-Papers/CIMWise/``, Sec. III-B/III-D; no code is published), on our genome and cost
model.

What CIMWise searches, and where it sits in our genome (no passes: CIMWise has no
weight-stationary passes, D27):
* Method space [Chin, Chout, duplicate level, ping-pong mode] (Eq. 1) = how the layer is spread
  over the arrays. Chin / Chout parallelism = the L2 factors of C and K; weight duplication
  (the same weights on several banks, each on other inputs) = the L2 factors of N, P, Q (and of
  R, S, which split the filter taps over arrays). So the **outer** SA state is the L2 factor of
  every dimension. Ping-pong mode overlaps the weight load of the next weight tile with the
  computation of the current one (Eq. 6). In our space every layer's weights are resident on
  the chip during the layer (one weight tile, N = 1 in Eq. 6), so ping-pong changes nothing and
  is not a gene; the layer's weight load is paid before the layer (D27).
* Scheduling space (tile execution order) = our loop-order genes (the order of the L2/L1/L0
  levels of P, Q, R, S). Buffer allocation (B_in + B_out = N SRAM banks, Eq. 2) = how a column
  is split between inputs, weights and outputs, set by the L0 factors (the rest of each
  dimension goes to L1, the columns). So the **inner** SA moves change one loop-order gene or
  move one prime factor between L1 and L0 of one dimension; they alternate, as in the paper
  ("neighborhood moves alternate between small random perturbations of the tile permutation and
  tweaks to the buffer allocation"). GEMM has no order genes: every inner move is an L1/L0 move.
* Outer move: one prime factor of one dimension moves into L2 (from L1 or L0) or out of L2 (to L1
  or L0), then one inner SA run from the current inner state (one inner run per outer move).
* Cost: energy (CIMWise has an energy-best mode, D23). Its cost model counts E_DRAM x DRAM
  accesses, the weights included, and it loads each layer's weights before the layer, so the
  cost is our energy per inference + the layer's weight load (objective ``energy_reload``), as our
  graded penalized fitness; SA works on its logarithm, so acceptance depends on relative, not
  absolute, differences.

Not stated in the paper, chosen here and recorded in ``SETTINGS``: initial state = a repaired
uniform random genome (as our Random baseline); T0 = the standard deviation of the log cost of
the first 50 outer neighbours of the initial state; geometric cooling alpha = 0.95 per
temperature level down to T0 * 1e-3, the number of outer moves per level sized so the schedule
spans the evaluation budget; the search stops when it is frozen (a whole level at T0 * 1e-3
without a better mapping, the usual SA stop rule) or at the budget; inner temperature = outer
temperature; inner run length 20 moves. Budget (D22): every distinct evaluation, inner and
outer, counts; the search also stops at the budget (``search_common.Exhausted``) or after
``MAX_CALLS_PER_EVAL`` x budget fitness calls (the space of a small layer is exhausted).
"""
from __future__ import annotations

import math
import random
import statistics
from typing import List, Optional, Sequence

from ..ga_optimizer import PENALTY_FIT, ProblemSpec, prime_factors, random_genome, repair

NAME = "CIMWise"
OBJECTIVE = "energy_reload"
GRADED = True
INNER_MOVES = 20
T0_SAMPLES = 50
ALPHA = 0.95
T_END_FRACTION = 1e-3
MAX_CALLS_PER_EVAL = 20
SETTINGS = {"algorithm": "nested simulated annealing (outer: L2 factors; inner: loop orders, L1/L0)",
            "inner_moves_per_outer_move": INNER_MOVES, "t0": f"std of log cost of the first {T0_SAMPLES} outer moves",
            "cooling": f"geometric alpha={ALPHA} per level to {T_END_FRACTION:g} T0, levels spread over the budget; stop when frozen (one level at the final temperature without improvement)",
            "inner_temperature": "= outer temperature", "initial": "repaired uniform random genome",
            "ping_pong": "inert (one weight tile per layer)", "passes": False,
            "max_calls_per_eval": MAX_CALLS_PER_EVAL}


def _cost(f: float) -> float:
    return math.log(max(f, 1e-30))


def _move_prime(spec: ProblemSpec, g: List[int], d: int, src: int, dst: int, rng: random.Random) -> bool:
    """Move one random prime factor of level ``src`` of dimension ``d`` to level ``dst``
    (0 = L2, 1 = L1, 2 = L0)."""
    t = list(spec.triple_choices[d][g[d]])
    if t[src] <= 1:
        return False
    p = rng.choice(prime_factors(t[src]))
    t[src] //= p
    t[dst] *= p
    j = spec.triple_index[d].get(tuple(t))
    if j is None:
        return False
    g[d] = j
    return True


def outer_move(spec: ProblemSpec, g: Sequence[int], rng: random.Random) -> Optional[List[int]]:
    """A neighbour in the method space: one prime factor into or out of L2."""
    dims = [i for i, b in enumerate(spec.problem) if b > 1]
    if not dims:
        return None
    for _ in range(8):
        h = list(g)
        d = rng.choice(dims)
        t = spec.triple_choices[d][h[d]]
        into = rng.random() < 0.5 if t[0] > 1 and (t[1] > 1 or t[2] > 1) else t[0] == 1
        if into:
            src = rng.choice([lv for lv in (1, 2) if t[lv] > 1])
            ok = _move_prime(spec, h, d, src, 0, rng)
        else:
            ok = _move_prime(spec, h, d, 0, rng.choice((1, 2)), rng)
        if ok:
            return h
    return None


def inner_move(spec: ProblemSpec, g: Sequence[int], k: int, rng: random.Random) -> Optional[List[int]]:
    """Move ``k`` of an inner run: even k (conv) = one loop-order gene changes (tile order); odd
    k, or any k for GEMM = one prime factor moves between L1 and L0 (buffer split)."""
    n = len(spec.problem)
    h = list(g)
    if spec.n_order_genes and k % 2 == 0:
        i = n + rng.randrange(spec.n_order_genes)
        h[i] = rng.choice([c for c in range(6) if c != h[i]])
        return h
    dims = [i for i in range(n) if spec.triple_choices[i][h[i]][1] > 1 or spec.triple_choices[i][h[i]][2] > 1]
    if not dims:
        return None
    d = rng.choice(dims)
    t = spec.triple_choices[d][h[d]]
    src = rng.choice([lv for lv in (1, 2) if t[lv] > 1])
    return h if _move_prime(spec, h, d, src, 3 - src, rng) else None


def _accept(dc: float, temp: float, rng: random.Random) -> bool:
    return dc <= 0 or (temp > 0 and rng.random() < math.exp(-dc / temp))


def search(spec: ProblemSpec, fit, rng: random.Random) -> List[List[int]]:
    budget = getattr(fit, "budget", 10 ** 6)
    max_calls = MAX_CALLS_PER_EVAL * budget
    cur = random_genome(spec, rng)
    repair(spec, cur, rng)
    c_cur = _cost(fit(cur))
    best, c_best = list(cur), c_cur
    # T0 from the first outer moves (evaluated directly, no inner run)
    samples = []
    for _ in range(T0_SAMPLES):
        h = outer_move(spec, cur, rng)
        if h is None:
            break
        f = fit(h)
        if f < PENALTY_FIT:
            samples.append(_cost(f))
            if _cost(f) < c_best:
                best, c_best = h, _cost(f)
    t0 = statistics.pstdev(samples) if len(samples) >= 2 else 1.0
    t0 = t0 if t0 > 0 else 1.0
    t_end = t0 * T_END_FRACTION
    levels = math.ceil(math.log(T_END_FRACTION) / math.log(ALPHA))
    per_level = max(1, budget // ((INNER_MOVES + 1) * levels))
    temp, moves_at_level, c_level = t0, 0, c_best
    while fit.calls < max_calls:
        cand = outer_move(spec, cur, rng)
        if cand is None:
            break
        # one inner run from the candidate's method
        x, c_x = cand, _cost(fit(cand))
        y, c_y = list(x), c_x
        for k in range(INNER_MOVES):
            h = inner_move(spec, x, k, rng)
            if h is None:
                continue
            c_h = _cost(fit(h))
            if _accept(c_h - c_x, temp, rng):
                x, c_x = h, c_h
                if c_x < c_y:
                    y, c_y = list(x), c_x
        if c_y < c_best:
            best, c_best = list(y), c_y
        if _accept(c_y - c_cur, temp, rng):
            cur, c_cur = y, c_y
        moves_at_level += 1
        if moves_at_level >= per_level:
            moves_at_level = 0
            if temp <= t_end and c_best >= c_level:
                break                  # frozen: a whole level at the final temperature, no improvement
            c_level = c_best
            temp = max(t_end, temp * ALPHA)
    return [best]
