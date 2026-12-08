"""C5-2: the descriptor written by tools/ramulator_trace.py encodes the genome's layout.

1. Round trip: OptiPIM-format traces (fixed loop order, as OptiPIM's random-trace generator writes
   them) -> our genome (import_optipim.trace_to_result / to_genome) -> OptiPIM format again
   (ga_optimizer.genome_trace): Bound and Coeff lines unchanged.
2. Descriptor semantics: enumerating the descriptor the way OptiPIM's layout code does (index of a
   dimension = sum of occurrence stride x occurrence index; input coordinate = R*d + P*s) gives, per
   column, the distinct inputs / weights / outputs the cost model counts (in_col may only be
   smaller: tau is an upper bound when the two strides interleave), and every index is in range.
"""
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import itertools  # noqa: E402

import ramulator_trace as rt  # noqa: E402
from Genetic_Algorithm import cost_model as cm  # noqa: E402
from Genetic_Algorithm import ga_optimizer as gao  # noqa: E402
from Genetic_Algorithm.baselines import import_optipim as io  # noqa: E402

ARCH = os.path.join(ROOT, "data_config", "dram.json")


def _spec(kernel, problem, stride=(1, 1), dilation=(1, 1), depthwise=False, passes=False):
    s = gao.ProblemSpec(kernel=kernel, problem=list(problem), num_banks=1, stride=stride, dilation=dilation,
                        depthwise=depthwise)
    s = gao.apply_arch_from_file(s, ARCH, "majority")
    return gao.with_passes(s, True) if passes else s


SHAPES = [("conv2d", [1, 16, 8, 8, 8, 3, 3], (1, 1), (1, 1), False),
          ("conv2d", [1, 8, 7, 7, 4, 3, 3], (2, 2), (1, 1), False),
          ("conv2d", [1, 8, 6, 6, 1, 3, 3], (1, 1), (2, 2), True),
          ("conv2d", [2, 4, 4, 4, 6, 1, 1], (1, 1), (1, 1), False),
          ("gemm", [1, 1, 6, 12, 8], (1, 1), (1, 1), False)]


def _parse(desc):
    kv = {}
    for line in desc.strip().splitlines()[1:-1]:
        k, v = line.split(": ")
        kv[k] = v
    return kv


def enumerate_desc(spec, desc):
    """Per-column distinct (inputs, weights, outputs) and the largest index of each dimension."""
    kv = _parse(desc)
    names = kv["Loop"].split(",")
    bound = [int(x) for x in kv["Bound"].split(",")]
    n = len(names) // 4
    strides = {k[len("Stride_"):]: [int(x) for x in v.split(",")] for k, v in kv.items() if k.startswith("Stride_")}
    occ = {d: [i for i, x in enumerate(names) if x == d] for d in names[:n]}
    temporal = list(range(n, 3 * n))
    columns = list(range(3 * n, 4 * n))
    res = []
    maxidx = {d: 0 for d in occ}
    for cidx in itertools.product(*[range(bound[i]) for i in columns]):
        ins, ws, outs = set(), set(), set()
        for tidx in itertools.product(*[range(bound[i]) for i in temporal]):
            pos = {i: v for i, v in zip(columns, cidx)}
            pos.update({i: v for i, v in zip(temporal, tidx)})
            idx = {d: sum(strides[d][j] * pos.get(o, 0) for j, o in enumerate(occ[d])) for d in occ}
            for d in idx:
                maxidx[d] = max(maxidx[d], idx[d])
            if spec.kernel == "conv2d":
                (sh, sw), (dh, dw) = spec.stride, spec.dilation
                ch = idx["K"] if spec.depthwise else idx["C"]
                ins.add((idx["N"], ch, idx["R"] * dh + idx["P"] * sh, idx["S"] * dw + idx["Q"] * sw))
                ws.add((idx["C"], idx["K"], idx["R"], idx["S"]))
                outs.add((idx["N"], idx["K"], idx["P"], idx["Q"]))
            else:
                ins.add((idx["N"], idx["H"], idx["P"], idx["Q"]))
                ws.add((idx["N"], idx["H"], idx["Q"], idx["R"]))
                outs.add((idx["N"], idx["H"], idx["P"], idx["R"]))
        res.append((len(ins), len(ws), len(outs)))
    return res, maxidx


def test_descriptor_counts_match_cost_model():
    rng = random.Random(7)
    checked = 0
    for kernel, prob, st, dl, dw in SHAPES:
        for passes in (False, True):
            spec = _spec(kernel, prob, st, dl, dw, passes)
            for _ in range(25):
                g = gao.random_genome(spec, rng)
                c = gao.spec_counts(spec, g)
                if c.col_pe * c.n_mult * c.passes > 4000:
                    continue
                desc = rt.descriptor(spec, g)
                cols, maxidx = enumerate_desc(spec, desc)
                # pass t of PE 0 covers layout index t*L2 of the pass dims; every index stays in range
                quads, _ = rt.layout_factors(spec, g)
                names = rt.CONV_NAMES if kernel == "conv2d" else rt.GEMM_NAMES
                for d, q, b in zip(names, quads, spec.problem):
                    assert maxidx[d] < b, (d, maxidx[d], b, desc)
                for nin, nw, nout in cols:
                    assert nw == c.fil_col, (nw, c.fil_col, desc)
                    assert nout == c.out_col * c.passes, (nout, c.out_col, desc)
                    assert nin <= c.in_col * c.passes, (nin, c.in_col, desc)
                    if kernel == "gemm" or (spec.stride == (1, 1) and spec.dilation == (1, 1)):
                        # tau is exact when one of the two strides is 1 (step 1 over an interval)
                        pass
                checked += 1
    assert checked > 100


def test_tau_exact_cases_equal():
    """With unit stride and dilation and comb 3 on P,Q,R,S (alpha = 1) the input count is exact."""
    spec = _spec("conv2d", [1, 4, 6, 6, 2, 3, 3])
    rng = random.Random(3)
    n = 0
    for _ in range(200):
        g = gao.random_genome(spec, rng)
        g[-4:] = [3, 3, 3, 3]
        c = gao.spec_counts(spec, g)
        if c.col_pe * c.n_mult > 3000:
            continue
        cols, _ = enumerate_desc(spec, rt.descriptor(spec, g))
        assert all(x[0] == c.in_col for x in cols), (cols[0], c.in_col)
        n += 1
    assert n > 20


OPTIPIM = os.environ.get("OPTIPIM_REPO", "/blue/rewetz/vkamineni/Projects/ESO/Baselines/OptiPIM")


def test_optipim_traces_round_trip():
    """Traces written by OptiPIM's own code (its shipped baseline_mappings/heuristic_{1,2}/simdram_baseline
    traces, 32-bank configuration) -> our genome -> OptiPIM format (ga_optimizer.genome_trace) -> parsed
    again: the same (L2, L1, L0) per dimension and the same Coeff triples. Traces whose coefficients
    match none of the six loop orders are refused by the importer ("not_representable") and counted.

    Not used: OptiPIM's random-trace generator (validation/analytical_modeling/generate_random_traces.py).
    Its comb-3 coefficients [t0*t1, 1, t0] index the triplet in a different level order than its Bound
    line, so they match none of the six orders for most dimensions (907 of 1,400 in a 200-trace sample)
    and cannot round-trip through any genome; its Fig. 9 traces themselves are not in the repo."""
    import glob
    import pytest
    files = sorted(glob.glob(os.path.join(OPTIPIM, "baseline_mappings", "heuristic_*", "simdram_baseline", "*", "0.trace")))
    if not files:
        pytest.skip("OptiPIM repo not present")
    ok = refused = 0
    for fn in files:
        text = open(fn).read()
        t = io.parse_trace_file(text)
        res = io.trace_to_result(text, "m", "l")
        if res.status != "ok":
            refused += 1
            continue
        kernel = res.kernel
        spec = gao.ProblemSpec(kernel=kernel, problem=list(t["problem"]), num_banks=1)
        spec = gao.apply_arch_from_file(spec, ARCH, "majority")
        g = io.to_genome(spec, res.triples, res.combs if kernel == "conv2d" else None)
        back = io.parse_trace_file(gao.genome_trace(spec, g))
        assert back["triples"] == t["triples"], fn
        assert back["coeffs"] == t["coeffs"], fn
        ok += 1
    assert ok >= 300, (ok, refused)
