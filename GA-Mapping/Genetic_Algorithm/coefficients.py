"""
Transformation coefficient 'combs' matching DataLayoutMILP::getCoeffVar inner combs.
tmpA = L2, tmpB = L1, tmpJ = L0 (loopLevelIdx: LEVEL2=2, LEVEL1=1, LEVEL0=0).
combs[f][i] is indexed by loopLevelIdx (LEVEL0=0, LEVEL1=1, LEVEL2=2).
SIM trace order N2,N0,N1 uses getCoeffVar(LEVEL2), getCoeffVar(LEVEL0), getCoeffVar(LEVEL1)
=> combs[f][2], combs[f][0], combs[f][1].
"""
from __future__ import annotations

from typing import List, Sequence, Tuple

def comb_vectors(L2: int, L1: int, L0: int) -> List[Tuple[int, int, int]]:
    """Six combs; each is (LEVEL0, LEVEL1, LEVEL2) per MILP push order."""
    a, b, j = L2, L1, L0
    return [
        (a * b, a, 1),  # comb 0
        (a, a * j, 1),  # comb 1
        (1, a * j, j),  # comb 2
        (1, j, b * j),  # comb 3
        (a * b, 1, b),  # comb 4
        (b, 1, b * j),  # comb 5
    ]


def sim_coeff_triple(L2: int, L1: int, L0: int, comb_index: int) -> Tuple[int, int, int]:
    """
    Return (Coeff_*2, Coeff_*0, Coeff_*1) integers for one dimension.
    """
    combs = comb_vectors(L2, L1, L0)
    c0, c1, c2 = combs[comb_index]
    # combs[k] stores (level0, level1, level2)
    return (c2, c0, c1)  # level2, level0, level1


def conv2d_coeff_triples(
    triples: Sequence[Tuple[int, int, int]],
    comb_prqs: Tuple[int, int, int, int],
) -> List[Tuple[int, int, int]]:
    """
    triples order: N,K,P,Q,C,R,S — each (L2,L1,L0).
    comb_prqs: comb indices for P,R,Q,S (each 0..5). N,K,C use comb 3.
    Returns SIM (level2, level0, level1) integer triples in dimension order.
    """
    names = ["N", "K", "P", "Q", "C", "R", "S"]
    comb_nkc = (3, 3, comb_prqs[0], comb_prqs[1], 3, comb_prqs[2], comb_prqs[3])
    out: List[Tuple[int, int, int]] = []
    for i, _name in enumerate(names):
        L2, L1, L0 = triples[i]
        out.append(sim_coeff_triple(L2, L1, L0, comb_nkc[i]))
    return out


def gemm_coeff_triples(
    triples: Sequence[Tuple[int, int, int]],
) -> List[Tuple[int, int, int]]:
    """FC/gemm: MILP fixes comb 3 for all dimensions."""
    out: List[Tuple[int, int, int]] = []
    for L2, L1, L0 in triples:
        out.append(sim_coeff_triple(L2, L1, L0, 3))
    return out
