"""Our genome -> descriptor for the C5 Ramulator check (session C5, P7b, task C5-2).

The descriptor is OptiPIM's PimTrace kernel block (conv2d / gemm), read by OptiPIM's layout code
inside the simulator, plus the keys added by the C5 overlay (tools/ramulator/overlay):

  Loop / Bound / Tag : four blocks of the layer's dimensions, outermost first
                       [P] PE block, bound 1 (the simulator enumerates PE 0; all PEs run in lockstep)
                       [T] passes L3 (P3b)            -- temporal
                       [T] in-column steps L0         -- temporal
                       [P] columns of the PE L1       -- spatial
  Stride_<D>         : index stride of each of D's four occurrences, from the genome's loop order
                       (coefficients.comb_vectors on the layout triple (L2*L3, L1, L0)); pass t of
                       PE p uses layout index t*L2 + p, so the L3 stride is L2 times the L2 stride
  PEs                : physical PEs of the layer (prod L2), placed over channels and banks by the
                       simulator's PimWeave code generator
  Depthwise          : 1 for depthwise convolutions (input channel = output channel)
  DilationStride     : d_h, d_w, s_h, s_w (OptiPIM pairs R with P and S with Q; we write the h values
                       first so R/P use the h stride and dilation, as cost_model.layer_counts does)

GEMM: our [N, K=1, P, Q, R] is OptiPIM's (N, H, P, Q, R); Inputs2 (N,H,Q,R) is the weight tensor.
"""
from __future__ import annotations

import math
import os
import sys
from typing import List, Sequence

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from Genetic_Algorithm import ga_optimizer as gao  # noqa: E402
from Genetic_Algorithm.coefficients import comb_vectors  # noqa: E402

CONV_NAMES = ["N", "K", "P", "Q", "C", "R", "S"]
GEMM_NAMES = ["N", "H", "P", "Q", "R"]   # OptiPIM's gemm names; our K is its H


def layout_factors(spec: "gao.ProblemSpec", genome: Sequence[int]):
    """[(L2, L1, L0, L3)] per dimension and the comb index per dimension."""
    triples, combs = gao.decode_genome(spec, genome)
    quads = [tuple(t) if len(t) == 4 else (t[0], t[1], t[2], 1) for t in triples]
    if spec.kernel == "conv2d":
        cP, cQ, cR, cS = combs          # genome order P, Q, R, S
        per_dim = [3, 3, cP, cQ, 3, cR, cS]
    else:
        per_dim = [3] * len(quads)
    return quads, per_dim


def occurrence_strides(L2: int, L1: int, L0: int, L3: int, comb: int) -> List[int]:
    """Strides of the occurrences [PE (L2), pass (L3), step (L0), column (L1)]."""
    s0, s1, s2 = comb_vectors(L2 * L3, L1, L0)[comb]     # (level0, level1, level2)
    return [s2, L2 * s2, s0, s1]


def descriptor(spec: "gao.ProblemSpec", genome: Sequence[int]) -> str:
    """Descriptor text (one kernel block, ends with 'end')."""
    if spec.operands_are_activations:
        raise NotImplementedError("attention GEMMs (both operands activations) are not in the C5 pilot")
    quads, combs = layout_factors(spec, genome)
    names = CONV_NAMES if spec.kernel == "conv2d" else GEMM_NAMES
    n = len(names)
    loop = names * 4
    bound = [1] * n + [q[3] for q in quads] + [q[2] for q in quads] + [q[1] for q in quads]
    tag = ["P"] * n + ["T"] * (2 * n) + ["P"] * n
    lines = ["conv2d" if spec.kernel == "conv2d" else "gemm",
             "Problem: " + ",".join(str(int(x)) for x in spec.problem)]
    if spec.kernel == "conv2d":
        (sh, sw), (dh, dw) = spec.stride, spec.dilation
        lines.append(f"DilationStride: {int(dh)},{int(dw)},{int(sh)},{int(sw)}")
    lines += ["Loop: " + ",".join(loop),
              "Bound: " + ",".join(str(int(b)) for b in bound),
              "Tag: " + ",".join(tag),
              "StartBankRow: 0,0"]
    for name, (L2, L1, L0, L3), c in zip(names, quads, combs):
        lines.append(f"Stride_{name}: " + ",".join(str(int(s)) for s in occurrence_strides(L2, L1, L0, L3, c)))
    lines.append(f"PEs: {math.prod(q[0] for q in quads)}")
    if spec.kernel == "conv2d" and spec.depthwise:
        lines.append("Depthwise: 1")
    lines.append("end")
    return "\n".join(lines) + "\n"


def expected_counts(spec: "gao.ProblemSpec", genome: Sequence[int]) -> dict:
    """What the mapping implies, from the analytical model (for the hand check of C5-2)."""
    c = gao.spec_counts(spec, genome)
    return {"n_pe": c.n_pe, "col_pe": c.col_pe, "in_col": c.in_col, "fil_col": c.fil_col,
            "out_col": c.out_col, "n_mult": c.n_mult, "n_red": c.n_red, "passes": c.passes,
            "steps": c.n_mult * c.passes}
