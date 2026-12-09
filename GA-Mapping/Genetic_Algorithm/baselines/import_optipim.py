"""Import OptiPIM mappings (logs written by ``optipim_run``) into our genome.

Pipeline:  OptiPIM stdout  ->  OptiPIMResult  ->  (bank level only) subarray
conversion  ->  our genome  ->  scored by our model.

Bank -> subarray conversion rule (stated in Baseline-Papers/OptiPIM/GUIDE.md):
  1. Columns. A bank-level PU uses numColPE = prod(L1) columns of an 8192-column
     bank row. Our PE is a 256-column mat. Every L1 factor is split
     L1_d = a_d * b_d with prod(a_d) <= 256 (the most columns that fit, ties
     broken by the first split found in dimension order N,K,P,Q,C,R,S); b_d moves
     to level 2. All mats of one subarray row execute in lockstep (D19), so this
     split moves no data: one bank-level PU becomes prod(b_d) PEs.
  2. Rows. A bank-level column holds H = (in + fil + out) * dataWidth rows, up to
     8192. Bit-serial compute needs both operands and the accumulator of every
     multiply in one subarray (R_s usable rows). If H > R_s the column is spread
     over v = ceil(H / R_s) vertically stacked subarrays (capacity used = compute
     PEs * v) and the computation pulls operands in by inter-subarray row copies
     (``transfer_schedule``): the compute subarray keeps the values with the most
     uses (2 value slots stay free as copy buffers); every use of any other value
     copies its dataWidth rows in, and every update of a non-resident output
     copies it in and back. Values are placed in the stacked subarrays by
     decreasing use, so the most used ones are the fewest hops away. Each row copy
     moves one full row of the PE (all columns, lockstep) and costs the published
     LISA energy/latency for its hop distance (dram.json ``LISA_copy``).
     The old "each overflow row copied once" count is kept as a lower bound
     (``e_intra_once``).
  Subarray-level runs need no conversion (their PU is our PE).

Comb (indexing) order: OptiPIM prints Conv2D_P, Conv2D_R, Conv2D_Q, Conv2D_S.
Our genome stores four comb genes that ``coefficients.conv2d_coeff_triples``
applies to P, Q, R, S (in that order), so the genes are (P, Q, R, S).
``check_coeffs`` checks OptiPIM's printed coefficient against its comb; the
genome comb order is checked by tests/test_import_optipim.py.
"""
from __future__ import annotations

import json
import math
from dataclasses import replace
import re
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from ..coefficients import comb_vectors
from ..divisors import get_all_divisors

CONV_DIMS = ["N", "K", "P", "Q", "C", "R", "S"]
FC_DIMS = ["FC_N", "FC_K", "FC_P", "FC_Q", "FC_R"]
COMB_PRINT_ORDER = ["Conv2D_P", "Conv2D_R", "Conv2D_Q", "Conv2D_S"]
GENOME_COMB_ORDER = ["Conv2D_P", "Conv2D_Q", "Conv2D_R", "Conv2D_S"]


@dataclass
class OptiPIMResult:
    model: str
    layer: str
    level: str
    status: str                       # "ok" | "infeasible" | "timeout" | "error"
    kernel: Optional[str] = None      # "conv2d" | "gemm"
    triples: List[Tuple[int, int, int]] = field(default_factory=list)  # (L2, L1, L0)
    combs: Dict[str, int] = field(default_factory=dict)                # name -> 0..5
    coeffs: Dict[str, int] = field(default_factory=dict)               # printed values
    perf: Dict[str, float] = field(default_factory=dict)               # their model vars
    real_cost: Optional[float] = None  # OptiPIM's own objective value
    seconds: Optional[float] = None
    num_pus: Optional[int] = None
    mode: str = "optipim"


_LEVEL_HDR = re.compile(r"^\s*\[Level (\d)")
_KV = re.compile(r"^\s*([A-Za-z_0-9]+):\s*(-?[0-9.]+(?:[eE][-+]?[0-9]+)?)\s*$")


def parse_log(text: str) -> OptiPIMResult:
    """Parse one ``optipim_run`` log (header lines + pim-opt stdout)."""
    hdr = dict(re.findall(r"^(MODEL|LAYER|LEVEL|NUM_PUS|MODE|RC|SECONDS): (.*)$", text, re.M))
    res = OptiPIMResult(model=hdr.get("MODEL", ""), layer=hdr.get("LAYER", ""),
                        level=hdr.get("LEVEL", ""), status="error")
    if "SECONDS" in hdr:
        res.seconds = float(hdr["SECONDS"])
    if "NUM_PUS" in hdr:
        res.num_pus = int(hdr["NUM_PUS"])
    res.mode = hdr.get("MODE", "optipim")
    if "[OPTIMIZED OPERATOR RESULTS]" not in text:
        if "[TIMEOUT]" in text:
            res.status = "timeout"
        elif "Skipping this run" in text or "IIS written" in text:
            res.status = "no_optimal"    # Gurobi status != OPTIMAL: infeasible OR its 400 s limit
        return res
    body = text.split("[OPTIMIZED OPERATOR RESULTS]", 1)[1]
    if "[ERROR]" in body:
        res.status = "error"
        return res
    res.kernel = "conv2d" if "Type: Conv2D" in body else "gemm"
    dims = CONV_DIMS if res.kernel == "conv2d" else FC_DIMS
    levels: Dict[int, Dict[str, int]] = {}
    section, comb_owner, lvl = None, None, None
    for line in body.splitlines():
        m = _LEVEL_HDR.match(line)
        if m:
            section, lvl = "loops", int(m.group(1))
            levels[lvl] = {}
            continue
        if "[Transformation Coefficients]" in line:
            section = "coeff"
            continue
        if "[Perfromance modeling Variables]" in line:
            section = "perf"
            continue
        if "Real Cost:" in line:
            res.real_cost = float(line.split("Real Cost:")[1])
            continue
        if section == "coeff":
            mc = re.match(r"^\s*(Conv2D_[PRQS]):\s*(-?\d+)", line)
            if mc:
                comb_owner = mc.group(1)
                res.coeffs[comb_owner] = int(mc.group(2))
                continue
            mt = re.search(r"Trans Comb (\d) selected", line)
            if mt and comb_owner:
                res.combs[comb_owner] = int(mt.group(1))
            continue
        kv = _KV.match(line)
        if not kv:
            continue
        if section == "loops" and kv.group(1) in dims:
            levels[lvl][kv.group(1)] = int(float(kv.group(2)))
        elif section == "perf":
            res.perf[kv.group(1)] = float(kv.group(2))
    if sorted(levels) != [0, 1, 2] or any(len(levels[k]) != len(dims) for k in levels):
        res.status = "error"
        return res
    res.triples = [(levels[2][d], levels[1][d], levels[0][d]) for d in dims]
    if res.kernel == "conv2d" and set(res.combs) != set(COMB_PRINT_ORDER):
        res.status = "error"
        return res
    res.status = "ok"
    return res


# ---------------------------------------------------------------- conversion

def split_columns(l1: Sequence[int], max_cols: int) -> Tuple[List[int], List[int]]:
    """Split each L1 factor into (kept a_d, moved b_d) maximizing prod(a_d) <= max_cols."""
    best: Tuple[int, List[int]] = (0, [])

    def dfs(i: int, acc: int, kept: List[int]) -> None:
        nonlocal best
        if i == len(l1):
            if acc > best[0]:
                best = (acc, kept[:])
            return
        for a in sorted(get_all_divisors(l1[i]), reverse=True):
            if acc * a <= max_cols:
                kept.append(a)
                dfs(i + 1, acc * a, kept)
                kept.pop()
                if best[0] == max_cols:
                    return

    dfs(0, 1, [])
    kept = best[1]
    return kept, [x // a for x, a in zip(l1, kept)]


@dataclass
class SubarrayMapping:
    triples: List[Tuple[int, int, int]]   # (L2, L1, L0) at subarray level
    compute_pes: int                      # prod(L2)
    vertical_spread: int                  # v (1 = fits in one subarray)
    capacity_pes: int                     # compute_pes * v
    column_rows: int                      # H = (in + fil + out) * dataWidth
    intra_bits: int                       # lower bound: overflow rows copied once, bits
    indexing_preserved: bool = True       # same level-0 coefficients after the split


def genome_combs(res: "OptiPIMResult") -> Optional[List[int]]:
    """Comb genes in genome order (P, Q, R, S); None for GEMM."""
    if res.kernel != "conv2d":
        return None
    return [res.combs[n] for n in GENOME_COMB_ORDER]


def counts_for(res: "OptiPIMResult", triples, layer) -> "object":
    """Our cost model's counts (cost_model.layer_counts) for a mapping of ``layer``
    (a ProblemSpec: problem, stride, dilation, depthwise, data width)."""
    from .. import cost_model as cm
    return cm.layer_counts(layer.kernel, layer.problem, triples, genome_combs(res),
                           stride=layer.stride, dilation=layer.dilation,
                           data_width=layer.hw.data_width, depthwise=layer.depthwise,
                           operands_are_activations=layer.operands_are_activations)


def transfer_schedule(c, sub_rows: int, data_width: int) -> Dict[int, float]:
    """Row copies per inference per PE, by hop distance, needed to compute one column
    whose data (``c``: cost_model.LayerCounts) does not fit one subarray.

    Uses per value (exact totals, averaged within a class): a filter value is read
    n_mult / fil_col times, an input value n_mult / in_col times, an output is updated
    n_mult / out_col times (copy in + copy back = 2 copies). Returns {hop: row copies}.
    """
    cap = sub_rows // data_width                      # values per subarray
    total = c.in_col + c.fil_col + c.out_col
    if total <= cap:
        return {}
    classes = [  # (copies per value if not resident, number of values)
        (2.0 * c.n_mult / c.out_col, c.out_col),
        (1.0 * c.n_mult / c.fil_col, c.fil_col),
        (1.0 * c.n_mult / c.in_col, c.in_col),
    ]
    classes.sort(key=lambda x: -x[0])
    resident_left = max(0, cap - 2)                   # 2 slots are copy buffers
    copies: Dict[int, float] = {}
    placed = 0                                        # non-resident values placed so far
    for per_value, n in classes:
        keep = min(n, resident_left)
        resident_left -= keep
        for _ in range(n - keep):
            hop = 1 + placed // cap
            copies[hop] = copies.get(hop, 0.0) + per_value * data_width
            placed += 1
    return copies


def operand_copy_schedule(kernel: str, triples, combs, layer, sub_rows: int,
                          data_width: int) -> Dict[int, float]:
    """Row copies per PE (= per column: all columns of a PE copy in lockstep), by hop distance,
    for one bank-level column, counted operation by operation (session C, 2026-12-08, user
    decision; replaces ``transfer_schedule``).

    The column's rows are indexed 0 .. H-1 (H <= 8192, OptiPIM's bank column) and row r lies in
    subarray r // ``sub_rows`` (256: rows 0-255 are subarray 0). Layout (OptiPIM prints no row
    placement; our assumption): inputs, then filters, then outputs, each value ``data_width``
    consecutive rows (bit-serial), values in index order (inputs by (n, channel, h, w) of the
    distinct input coordinates the column reads; filters by (k, c, r, s); outputs by (n, k, p, q)).
    Every MAC of the column is a multiply in x f and an add of the product into its output o.
    All operands of an operation must be in one subarray: the operation runs in the subarray of
    in, f or o that needs the fewest copies (ties: fewest hops), and every operand elsewhere is
    copied in (``data_width`` rows over |subarray difference| hops); when it runs away from o, the
    product is copied to o's subarray. Returns {hop: rows copied per PE per pass}."""
    import numpy as np
    from .. import cost_model as cm
    D = int(data_width)
    l0 = [int(t[2]) for t in triples]
    if kernel == "conv2d":
        N, K, P, Q, C, R, S = range(7)
        l2 = [int(t[0]) * (int(t[3]) if len(t) == 4 else 1) for t in triples]
        l1 = [int(t[1]) for t in triples]
        cP, cQ, cR, cS = combs
        aP = cm.alpha_level0(cP, l2[P], l1[P]) * int(layer.stride[0])
        aQ = cm.alpha_level0(cQ, l2[Q], l1[Q]) * int(layer.stride[1])
        aR = cm.alpha_level0(cR, l2[R], l1[R]) * int(layer.dilation[0])
        aS = cm.alpha_level0(cS, l2[S], l1[S]) * int(layer.dilation[1])
        n, k, p, q, c, r, s = (a.ravel() for a in np.indices(l0))
        ch = k if layer.depthwise else c
        h, w = aP * p + aR * r, aQ * q + aS * s
        in_key = np.stack([n, ch, h, w], 1)
        fil_key = np.stack([k, c, r, s], 1)
        out_key = np.stack([n, k, p, q], 1)
    elif kernel == "gemm":
        n, k, p, q, r = (a.ravel() for a in np.indices(l0))
        in_key = np.stack([n, p, q], 1)
        fil_key = np.stack([n, q, r], 1)
        out_key = np.stack([n, k, p, r], 1)
    else:
        raise ValueError(kernel)
    _, i_in = np.unique(in_key, axis=0, return_inverse=True)
    u_fil, i_fil = np.unique(fil_key, axis=0, return_inverse=True)
    u_out, i_out = np.unique(out_key, axis=0, return_inverse=True)
    n_in = int(i_in.max()) + 1
    n_fil = len(u_fil)
    sa_in = (i_in.ravel() * D) // sub_rows
    sa_fil = ((n_in + i_fil.ravel()) * D) // sub_rows
    sa_out = ((n_in + n_fil + i_out.ravel()) * D) // sub_rows
    best_n = best_h = None
    hops_by_dst = []
    for dst in (sa_in, sa_fil, sa_out):
        hi, hf, ho = np.abs(sa_in - dst), np.abs(sa_fil - dst), np.abs(sa_out - dst)
        cnt = (hi > 0).astype(int) + (hf > 0) + (ho > 0)
        tot = hi + hf + ho
        hops_by_dst.append((hi, hf, ho))
        key = cnt * 10 ** 9 + tot
        if best_n is None:
            best_n, choice = key, np.zeros(len(key), dtype=int)
        else:
            better = key < best_n
            best_n = np.where(better, key, best_n)
            choice = np.where(better, len(hops_by_dst) - 1, choice)
    copies: Dict[int, float] = {}
    for j, (hi, hf, ho) in enumerate(hops_by_dst):
        sel = choice == j
        for hop in (hi[sel], hf[sel], ho[sel]):
            for hval, cnt in zip(*np.unique(hop[hop > 0], return_counts=True)):
                copies[int(hval)] = copies.get(int(hval), 0.0) + float(cnt) * D
    return copies


def lisa_interp(hops: Sequence[float], vals: Sequence[float], h: float) -> float:
    """Linear interpolation in a published (hops, value) table; linear extrapolation
    with the last slope beyond its end."""
    if h <= hops[0]:
        return vals[0]
    for i in range(1, len(hops)):
        if h <= hops[i]:
            f = (h - hops[i - 1]) / (hops[i] - hops[i - 1])
            return vals[i - 1] + f * (vals[i] - vals[i - 1])
    slope = (vals[-1] - vals[-2]) / (hops[-1] - hops[-2])
    return vals[-1] + slope * (h - hops[-1])


def copy_cost(sub_cfg: Dict, hw, copies: Dict[int, float], pes: int,
              passes: int = 1) -> Tuple[float, float, Dict[int, float]]:
    """Energy (pJ) and time (ns) of the rule-2 row copies of one layer: ``copies`` = row copies
    per PE per pass by hop distance (``transfer_schedule``), ``pes`` = compute PEs per pass,
    ``passes`` = T. Returns (e_intra, t_intra, pJ per bit by hop).

    One row copy moves one row of one PE (all its columns, lockstep). PEs copy concurrently up to
    the chip's concurrency (the same waves cost_model uses for compute), passes one after another.
      DRAM (``LISA_copy``): the published LISA row energy / latency for the hop distance, energy
        per bit = row energy / its 8 KB row, applied to our PE rows.
      MAGIC (``intraCopy``, D24): ``E_intra_pJ_per_bit`` per bit; a row copy crosses the tile bus
        ``bus_crossings`` times, the bus is shared by the PEs of the tile copying at once (the
        layer's PEs spread evenly over the chip's tiles = banks), then ``row_write_ns``.
    """
    row = hw.num_col                                   # one row of one PE (lockstep columns)
    lisa = sub_cfg.get("LISA_copy")
    waves = math.ceil(pes / hw.concurrent_pes)
    if lisa:                                           # DRAM: LISA row copy, per hop
        rb = lisa["row_bits"]
        e_copy = {h: lisa_interp(lisa["hops"], lisa["energy_uJ_per_row"], h) * 1e6 / rb
                  for h in copies}                     # pJ per bit
        t_copy = {h: lisa_interp(lisa["hops"], lisa["latency_ns"], h) for h in copies}
    else:                                              # MAGIC: tile-buffer copy path (D24)
        ic = sub_cfg["intraCopy"]
        tiles = hw.num_channels * hw.banks_per_channel
        per_tile = math.ceil(min(pes, hw.concurrent_pes) / tiles)
        t_row = ic["bus_crossings"] * row * per_tile / ic["bus_bits_per_ns"] + ic["row_write_ns"]
        e_copy = {h: float(sub_cfg["E_intra_pJ_per_bit"]) for h in copies}
        t_copy = {h: t_row for h in copies}
    e_intra = sum(n * row * pes * e_copy[h] for h, n in copies.items()) * passes
    t_intra = sum(n * t_copy[h] for h, n in copies.items()) * waves * passes
    return e_intra, t_intra, e_copy


def bank_to_subarray(res: OptiPIMResult, layer, sub_rows: int, sub_cols: int) -> SubarrayMapping:
    """Apply the bank -> subarray rule (module docstring) to one bank-level mapping."""
    l2 = [t[0] for t in res.triples]
    l1 = [t[1] for t in res.triples]
    l0 = [t[2] for t in res.triples]
    kept, moved = split_columns(l1, sub_cols)
    triples = [(a2 * b, a, a0) for a2, a, b, a0 in zip(l2, kept, moved, l0)]
    pes = math.prod(t[0] for t in triples)
    cols = math.prod(kept)
    # H is the bank-level column (rule 2), counted by our model on OptiPIM's own
    # triples and indexing; the column split does not change it in the rule.
    h = counts_for(res, res.triples, layer).rows_needed
    v = max(1, math.ceil(h / sub_rows))
    intra = (h - sub_rows) * cols * pes if v > 1 else 0
    same = True
    if res.kernel == "conv2d":
        same = coeff_map_for(res.triples, res.combs) == coeff_map_for(triples, res.combs)
    return SubarrayMapping(triples, pes, v, pes * v, h, intra, same)


def to_genome(spec, triples: Sequence[Tuple[int, int, int]],
              combs: Optional[Dict[str, int]] = None) -> List[int]:
    """Our genome: index of each (L2,L1,L0) in spec.triple_choices, then comb genes."""
    g: List[int] = []
    for i, t in enumerate(triples):
        try:
            g.append(spec.triple_choices[i].index(tuple(t)))
        except ValueError as e:
            raise ValueError(f"dim {i}: triple {t} not a valid split of {spec.problem[i]}") from e
    if spec.kernel == "conv2d":
        g += [combs[name] for name in GENOME_COMB_ORDER]
    return g


def check_coeffs(res: OptiPIMResult) -> bool:
    """OptiPIM's printed coefficient = level-0 coefficient of the chosen comb."""
    if res.kernel != "conv2d":
        return True
    idx = {"Conv2D_P": 2, "Conv2D_Q": 3, "Conv2D_R": 5, "Conv2D_S": 6}
    for name, d in idx.items():
        l2, l1, l0 = res.triples[d]
        if comb_vectors(l2, l1, l0)[res.combs[name]][0] != res.coeffs[name]:
            return False
    return True


def coeff_map_for(triples, combs: Dict[str, int]) -> Dict[str, int]:
    """CoeffMap keys used by milp_analytical (Coeff_P0, Coeff_R0, Coeff_Q0, Coeff_S0)."""
    out = {}
    for name, d in {"P": 2, "Q": 3, "R": 5, "S": 6}.items():
        l2, l1, l0 = triples[d]
        out[f"Coeff_{name}0"] = comb_vectors(l2, l1, l0)[combs[f"Conv2D_{name}"]][0]
    return out


# ---------------------------------------------------------------- scoring

def score(res: OptiPIMResult, mlir_path: str, arch_json: str, substrate: str = "majority",
          chip_pes: Optional[int] = None, reserved_rows: int = 0) -> Dict:
    """Convert one result and score it with our cost model (``cost_model.evaluate``).

    ``reserved_rows``: rows of every subarray the logic scheduler keeps for intermediates
    (DC4-3, 2026-12-08: the baseline reserves the rows of the scheduler it is paired with, as
    the original paper gave the baselines CONE's rows); the column is stacked over subarrays of
    numRowPhysical - reserved_rows data rows.

    ``feasible_in_our_model``: our row/column/PE constraints (``cost_model.violations``) on
    the converted mapping, with the row check applied to the compute subarray. A bank-level
    mapping whose column spreads over v > 1 subarrays is feasible only through the
    inter-subarray copies of rule 2, which ``breakdown.e_intra`` charges at
    ``substrates.<s>.E_intra_pJ_per_bit`` of dram.json.
    """
    from .. import cost_model as cm
    from ..ga_optimizer import apply_arch_from_file, load_problem_mlir
    rec = {"model": res.model, "layer": res.layer, "level": res.level,
           "mode": res.mode, "num_pus": res.num_pus, "status": res.status,
           "substrate": substrate,
           "optipim_seconds": res.seconds, "optipim_real_cost": res.real_cost}
    if res.status != "ok":
        rec["note"] = {"no_optimal": "OptiPIM/Gurobi returned no optimal solution "
                                     "(infeasible or its 400 s limit)",
                       "timeout": "pim-opt exceeded our wall-clock cap",
                       }.get(res.status, "OptiPIM output missing or malformed")
        return rec
    layer = apply_arch_from_file(load_problem_mlir(mlir_path), arch_json, substrate)
    hw = layer.hw
    if layer.kernel != res.kernel or len(layer.problem) != len(res.triples) or any(
            t[0] * t[1] * t[2] != b for t, b in zip(res.triples, layer.problem)):
        rec.update(status="error", note="OptiPIM loop bounds do not match our layer "
                   "(layer file changed since OptiPIM ran, or an operator OptiPIM reads differently)")
        return rec
    rec["coeffs_match"] = check_coeffs(res)
    # A converted baseline column is stacked over subarrays of numRowPhysical - reserved_rows
    # data rows: rows 0 .. sub_rows-1 are subarray 0 (session C, 2026-12-08; reserved rows DC4-3).
    sub_rows = int(json.loads(Path(arch_json).read_text())["numRowPhysical"]) - int(reserved_rows)
    if res.level == "bank":
        sm = bank_to_subarray(res, layer, sub_rows, hw.num_col)
    else:
        pes = math.prod(t[0] for t in res.triples)
        h = counts_for(res, res.triples, layer).rows_needed
        sm = SubarrayMapping(list(res.triples), pes, 1, pes, h, 0)
    genome = to_genome(layer, sm.triples, res.combs if res.kernel == "conv2d" else None)
    c = counts_for(res, sm.triples, layer)
    v = cm.violations(c, hw, chip_pes)
    row_ok = c.rows_needed <= sub_rows or sm.vertical_spread > 1   # rule 2 makes the overflow legal
    sub_cfg = json.loads(Path(arch_json).read_text())["substrates"][hw.substrate]
    b = cm.evaluate(c, hw)
    # Inter-subarray copies, operation by operation, on the bank-level column (rule 2).
    copies = (operand_copy_schedule(res.kernel, res.triples, genome_combs(res), layer, sub_rows,
                                    hw.data_width)
              if sm.vertical_spread > 1 else {})
    e_intra, t_intra, e_copy = copy_cost(sub_cfg, hw, copies, sm.compute_pes)
    e_once = sm.intra_bits * (e_copy.get(1) if sub_cfg.get("LISA_copy") and copies else
                              float(sub_cfg.get("E_intra_pJ_per_bit", 0.0)))
    b = replace(b, e_intra=e_intra, total=b.total + e_intra)
    rec.update(genome=genome, triples=[list(t) for t in sm.triples],
               compute_pes=sm.compute_pes, vertical_spread=sm.vertical_spread,
               capacity_pes=sm.capacity_pes, column_rows=sm.column_rows,
               intra_bits=sm.intra_bits, indexing_preserved=sm.indexing_preserved,
               feasible_in_our_model=bool(v.pe <= 0 and v.col <= 0 and row_ok
                                          and sm.capacity_pes <= (chip_pes or hw.max_pe)),
               fits_one_subarray=sm.vertical_spread == 1, subarray_rows=sub_rows,
               reserved_rows=int(reserved_rows),
               copy_model="operand-level (operand_copy_schedule)",
               intra_row_copies_per_pe={str(h): n for h, n in sorted(copies.items())},
               e_intra_once_lower_bound=e_once, t_intra_ns=t_intra,
               breakdown=b.as_dict(), energy_pj=b.total, latency_ns=b.latency,
               latency_with_intra_ns=b.latency + t_intra)
    return rec


def import_dir(log_root: str, level: str, arch_json: str, out_jsonl: str,
               substrate: str = "majority", chip_pes: Optional[int] = None, reserved_rows: int = 0) -> int:
    """Score every log under <log_root>/<level>/<model>/*.log into one JSONL file."""
    from .optipim_run import GA_ROOT, MODELS, all_layers
    rows = []
    for model, mlir_file in all_layers(MODELS):
        log = Path(log_root, level, model, mlir_file.stem + ".log")
        if not log.exists():
            rows.append({"model": model, "layer": mlir_file.name, "level": level,
                         "status": "missing", "note": "no log (shard not run or killed)"})
            continue
        res = parse_log(log.read_text())
        mlir = mlir_file
        if res.status == "error" and "linalg.depthwise_conv_2d" in mlir.read_text():
            rows.append({"model": model, "layer": mlir.name, "level": level, "mode": res.mode,
                         "status": "unsupported",
                         "note": "OptiPIM has no depthwise convolution (it reads conv_2d_nchw_fchw, "
                                 "matmul, batch_matmul only)"})
            continue
        try:
            rec = score(res, str(mlir), arch_json, substrate, chip_pes, reserved_rows)
            txt = log.read_text()
            if "\nSURROGATE:" in txt:
                rec["surrogate"] = "depthwise run as a conv with one input channel (optipim_run.depthwise_surrogate)"
            fb = re.search(r"^FALLBACK: (.*)$", txt, re.M)
            if fb:
                rec["fallback"] = fb.group(1)     # OptiPIM settings tried (optipim_run.FALLBACK)
            rows.append(rec)
        except Exception as e:  # recorded, never dropped
            rows.append({"model": res.model, "layer": res.layer, "level": level,
                         "status": "error", "note": f"{type(e).__name__}: {e}"})
    tmp = Path(out_jsonl + ".tmp")
    tmp.write_text("".join(json.dumps(r) + "\n" for r in rows))
    tmp.replace(out_jsonl)
    return len(rows)



def import_heur(heur_root: str, variant: str, arch_json: str, out_jsonl: str,
                substrate: str = "majority", chip_pes: Optional[int] = None, rule_gap: bool = True,
                reserved_rows: int = 0) -> int:
    """Score OptiPIM's shipped HEUR mappings on our layers; layers without a shipped trace get the
    same heuristic's mapping from ``heur.rule`` (``heur_trace`` = "rule (heur.py)"), unless
    ``rule_gap`` is False (then they are recorded as "missing").

    ``heur_root`` = ``<OptiPIM>/baseline_mappings``; ``variant`` = "heuristic_1" or
    "heuristic_2". A trace is matched to our layer by network and identical loop bounds
    (their layer numbering differs from ours); layers with no matching trace are recorded
    as "missing" (e.g. MobileNet-V2, EfficientNet-B0: not in OptiPIM's set).
    """
    from .optipim_run import MODELS, all_layers
    from ..ga_optimizer import load_problem_mlir
    by_shape: Dict[Tuple[str, Tuple[int, ...]], Tuple[str, str]] = {}
    for tr in sorted(Path(heur_root, variant, "simdram_baseline").glob("*/0.trace")):
        net = tr.parent.name.split("-")[2].lower()
        t = parse_trace_file(tr.read_text())
        by_shape.setdefault((net, tuple(t["problem"])), (tr.read_text(), tr.parent.name))
    rows = []
    for model, mlir in all_layers(MODELS):
        prob = tuple(load_problem_mlir(str(mlir)).problem)
        hit = by_shape.get((model, prob))
        if hit is None and not rule_gap:
            rows.append({"model": model, "layer": mlir.name, "level": "bank", "mode": variant,
                         "status": "missing", "note": "no OptiPIM HEUR trace with this shape"})
            continue
        if hit is None:
            # P6c-4: no shipped trace (MobileNet-V2, EfficientNet-B0, U-Net transposed convs):
            # the same mapping from the reverse-engineered rule (baselines/heur.py)
            from . import heur
            sp = load_problem_mlir(str(mlir))
            hit = (heur.trace_text(sp.problem, sp.kernel, variant, sp.stride, sp.dilation), "rule (heur.py)")
        res = trace_to_result(hit[0], model, mlir.name, level="bank")
        res.mode = variant
        try:
            rec = score(res, str(mlir), arch_json, substrate, chip_pes, reserved_rows)
        except Exception as e:  # recorded, never dropped
            rec = {"model": model, "layer": mlir.name, "level": "bank", "mode": variant,
                   "status": "error", "note": f"{type(e).__name__}: {e}"}
        rec["heur_trace"] = hit[1]
        rows.append(rec)
    tmp = Path(out_jsonl + ".tmp")
    tmp.write_text("".join(json.dumps(r) + "\n" for r in rows))
    tmp.replace(out_jsonl)
    return len(rows)


# ------------------------------------------------- OptiPIM-repo trace files
# OptiPIM's repo ships its HEUR baseline mappings as traces
# (baseline_mappings/heuristic_{1,2}/{simdram,hbm}_baseline/<id>-32_banks-<net>-<layer>/0.trace),
# 32-bank (bank-level) configuration. Format = our trace_simdram format, except
# that the Loop line may permute the dimensions inside a level.

def parse_trace_file(text: str) -> Dict:
    """Return {kernel, problem, triples (L2,L1,L0), coeffs {dim: (c2, c0, c1)}}."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    kernel = lines[0]
    kv = {}
    for l in lines[1:]:
        if ":" in l:
            k, v = l.split(":", 1)
            kv[k.strip()] = v.strip()
    dims = CONV_DIMS if kernel == "conv2d" else ["N", "K", "P", "Q", "R"]
    loop = (kv.get("Loop") or kv.get("Loops")).split(",")
    if kernel != "conv2d":                 # OptiPIM's FC traces name K "H"
        loop = ["K" if x == "H" else x for x in loop]
    bound = [int(x) for x in kv["Bound"].split(",")]
    nd = len(dims)
    if len(loop) != 3 * nd or len(bound) != 3 * nd:
        raise ValueError("trace Loop/Bound length mismatch")
    # file order of the three groups: level 2, level 0, level 1 (SIM swap)
    lv = {}
    for g, level in enumerate((2, 0, 1)):
        names, vals = loop[g * nd:(g + 1) * nd], bound[g * nd:(g + 1) * nd]
        if sorted(names) != sorted(dims):
            raise ValueError(f"trace group {g} does not list every dimension once")
        lv[level] = dict(zip(names, vals))
    triples = [(lv[2][d], lv[1][d], lv[0][d]) for d in dims]
    coeffs = {}
    for d in dims:
        alias = "H" if (kernel != "conv2d" and d == "K") else d
        key = next((k for k in kv if k.startswith(f"Coeff_{d}2") or k.startswith(f"Coeff_{alias}2")), None)
        if key:
            coeffs[d] = tuple(int(x) for x in kv[key].split(","))
    problem = [int(x) for x in kv["Problem"].split(",")]
    return {"kernel": kernel, "problem": problem, "triples": triples, "coeffs": coeffs}


def trace_to_result(text: str, model: str, layer: str, level: str = "bank") -> OptiPIMResult:
    """Wrap a trace as an OptiPIMResult; comb per P/Q/R/S found from its coefficients.

    Status "not_representable" when a coefficient triple is none of the six
    combs (our genome cannot express that indexing); never forced.
    """
    from ..coefficients import sim_coeff_triple
    t = parse_trace_file(text)
    res = OptiPIMResult(model=model, layer=layer, level=level, status="ok",
                        kernel="gemm" if t["kernel"] != "conv2d" else "conv2d",
                        triples=t["triples"])
    for p, b in zip(t["triples"], t["problem"]):
        if p[0] * p[1] * p[2] != b:
            res.status = "error"
            return res
    if res.kernel != "conv2d":                       # genome fixes comb 3 for GEMM
        for i, d in enumerate(["N", "K", "P", "Q", "R"]):
            l2, l1, l0 = t["triples"][i]
            if d in t["coeffs"] and sim_coeff_triple(l2, l1, l0, 3) != t["coeffs"][d]:
                res.status = "not_representable"
                return res
        return res
    for d, idx in {"P": 2, "Q": 3, "R": 5, "S": 6}.items():
        l2, l1, l0 = t["triples"][idx]
        hit = [f for f in range(6) if sim_coeff_triple(l2, l1, l0, f) == t["coeffs"][d]]
        if not hit:
            res.status = "not_representable"
            return res
        res.combs[f"Conv2D_{d}"] = hit[0]
        res.coeffs[f"Conv2D_{d}"] = comb_vectors(l2, l1, l0)[hit[0]][0]
    for d, idx in {"N": 0, "K": 1, "C": 4}.items():      # genome fixes comb 3 here
        l2, l1, l0 = t["triples"][idx]
        if sim_coeff_triple(l2, l1, l0, 3) != t["coeffs"][d]:
            res.status = "not_representable"
            return res
    return res


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Score OptiPIM logs with our model")
    ap.add_argument("--logs", required=True,
                    help="OptiPIM log root, or <OptiPIM>/baseline_mappings with --heur")
    ap.add_argument("--heur", action="store_true",
                    help="--level is heuristic_1 | heuristic_2 (OptiPIM's shipped HEUR traces)")
    ap.add_argument("--level", required=True,
                    help="sub-folder of --logs: bank, subarray, asic_bank, asic_subarray")
    ap.add_argument("--arch", required=True, help="our dram.json")
    ap.add_argument("--substrate", default="majority", help="majority (SIM-DRAM) | magic")
    ap.add_argument("--chip-pes", type=int, default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    fn = import_heur if a.heur else import_dir
    print(fn(a.logs, a.level, a.arch, a.out, a.substrate, a.chip_pes), "records")


# --------------------------------------- re-score through passes + allocator (P6a-4)
# A converted bank-level mapping is not a plain point of our model: its column may spread over
# v > 1 stacked subarrays (rule 2), legal only through the row copies of ``transfer_schedule``.
# ``rule2_point`` scores one genome of such a mapping, or one of its pass variants, with the
# current cost model plus those copies; ``rule2_archive`` applies the fairness rule of D20 (every
# method gets the same pass loop: ``ga_optimizer.pass_variants``) and keeps the non-dominated
# points, in the ``archive_point`` layout the allocator reads (``allocator.points_from_archive``).

def rule2_point(spec, genome: Sequence[int], spread: int, copies: Dict, sub_cfg: Dict,
                max_T: Optional[int] = None, sub_rows: Optional[int] = None) -> Optional[Tuple[float, ...]]:
    """(energy, energy + weight load, capacity PEs, latency, t_io, t_compute, weight-load energy,
    weight host bits, weight array bits, T) of ``genome`` on ``spec`` (whole chip) with ``spread``
    stacked subarrays per compute PE and ``copies`` = row copies per PE per pass by hop (str or int
    keys). None when infeasible: columns, capacity (compute PEs x spread) or max_T exceeded, or
    rows exceeded on a mapping that fits one subarray (spread = 1)."""
    from .. import cost_model as cm
    from ..ga_optimizer import spec_counts
    hw = spec.hw
    c = spec_counts(spec, genome)
    v = cm.violations(c, hw, None, max_T if max_T is not None else spec.max_T)
    cap_pes = c.n_pe * int(spread)
    rows = hw.num_row if sub_rows is None else int(sub_rows)
    if v.col > 0 or v.t > 0 or cap_pes > hw.max_pe or (int(spread) == 1 and c.rows_needed > rows):
        return None
    b = cm.evaluate(c, hw)
    cp = {int(h): float(n) for h, n in copies.items()}
    e_intra, t_intra, _ = copy_cost(sub_cfg, hw, cp, c.n_pe, c.passes)
    total = b.total + e_intra
    if c.operands_are_activations:
        host_bits = array_bits = 0.0
    else:
        host_bits = float(cm._host_bits(c.bits_filt, c.unique_filt_bits, hw))
        array_bits = float(c.bits_filt)
    return (total, total + b.e_filt_once, float(cap_pes), b.latency + t_intra, b.t_io + b.t_copy,
            b.t_compute + t_intra, b.e_filt_once, host_bits, array_bits, float(c.passes))


def rule2_archive(spec, imports: Sequence[Dict], sub_cfg: Dict,
                  max_T: Optional[int] = None) -> Dict[Tuple[int, ...], Tuple[float, ...]]:
    """Non-dominated archive of every imported mapping (``{"genome", "spread", "copies"}``) and all
    its pass variants. Genomes of option A (no passes) index the passes spec unchanged."""
    from ..ga_optimizer import archive_add_point, pass_variants
    arc: Dict[Tuple[int, ...], Tuple[float, ...]] = {}
    for m in imports:
        # v and the copies were computed at import time for subarrays of ``rows`` rows
        # (numRowPhysical - the reserved rows of the scheduler they were imported with, DC4-3)
        for h in pass_variants(spec, m["genome"], max_T):
            p = rule2_point(spec, h, m["spread"], m["copies"], sub_cfg, max_T, m.get("rows"))
            if p is not None:
                archive_add_point(arc, tuple(h), p)
    return arc
