"""
Build SimDRAM-compatible kernel text (SIM layout: level 0/1 swap in bounds and coeffs).
Matches traceOutputSIMConv2D / traceOutputSIMFC in DataLayoutMILP.cpp.
"""
from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

from .coefficients import conv2d_coeff_triples, gemm_coeff_triples


def build_conv2d_trace(
    problem: Sequence[int],
    dilation: Tuple[int, int],
    stride: Tuple[int, int],
    triples: Sequence[Tuple[int, int, int]],
    comb_prqs: Tuple[int, int, int, int],
) -> str:
    """
    problem: [N,K,P,Q,C,R,S]
    triples: same order, each (L2,L1,L0) with product = bound
    comb_prqs: comb indices for P,R,Q,S
    """
    assert len(problem) == 7 and len(triples) == 7
    lines: List[str] = []
    lines.append("conv2d")
    lines.append("Problem: " + ",".join(str(x) for x in problem))
    lines.append(
        "DilationStride: "
        + f"{dilation[0]},{dilation[1]},{stride[0]},{stride[1]}"
    )
    lines.append(
        "Loop: N,K,P,Q,C,R,S,N,K,P,Q,C,R,S,N,K,P,Q,C,R,S"
    )
    # Bound: level2 all dims, then level0, then level1 (SIM swap)
    bound_parts: List[str] = []
    for lv in (0, 1, 2):  # indices into triple: L2,L0,L1 for file order
        for d in range(7):
            L2, L1, L0 = triples[d]
            val = (L2, L0, L1)[lv]
            bound_parts.append(str(val))
    lines.append("Bound: " + ",".join(bound_parts))
    lines.append("Tag: P,P,P,P,P,P,P,T,T,T,T,T,T,T,P,P,P,P,P,P,P")
    lines.append("StartBankRow: 0,0")
    cnames = ["N", "K", "P", "Q", "C", "R", "S"]
    for name, trip in zip(cnames, conv2d_coeff_triples(triples, comb_prqs)):
        lines.append(
            f"Coeff_{name}2,{name}0,{name}1: {trip[0]},{trip[1]},{trip[2]}"
        )
    lines.append("end")
    return "\n".join(lines) + "\n"


def build_gemm_trace(
    problem: Sequence[int],
    triples: Sequence[Tuple[int, int, int]],
) -> str:
    """problem: [N,K,P,Q,R] as FC bounds; triples same order."""
    assert len(problem) == 5 and len(triples) == 5
    lines: List[str] = []
    lines.append("gemm")
    lines.append("Problem: " + ",".join(str(x) for x in problem))
    lines.append("DilationStride: 1,1,1,1")
    lines.append("Loops: N,K,P,Q,R,N,K,P,Q,R,N,K,P,Q,R")
    bound_parts: List[str] = []
    for lv in (0, 1, 2):
        for d in range(5):
            L2, L1, L0 = triples[d]
            val = (L2, L0, L1)[lv]
            bound_parts.append(str(val))
    lines.append("Bound: " + ",".join(bound_parts))
    lines.append("Tag: P,P,P,P,P,T,T,T,T,T,P,P,P,P,P")
    lines.append("StartBankRow: 0,0")
    cnames = ["N", "K", "P", "Q", "R"]
    for name, trip in zip(cnames, gemm_coeff_triples(triples)):
        lines.append(
            f"Coeff_{name}2,{name}0,{name}1: {trip[0]},{trip[1]},{trip[2]}"
        )
    lines.append("end")
    return "\n".join(lines) + "\n"


def parse_trace_to_layout_inputs(
    trace_text: str,
) -> Tuple[str, List[str], List[str], List[int], Dict[str, int]]:
    """
    Parse our trace format into kernel, loops, ptags, dims (for layout_metrics),
    and CoeffMap (MILP-style keys: Coeff_N2, Coeff_N0, Coeff_N1, ... from coeff lines).
    """
    kernel = ""
    loops: List[str] = []
    ptags: List[str] = []
    dims: List[int] = []
    coeff_map: Dict[str, int] = {}
    for raw in trace_text.splitlines():
        line = raw.strip()
        if not line or line == "end":
            continue
        if line in ("conv2d", "gemm"):
            kernel = line
            continue
        if "Coeff" in line and ":" in line:
            header, rest = line.split(":", 1)
            header = header.strip()
            rest = rest.strip()
            if header.startswith("Coeff_"):
                fragments = [f.strip() for f in header.split(",") if f.strip()]
                try:
                    vals = [int(x.strip()) for x in rest.split(",") if x.strip()]
                except ValueError:
                    pass
                else:
                    if len(fragments) == 3 and len(vals) == 3:
                        for frag, v in zip(fragments, vals):
                            key = frag if frag.startswith("Coeff_") else f"Coeff_{frag}"
                            coeff_map[key] = v
            continue
        parts = line.split(None, 1)
        if len(parts) < 2:
            continue
        key, rest = parts[0], parts[1].strip()
        if "Problem" in key or "DilationStride" in key:
            continue
        if key.startswith("Loop"):
            loops = [x.strip() for x in rest.split(",") if x.strip()]
        if "Bound" in key:
            dims = [int(x) for x in rest.split(",") if x.strip()]
        if "Tag" in key:
            ptags = [x.strip()[0] for x in rest.split(",") if x.strip()]
    return kernel, loops, ptags, dims, coeff_map
