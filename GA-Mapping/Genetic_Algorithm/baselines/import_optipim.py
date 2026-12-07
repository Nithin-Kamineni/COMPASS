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
     8192. Bit-serial compute needs all operand rows in one subarray (R_s usable
     rows). If H > R_s the column is spread over v = ceil(H / R_s) vertically
     stacked subarrays; the H - R_s rows outside the compute subarray are moved
     into it by in-DRAM inter-subarray copies, charged once per inference as
     intra-subarray moves: intra_bits = (H - R_s) * columns * compute PEs.
     Capacity used = compute PEs * v.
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
    intra_bits: int                       # inter-subarray copy bits per inference
    indexing_preserved: bool = True       # same level-0 coefficients after the split


def column_rows(kernel: str, triples, data_width: int, coeffs: Dict[str, int],
                stride=(1, 1), dilation=(1, 1)) -> int:
    """H = (in + fil + out) * dataWidth for the per-column data of one mapping.

    Uses the same counting as our analytical model (milp_analytical), so the
    row check matches the one our GA applies.
    """
    from ..milp_analytical import (ArchAnalytical, compute_conv2d_analytical,
                                   compute_gemm_analytical)
    arch = ArchAnalytical(num_row=1, num_col=1, sys_bandwidth=1, data_width=data_width,
                          row_act=0, mul_lat=0, add_lat=0, mul_energy=0, add_energy=0)
    if kernel == "conv2d":
        snap = compute_conv2d_analytical(triples, arch, coeffs)
    else:
        snap = compute_gemm_analytical(triples, arch)
    return (snap.tmpnum_in_col + snap.tmpnum_fil_col + snap.tmpnum_out_col) * data_width


def bank_to_subarray(res: OptiPIMResult, sub_rows: int, sub_cols: int,
                     data_width: int) -> SubarrayMapping:
    l2 = [t[0] for t in res.triples]
    l1 = [t[1] for t in res.triples]
    l0 = [t[2] for t in res.triples]
    kept, moved = split_columns(l1, sub_cols)
    triples = [(a2 * b, a, a0) for a2, a, b, a0 in zip(l2, kept, moved, l0)]
    pes = math.prod(t[0] for t in triples)
    cols = math.prod(kept)
    # H is the bank-level column (rule 2): computed on OptiPIM's own triples and
    # indexing. The column split only moves level-1 factors to level 2, which
    # does not change the per-column data in the rule.
    cm = coeff_map_for(res.triples, res.combs) if res.kernel == "conv2d" else {}
    h = column_rows(res.kernel, res.triples, data_width, cm)
    v = max(1, math.ceil(h / sub_rows))
    intra = (h - sub_rows) * cols * pes if v > 1 else 0
    same = (cm == coeff_map_for(triples, res.combs)) if res.kernel == "conv2d" else True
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

def score(res: OptiPIMResult, mlir_path: str, arch_json: str, framework: str = "magic",
          chip_pes: Optional[int] = None) -> Dict:
    """Convert one result and score it with our model.

    ``feasible_in_our_model`` is our GA's own legality + row check
    (``ga_optimizer.evaluate_genome`` returns the penalty when it fails).
    ``energy_all`` is the GA's "ALL" energy objective (``pum_milp_objective``)
    with the I/O weights of ``data_config/knobs.json`` (3.98 = host I/O energy
    per bit), computed without the row check, so bank-level mappings that spread
    over v > 1 subarrays also get a value; their ``intra_bits`` is reported
    for the cost model to charge. Session C re-scores the genomes with
    ``cost_model.py`` once it exists.
    """
    from ..ga_optimizer import (apply_arch_from_file, evaluate_genome,
                                load_problem_mlir, spec_to_arch_analytical)
    from ..milp_analytical import (compute_conv2d_analytical, compute_gemm_analytical,
                                   pum_milp_objective)
    rec = {"model": res.model, "layer": res.layer, "level": res.level,
           "mode": res.mode, "num_pus": res.num_pus, "status": res.status, "optipim_seconds": res.seconds,
           "optipim_real_cost": res.real_cost}
    if res.status != "ok":
        rec["note"] = {"no_optimal": "OptiPIM/Gurobi returned no optimal solution "
                                     "(infeasible or its 400 s limit)",
                       "timeout": "pim-opt exceeded our wall-clock cap",
                       }.get(res.status, "OptiPIM output missing or malformed")
        return rec
    arch = json.loads(Path(arch_json).read_text())
    spec = apply_arch_from_file(load_problem_mlir(mlir_path), arch_json, framework)
    if len(spec.problem) != len(res.triples) or any(
            t[0] * t[1] * t[2] != b for t, b in zip(res.triples, spec.problem)):
        rec.update(status="error", note="OptiPIM loop bounds do not match our layer")
        return rec
    rec["coeffs_match"] = check_coeffs(res)
    dw = int(arch.get("dataWidth", 16))
    if res.level == "bank":
        sm = bank_to_subarray(res, int(arch["numRow"]), int(arch["numCol"]), dw)
    else:
        cm = coeff_map_for(res.triples, res.combs) if res.kernel == "conv2d" else {}
        h = column_rows(res.kernel, res.triples, dw, cm)
        pes = math.prod(t[0] for t in res.triples)
        sm = SubarrayMapping(list(res.triples), pes, 1, pes, h, 0)
    genome = to_genome(spec, sm.triples, res.combs if res.kernel == "conv2d" else None)
    fit, _trace, metrics, _bal = evaluate_genome(spec, genome)
    rec.update(genome=genome, triples=[list(t) for t in sm.triples],
               compute_pes=sm.compute_pes, vertical_spread=sm.vertical_spread,
               capacity_pes=sm.capacity_pes, column_rows=sm.column_rows,
               intra_bits=sm.intra_bits, indexing_preserved=sm.indexing_preserved,
               feasible_in_our_model=fit < 1e18)
    if chip_pes is not None:
        rec["fits_chip"] = sm.capacity_pes <= chip_pes
    a = spec_to_arch_analytical(spec)
    cmap = coeff_map_for(sm.triples, res.combs) if res.kernel == "conv2d" else {}
    snap = (compute_conv2d_analytical(sm.triples, a, cmap) if res.kernel == "conv2d"
            else compute_gemm_analytical(sm.triples, a))
    knobs = json.loads((Path(arch_json).parent / "knobs.json").read_text())
    rec["energy_all"] = pum_milp_objective(
        snap, a.mul_energy, a.add_energy, data_width=a.data_width,
        col_mul_weight=float(knobs.get("colMulWeight", 1.0)),
        col_add_weight=float(knobs.get("colAddWeight", 1.0)),
        out_trans_weight=float(knobs.get("outTransWeight", 1.0)),
        in_loading_weight=float(knobs.get("inLoadingWeight", 1.0)),
        mapping_framework="ALL")
    return rec


def import_dir(log_root: str, level: str, arch_json: str, out_jsonl: str,
               framework: str = "magic", chip_pes: Optional[int] = None) -> int:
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
        mlir = GA_ROOT / "nn_models" / res.model / "single_layers" / "65536banks" / res.layer
        try:
            rows.append(score(res, str(mlir), arch_json, framework, chip_pes))
        except Exception as e:  # recorded, never dropped
            rows.append({"model": res.model, "layer": res.layer, "level": level,
                         "status": "error", "note": f"{type(e).__name__}: {e}"})
    tmp = Path(out_jsonl + ".tmp")
    tmp.write_text("".join(json.dumps(r) + "\n" for r in rows))
    tmp.replace(out_jsonl)
    return len(rows)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Score OptiPIM logs with our model")
    ap.add_argument("--logs", required=True)
    ap.add_argument("--level", required=True,
                    help="sub-folder of --logs: bank, subarray, asic_bank, asic_subarray")
    ap.add_argument("--arch", required=True, help="our dram.json")
    ap.add_argument("--framework", default="magic", help="magic | majority")
    ap.add_argument("--chip-pes", type=int, default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    print(import_dir(a.logs, a.level, a.arch, a.out, a.framework, a.chip_pes), "records")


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
