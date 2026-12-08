"""
Divisors for loop-bound factorization (matches DataLayoutMILP::getAllDivisors).
"""
from __future__ import annotations

import math
from typing import List, Sequence, Tuple


def get_all_divisors(loop_bound: int) -> List[int]:
    """Return sorted positive divisors of loop_bound (same logic as C++ MILP)."""
    if loop_bound <= 0:
        return []
    tmp: List[int] = []
    limit = int(math.isqrt(loop_bound))
    for i in range(1, limit + 1):
        if loop_bound % i == 0:
            tmp.append(i)
            j = loop_bound // i
            if i != j:
                tmp.append(j)
    tmp.sort()
    return tmp


def enumerate_triples(bound: int) -> List[Tuple[int, int, int]]:
    """
    All (L2, L1, L0) with L2 * L1 * L0 == bound and each factor in divisors(bound).
    Matches MILP: one divisor per level and product constraint.
    """
    divs = get_all_divisors(bound)
    div_set = set(divs)
    out: List[Tuple[int, int, int]] = []
    for a in divs:
        for b in divs:
            if bound % (a * b) != 0:
                continue
            c = bound // (a * b)
            if c in div_set:
                out.append((a, b, c))
    return out


def enumerate_quads(bound: int, max_T=None) -> List[Tuple[int, int, int, int]]:
    """Factor tuples (L2, L1, L0, L3) of a weight-free dimension (weight-stationary passes,
    P3b). L3 is appended last so indices 0..2 keep their meaning. The list starts with today's
    triples in today's order (L3 = 1), followed by the tuples with L3 > 1 (L3 <= ``max_T``;
    ``None`` = no limit), grouped by increasing L3."""
    out: List[Tuple[int, int, int, int]] = [t + (1,) for t in enumerate_triples(bound)]
    for l3 in get_all_divisors(bound):
        if l3 == 1 or (max_T is not None and l3 > max_T):
            continue
        out.extend(t + (l3,) for t in enumerate_triples(bound // l3))
    return out
