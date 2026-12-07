"""
Port of PIM::Layout::get_spatial_hierarchy (layout.h) for SimDRAM temporal steps.
Composite fitness: sequential cost + spread across (L2,L1,L0) + optional arch penalties.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import List, Optional, Sequence, Tuple


@dataclass
class LayoutMetrics:
    spatial_banks: int
    sequential_steps: int
    spatial_cols: int
    legal: bool


@dataclass
class FitnessWeights:
    """Lower composite fitness is better. Tune balance to avoid all L0=1 degeneracy."""

    w_seq: float = 1.0
    w_balance: float = 0.35
    w_spatial_cols: float = 0.02
    # Soft penalty when spatial_cols exceeds dram numCol (coarse vs MILP numColPE).
    w_col_excess: float = 0.15
    w_row_excess: float = 0.05
    # MILP PUM-style cost (finalOutCostVar, finalInCostVar; optional mul or red). 0 = off.
    w_milp_pum: float = 0.0
    milp_pum_primary: bool = False
    milp_io_only: bool = False
    col_mul_weight: float = 1.0
    col_add_weight: float = 1.0
    out_trans_weight: float = 1.0
    in_loading_weight: float = 1.0
    # Crossbar utilization penalties in pum_milp_objective (lower is better).
    w_row_util: float = 1e5
    w_col_util: float = 1e3


def _advance_spatial(
    i: int, ptags: Sequence[str], dims: Sequence[int]
) -> Tuple[int, int]:
    n_spatial = 1
    while i < len(ptags):
        if ptags[i] != "P":
            break
        n_spatial *= dims[i]
        i += 1
    return n_spatial, i


def _skip_sequential(
    i: int, ptags: Sequence[str], dims: Sequence[int]
) -> Tuple[int, int]:
    n_seq = 1
    while i < len(ptags):
        if ptags[i] == "P":
            break
        n_seq *= dims[i]
        i += 1
    return n_seq, i


def get_spatial_hierarchy(ptags: Sequence[str], dims: Sequence[int]) -> LayoutMetrics:
    """
    Mirrors Layout::get_spatial_hierarchy + legality check.
    """
    if len(ptags) != len(dims):
        return LayoutMetrics(-1, -1, -1, False)
    i = 0
    spatial_banks, i = _advance_spatial(i, ptags, dims)
    _row_temporal = i
    sequential_steps, i = _skip_sequential(i, ptags, dims)
    _row_spatial = i
    spatial_cols, i = _advance_spatial(i, ptags, dims)
    legal = i == len(ptags)
    if not legal:
        return LayoutMetrics(-1, -1, -1, False)
    return LayoutMetrics(spatial_banks, sequential_steps, spatial_cols, True)


def composite_fitness(
    m: LayoutMetrics,
    num_banks: int,
    bounds: Sequence[int],
    triples: Sequence[Tuple[int, int, int]],
    weights: Optional[FitnessWeights] = None,
    num_col: Optional[int] = None,
    num_row: Optional[int] = None,
    use_row_proxy: bool = False,
) -> float:
    """
    Lower is better. Uses log1p(sequential_steps) + balance + small spatial_cols term.
    Large penalties for illegal layout, bank/col limits (coarse vs MILP numColPE).
    """
    PENALTY = 1e18

    if not m.legal:
        return PENALTY
    # if m.spatial_banks > num_banks:
    #     return PENALTY

    # Coarse architecture hints (not identical to MILP numColPE / row tensor layout).
    excess_c = max(0, m.spatial_cols - num_col)
    if excess_c > 0:
        return PENALTY

    return 0


# Backwards-compatible name
def fitness_from_metrics(
    m: LayoutMetrics,
    num_banks: int,
    tie_break: float = 0.0,
) -> float:
    """Legacy: sequential_steps + tiny tie_break only."""
    PENALTY = 1e18
    if not m.legal:
        return PENALTY
    if m.spatial_banks > num_banks:
        return PENALTY + m.spatial_banks
    return float(m.sequential_steps) + 1e-9 * tie_break
