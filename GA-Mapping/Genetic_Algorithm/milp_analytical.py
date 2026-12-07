"""
Analytical metrics matching DataLayoutMILP / printFCMILPResult (PUM branch) for a fixed mapping.

Loop levels match the MILP: LEVEL0 = inner (L0), LEVEL1 = L1, LEVEL2 = L2 from
each divisor triple (L2, L1, L0).

Conv2D formulas from addNumMulColVarConv2D, addNumColPEVarConv2D, addNumPESysVarConv2D,
addNumOutColVarConv2D, addNumFilColVarConv2D, addNumRedOutColVarConv2D, addNumRedColVarConv2D,
addNumOutPEVarConv2D, addNumInPEVarConv2D, addNumOutSysVarConv2D (PUM), addNumInSysVarConv2D.

FC formulas from the corresponding addNum*VarFC functions (note mul order K,N,P,Q,R).

Conv2D numInCol: addNumInColVarConv2D uses LUT plus GCD and optional min when
number-counting-method is 0 (pim-opt default). This module implements the
COSA branch (method == 1): term2 = P*R, term3 = Q*S at LEVEL0, so
num_in_col = N * P * R * Q * S * C at LEVEL0. For an exact match to a MILP run
with method 0, pass num_in_col_override from the solver output.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import ceil
from typing import Any, Dict, Optional, Sequence, Tuple
import math

@dataclass(frozen=True)
class ArchAnalytical:
    num_row: int
    num_col: int
    sys_bandwidth: int
    data_width: int
    row_act: int
    mul_lat: float
    add_lat: float
    mul_energy: float
    add_energy: float


def arch_from_dram_dict(d: Dict[str, Any]) -> ArchAnalytical:
    return ArchAnalytical(
        num_row=int(d["numRow"]),
        num_col=int(d["numCol"]),
        sys_bandwidth=int(d.get("SysBandWidth", d.get("PEBandWidth", 256))),
        data_width=int(d.get("dataWidth", 16)),
        row_act=int(d.get("rowAct", 0)),
        mul_lat=float(d.get("mulLat", 0)),
        add_lat=float(d.get("addLat", 0)),
        mul_energy=float(d.get("mulEnergy", 0)),
        add_energy=float(d.get("addEnergy", 0)),
    )


def arch_from_file(path: str) -> ArchAnalytical:
    import json

    with open(path, "r", encoding="utf-8") as f:
        return arch_from_dram_dict(json.load(f))


@dataclass(frozen=True)
class MilpAnalyticalSnapshot:
    """Same quantities as the FC analytical print block (PUM) in DataLayoutMILP.cpp."""

    num_banks: int
    crossbar_rows_total: int
    crossbar_cols_total: int
    crossbar_cols_used: float
    mul_operations: int
    red_operations: int
    output_transmissions: float
    input_loadings: float
    tmpnum_in_col: int
    tmpnum_fil_col: int
    tmpnum_out_col: int
    num_mul_col: int
    num_col_pe: int
    num_red_out_col: int
    num_out_pe: int
    num_in_pe: int
    num_channels: int
    channel_bandwidth: int
    final_out_cost_var: float
    final_in_cost_var: float


def _channels_for_pe_sys(num_pe_sys: int) -> int:
    return max(1, ceil(num_pe_sys / 16))


def snapshot_from_counts(c, arch) -> MilpAnalyticalSnapshot:
    """Legacy snapshot (print block / JSON fields) from ``cost_model.LayerCounts``.
    ``arch`` is a ``cost_model.Hardware`` or an ``ArchAnalytical``."""
    num_row = arch.num_row
    num_col = arch.num_col
    dw = arch.data_width
    nchan = _channels_for_pe_sys(c.n_pe)
    sysbw = getattr(arch, "sys_bandwidth", None) or getattr(arch, "ch_bw", 256)
    ch_bw = nchan * sysbw
    out_tx = float(c.n_pe * c.col_pe * c.out_col)
    in_ld = float(c.n_pe * c.col_pe * c.in_col)
    return MilpAnalyticalSnapshot(
        num_banks=c.n_pe,
        crossbar_rows_total=num_row,
        crossbar_cols_total=num_col,
        crossbar_cols_used=c.col_pe,
        mul_operations=c.n_mult,
        red_operations=c.n_red,
        output_transmissions=out_tx,
        input_loadings=in_ld,
        tmpnum_in_col=c.in_col,
        tmpnum_fil_col=c.fil_col,
        tmpnum_out_col=c.out_col,
        num_mul_col=c.n_mult,
        num_col_pe=c.col_pe,
        num_red_out_col=(c.n_red // c.out_col) if c.out_col else 0,
        num_out_pe=c.col_pe * c.out_col,
        num_in_pe=c.col_pe * c.in_col,
        num_channels=nchan,
        channel_bandwidth=int(ch_bw),
        final_out_cost_var=out_tx * dw / float(ch_bw),
        final_in_cost_var=in_ld * dw / float(ch_bw),
    )


def compute_conv2d_analytical(
    triples: Sequence[Tuple[int, int, int]],
    arch: ArchAnalytical,
    combs: Sequence[int],
    *,
    problem: Sequence[int],
    stride: Tuple[int, int],
    dilation: Tuple[int, int],
    depthwise: bool = False,
) -> MilpAnalyticalSnapshot:
    """Counts of a conv mapping (rev1: delegates to ``cost_model.layer_counts``, which
    implements the input-reuse function of Appendix A with stride and dilation).
    ``combs`` = loop-order genes for (P, Q, R, S)."""
    from .cost_model import layer_counts

    assert len(triples) == 7
    c = layer_counts("conv2d", problem, triples, combs, stride=stride, dilation=dilation,
                     data_width=arch.data_width, depthwise=depthwise)
    return snapshot_from_counts(c, arch)


def compute_gemm_analytical(
    triples: Sequence[Tuple[int, int, int]],
    arch: ArchAnalytical,
    problem: Optional[Sequence[int]] = None,
) -> MilpAnalyticalSnapshot:
    from .cost_model import layer_counts

    assert len(triples) == 5
    if problem is None:
        problem = [t[0] * t[1] * t[2] for t in triples]
    c = layer_counts("gemm", problem, triples, None, stride=(1, 1), dilation=(1, 1),
                     data_width=arch.data_width)
    return snapshot_from_counts(c, arch)


def format_analytical_block(
    snap: MilpAnalyticalSnapshot,
    input_label: str = "",
    *,
    kernel: Optional[str] = None,
    problem: Optional[Sequence[int]] = None,
    dilation: Optional[Tuple[int, int]] = None,
    stride: Optional[Tuple[int, int]] = None,
) -> str:
    lines: list[str] = [f"Input MLIR: {input_label}"]
    if (
        kernel is not None
        and problem is not None
        and dilation is not None
        and stride is not None
    ):
        lines.append(kernel)
        lines.append("Problem: " + ",".join(str(x) for x in problem))
        lines.append(
            f"DilationStride: {dilation[0]},{dilation[1]},{stride[0]},{stride[1]}"
        )
    lines.extend(
        [
            f"numBanks (numPESys): {snap.num_banks}",
            f"crossbarRows-total: {snap.crossbar_rows_total}",
            f"crossbarColumns-total: {snap.crossbar_cols_total}",
            f"crossbarColumns-used: {snap.crossbar_cols_used}",
            f"Mul Operations: {snap.mul_operations}",
            f"Red Operations: {snap.red_operations}",
            f"Output Transmissions: {snap.output_transmissions}",
            f"Input Loadings: {snap.input_loadings}",
            f"tmpnumInCol: {snap.tmpnum_in_col}",
            f"tmpnumFilCol: {snap.tmpnum_fil_col}",
            f"tmpnumOutCol: {snap.tmpnum_out_col}",
            f"tmpnumAllCol: {snap.tmpnum_in_col + snap.tmpnum_fil_col + snap.tmpnum_out_col}",
            "--------------------------------",
        ]
    )
    return "\n".join(lines) + "\n"


def pum_milp_objective(
    snap: MilpAnalyticalSnapshot,
    mul_energy: float,
    add_energy: float,
    *,
    data_width: int,
    col_mul_weight: float = 1.0,
    col_add_weight: float = 1.0,
    out_trans_weight: float = 1.0,
    in_loading_weight: float = 1.0,
    w_row_util: float = 1e5,
    w_col_util: float = 1e3,
    io_only: bool = False,
    mapping_framework: str = "ALL",
) -> float:
    """
    Weighted PUM objective matching DataLayoutMILP cost breakdown (finalOutCostVar,
    finalInCostVar with bandwidth and row activation; optional mul or red terms).

    io_only: only I/O cost vars (Conv2D obj method 0 when mul or red are commented out).
    """

    penalty = 0
    
    num_of_banks_used = snap.num_banks
    input_loadings_energy = snap.input_loadings * in_loading_weight * int(data_width)
    output_transmissions_energy = snap.output_transmissions * out_trans_weight * int(data_width)
    if mapping_framework == "ASIC":
        penalty += input_loadings_energy/1e2 + output_transmissions_energy + num_of_banks_used * 1e-3

    if mapping_framework == "PIMDL":
        penalty += input_loadings_energy*1e2 + output_transmissions_energy*1e3

    col_gap = abs(snap.crossbar_cols_used - snap.crossbar_cols_total)
    # penalty = col_gap * num_of_banks_used * w_col_util

    row_need = (
        snap.tmpnum_in_col + snap.tmpnum_fil_col + snap.tmpnum_out_col
    ) * int(data_width)
    row_cap = snap.crossbar_rows_total
    row_not_filling = abs(row_cap - row_need)
    # penalty += row_not_filling * w_row_util * 1000

    cost_mul = snap.mul_operations * num_of_banks_used * mul_energy * col_mul_weight
    cost_add = snap.red_operations * num_of_banks_used * add_energy * col_add_weight

    if mapping_framework == "ALL":
        penalty += input_loadings_energy + output_transmissions_energy + cost_mul + cost_add

    if mapping_framework == "HEUR":
        penalty += cost_mul*1e2 + cost_add/1e3
    
    if mapping_framework == "TIME":
        penalty += cost_mul*48411 + cost_add*2187
    # print(cost_mul, cost_add, input_loadings_energy, output_transmissions_energy, penalty)
    return float(penalty)

