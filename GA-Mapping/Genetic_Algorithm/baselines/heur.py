"""HEUR gap (P6c-4): the weight-parallel heuristic of HBM-PIM (OptiPIM's "HEUR" baseline) for the
layers OptiPIM ships no trace for (MobileNet-V2, EfficientNet-B0, the U-Net transposed convs).

OptiPIM's repo ships HEUR mappings only as trace files (``baseline_mappings/heuristic_{1,2}``); the
code that generated them is not in the repo or its history. The rule below was reverse-engineered
from the traces and reproduces 1471 of the 1472 shipped traces exactly (triples, loop order of every
level, coefficients; ``tests/test_baselines_c3.py`` checks all 736 simdram traces); the one miss,
``heuristic_1/hbm_baseline/309-32_banks-unet-10``, has a Bound line that does not multiply back to
the problem (its coefficients follow the rule). OptiPIM's words (its Sec. 6.4.1, 7.4): tile the
weights to the SIMD lanes and distribute the tiles "in the order of bank, column, and row".

    L2 (banks, 32), then L1 (columns, 8192 per bank row on SIM-DRAM traces): walk the FILL order;
    each dimension takes the product of its prime factors, smallest first, while it fits the room
    left at the level; the first dimension that does not fit entirely ends the level (later
    dimensions get 1 there even if room is left). Everything left is L0 (time steps / rows).
    FILL: conv heuristic_1 = N, K, P, Q, R, S (outputs, then the filter window);
          conv heuristic_2 = N, K, R, S, P, Q ("in the order of N, K, R, and S");
          GEMM (both) = N, K, Q, R. C (conv) and P (GEMM) never go spatial.
    Coefficients of every dimension: (c2, c0, c1) = (L1 L0, 1, L0) = our loop order 3.
No stride, dilation, kernel or capacity dependence. Depthwise layers ([N, C, P, Q, 1, R, S]: the
channels sit in the K slot) and our transposed-conv form (1x1 conv with 4K outputs) are read by the
same rule with no choice to make. The mapping is written as an OptiPIM trace and goes through the
same import path as the shipped traces (``import_optipim.trace_to_result`` -> ``score``).
"""
from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

from ..ga_optimizer import prime_factors

BANKS = 32
COLS = 8192                     # simdram_baseline traces: numCol of a bank row (dram.json)
CONV = ["N", "K", "P", "Q", "C", "R", "S"]
GEMM = ["N", "K", "P", "Q", "R"]
FILL = {("conv2d", "heuristic_1"): ["N", "K", "P", "Q", "R", "S"],
        ("conv2d", "heuristic_2"): ["N", "K", "R", "S", "P", "Q"],
        ("gemm", "heuristic_1"): ["N", "K", "Q", "R"],
        ("gemm", "heuristic_2"): ["N", "K", "Q", "R"]}


def greedy(bound: int, room: int) -> int:
    """Product of the prime factors of ``bound`` (ascending, with repeats) while it stays <= room."""
    f = 1
    for p in prime_factors(bound) if bound > 1 else []:
        if f * p > room:
            break
        f *= p
    return f


def rule(problem: Sequence[int], kernel: str, variant: str, cols: int = COLS, banks: int = BANKS
         ) -> Tuple[List[Tuple[int, int, int]], Dict[int, List[str]]]:
    """(triples (L2, L1, L0) in dimension order, loop order per level {2, 1, 0})."""
    dims = CONV if kernel == "conv2d" else GEMM
    rem = dict(zip(dims, (int(b) for b in problem)))
    lv, order = {}, {}
    for level, cap in ((2, banks), (1, cols)):
        used, fac, seq = 1, {d: 1 for d in dims}, []
        for d in FILL[(kernel, variant)]:
            f = greedy(rem[d], cap // used)
            fac[d] = f
            used *= f
            rem[d] //= f
            seq.append(d)
            if rem[d] != 1:
                break
        lv[level], order[level] = fac, seq + [d for d in dims if d not in seq]
    lv[0], order[0] = dict(rem), list(dims)
    return [(lv[2][d], lv[1][d], lv[0][d]) for d in dims], order


def trace_text(problem: Sequence[int], kernel: str, variant: str, stride=(1, 1), dilation=(1, 1),
               cols: int = COLS) -> str:
    """The rule's mapping as an OptiPIM trace file (groups written L2, L0, L1; GEMM K as "H")."""
    dims = CONV if kernel == "conv2d" else GEMM
    tri, order = rule(problem, kernel, variant, cols)
    t = dict(zip(dims, tri))
    name = (lambda d: "H" if (kernel != "conv2d" and d == "K") else d)
    loop, bound = [], []
    for level, idx in ((2, 0), (0, 2), (1, 1)):
        for d in order[level]:
            loop.append(name(d))
            bound.append(t[d][idx])
    tag = ["P"] * len(dims) + ["T"] * len(dims) + ["P"] * len(dims)
    lines = [kernel if kernel == "conv2d" else "gemm",
             "Problem: " + ",".join(str(int(b)) for b in problem),
             f"DilationStride: {dilation[0]},{dilation[1]},{stride[0]},{stride[1]}",
             "Loop: " + ",".join(loop), "Bound: " + ",".join(map(str, bound)), "Tag: " + ",".join(tag),
             "StartBankRow: 0,0"]
    for d in dims:
        l2, l1, l0 = t[d]
        lines.append(f"Coeff_{name(d)}2,{name(d)}0,{name(d)}1: {l1 * l0},1,{l0}")
    return "\n".join(lines + ["end"]) + "\n"
