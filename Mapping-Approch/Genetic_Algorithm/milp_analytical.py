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
    mul_lat: int
    add_lat: int
    mul_energy: int
    add_energy: int


def arch_from_dram_dict(d: Dict[str, Any]) -> ArchAnalytical:
    return ArchAnalytical(
        num_row=int(d["numRow"]),
        num_col=int(d["numCol"]),
        sys_bandwidth=int(d.get("SysBandWidth", d.get("PEBandWidth", 256))),
        data_width=int(d.get("dataWidth", 16)),
        row_act=int(d.get("rowAct", 0)),
        mul_lat=int(d.get("mulLat", 0)),
        add_lat=int(d.get("addLat", 0)),
        mul_energy=int(d.get("mulEnergy", 0)),
        add_energy=int(d.get("addEnergy", 0)),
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


def compute_conv2d_analytical(
    triples: Sequence[Tuple[int, int, int]],
    arch: ArchAnalytical,
    CoeffMap: Dict[str, int]
) -> MilpAnalyticalSnapshot:
    assert len(triples) == 7
    L = [(t[2], t[1], t[0]) for t in triples]
    N, K, P, Q, C, R, S = range(7)
    l0 = [L[i][0] for i in range(7)]
    l1 = [L[i][1] for i in range(7)]
    l2 = [L[i][2] for i in range(7)]

    num_mul_col = l0[N] * l0[K] * l0[P] * l0[Q] * l0[C] * l0[R] * l0[S]
    num_col_pe = l1[N] * l1[K] * l1[P] * l1[Q] * l1[C] * l1[R] * l1[S]
    num_pe_sys = l2[N] * l2[K] * l2[P] * l2[Q] * l2[C] * l2[R] * l2[S]

    tmpnum_out_col = l0[N] * l0[P] * l0[Q] * l0[K]
    tmpnum_fil_col = l0[K] * l0[R] * l0[S] * l0[C]

    partial2 = CoeffMap['Coeff_P0'] * (l0[P] - 1) + CoeffMap['Coeff_R0'] * (l0[R] - 1)
    partial3 = CoeffMap['Coeff_Q0'] * (l0[Q] - 1) + CoeffMap['Coeff_S0'] * (l0[S] - 1)
    term2 = min(l0[P] * l0[R], partial2 * math.gcd(P, R) + 1)
    term3 = min(l0[Q] * l0[S], partial3 * math.gcd(Q, S) + 1)
    tmpnum_in_col = l0[N] * term2 * term3 * l0[C]   # Priority: need to correct

    num_red_out_col = l0[R] * l0[S] * l0[C] - 1
    red_operations = num_red_out_col * tmpnum_out_col

    num_out_pe = num_col_pe * tmpnum_out_col
    num_in_pe = num_col_pe * tmpnum_in_col
    
    crossbar_cols_used = num_col_pe

    nchan = _channels_for_pe_sys(num_pe_sys)
    ch_bw = nchan * arch.sys_bandwidth

    output_transmissions = float(num_pe_sys * num_out_pe)
    final_out_cost_var = output_transmissions * arch.data_width / float(ch_bw)

    input_loadings = float(num_pe_sys * num_in_pe)
    tmp_in_cost = input_loadings * arch.data_width / float(ch_bw)
    final_in_cost_var = tmp_in_cost + float(tmpnum_in_col * arch.row_act)

    return MilpAnalyticalSnapshot(
        num_banks=num_pe_sys,
        crossbar_rows_total=arch.num_row,
        crossbar_cols_total=arch.num_col,
        crossbar_cols_used=crossbar_cols_used,
        mul_operations=num_mul_col,
        red_operations=red_operations,
        output_transmissions=output_transmissions,
        input_loadings=input_loadings,
        tmpnum_in_col=tmpnum_in_col,
        tmpnum_fil_col=tmpnum_fil_col,
        tmpnum_out_col=tmpnum_out_col,
        num_mul_col=num_mul_col,
        num_col_pe=num_col_pe,
        num_red_out_col=num_red_out_col,
        num_out_pe=num_out_pe,
        num_in_pe=num_in_pe,
        num_channels=nchan,
        channel_bandwidth=ch_bw,
        final_out_cost_var=final_out_cost_var,
        final_in_cost_var=final_in_cost_var,
    )


def compute_gemm_analytical(
    triples: Sequence[Tuple[int, int, int]],
    arch: ArchAnalytical,
) -> MilpAnalyticalSnapshot:
    assert len(triples) == 5
    L = [(t[2], t[1], t[0]) for t in triples]
    FN, FK, FP, FQ, FR = range(5)
    l0 = [L[i][0] for i in range(5)]
    l1 = [L[i][1] for i in range(5)]
    l2 = [L[i][2] for i in range(5)]

    num_mul_col = l0[FK] * l0[FN] * l0[FP] * l0[FQ] * l0[FR]
    num_col_pe = l1[FN] * l1[FK] * l1[FP] * l1[FQ] * l1[FR]
    num_pe_sys = l2[FN] * l2[FK] * l2[FP] * l2[FQ] * l2[FR]

    tmpnum_out_col = l0[FP] * l0[FR] * l0[FN]
    tmpnum_fil_col = l0[FR] * l0[FQ] * l0[FN]
    num_red_out_col = l0[FQ] - 1
    red_operations = num_red_out_col * tmpnum_out_col
    tmpnum_in_col = l0[FQ] * l0[FP] * l0[FN]
    num_out_pe = num_col_pe * tmpnum_out_col
    num_in_pe = num_col_pe * tmpnum_in_col
    crossbar_cols_used = num_col_pe
    nchan = _channels_for_pe_sys(num_pe_sys)
    ch_bw = nchan * arch.sys_bandwidth
    output_transmissions = float(num_pe_sys * num_out_pe)
    final_out_cost_var = output_transmissions * arch.data_width / float(ch_bw)
    input_loadings = float(num_pe_sys * num_in_pe)
    tmp_in_cost = input_loadings * arch.data_width / float(ch_bw)
    final_in_cost_var = tmp_in_cost + float(tmpnum_in_col * arch.row_act)

    return MilpAnalyticalSnapshot(
        num_banks=num_pe_sys,
        crossbar_rows_total=arch.num_row,
        crossbar_cols_total=arch.num_col,
        crossbar_cols_used=crossbar_cols_used,
        mul_operations=num_mul_col,
        red_operations=red_operations,
        output_transmissions=output_transmissions,
        input_loadings=input_loadings,
        tmpnum_in_col=tmpnum_in_col,
        tmpnum_fil_col=tmpnum_fil_col,
        tmpnum_out_col=tmpnum_out_col,
        num_mul_col=num_mul_col,
        num_col_pe=num_col_pe,
        num_red_out_col=num_red_out_col,
        num_out_pe=num_out_pe,
        num_in_pe=num_in_pe,
        num_channels=nchan,
        channel_bandwidth=ch_bw,
        final_out_cost_var=final_out_cost_var,
        final_in_cost_var=final_in_cost_var,
    )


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
    mul_energy: int,
    add_energy: int,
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
        if(num_of_banks_used > 262144*16):
            return 1e18

    if mapping_framework == "ALL":
        penalty += input_loadings_energy + output_transmissions_energy

    if mapping_framework == "PIMDL":
        penalty += input_loadings_energy*1e2 + output_transmissions_energy*1e3
        if(num_of_banks_used > 262144*16):
            return 1e18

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
    if mapping_framework == "HEUR" or mapping_framework == "ALL":
        penalty += cost_mul*1e2 + cost_add/1e3
    
    if mapping_framework == "TIME":
        penalty += cost_mul*48411 + cost_add*2187
    # print(cost_mul, cost_add, input_loadings_energy, output_transmissions_energy, penalty)
    return float(penalty)

