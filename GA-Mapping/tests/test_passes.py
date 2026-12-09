"""Weight-stationary passes (P3b, D20): cost-model tests.

Run from GA-Mapping/:  python3 -m pytest -q tests/test_passes.py
The full 457-layer regression runs only with ESO_SLOW=1 (on a compute node).

What these tests prove (paper.md sections 2, 3, 6):
  * T = 1 is the pre-P3b model bit for bit (plain triples and 4-tuples with L3 = 1).
  * Moving a factor from L2 to L3 keeps every bit count and the energy exactly, divides PEs and
    weight copies by it, multiplies the passes by it, and multiplies the compute time per wave.
  * An independent brute force over the loop nest: each value still moves once in total, and a
    PE needs the same weights in every pass (weight-stationary).
"""
from __future__ import annotations

import glob
import itertools
import json
import math
from dataclasses import replace
import os
import random
import subprocess
import sys
import types

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from Genetic_Algorithm import cost_model as cm  # noqa: E402
from Genetic_Algorithm.coefficients import comb_vectors  # noqa: E402
from Genetic_Algorithm.ga_optimizer import (  # noqa: E402
    apply_arch_from_file, decode_genome, evaluate_full, load_problem_mlir, random_genome,
    spec_counts, with_num_row, with_passes,
)

ARCH = os.path.join(ROOT, "data_config", "dram.json")
REF_COMMIT = "00708e1"     # rev1 before P3b
SLOW = bool(os.environ.get("ESO_SLOW"))
SUBS = ("magic", "majority")


def all_layers():
    fs = sorted(glob.glob(os.path.join(ROOT, "nn_models", "*", "single_layers", "65536banks", "*.mlir")))
    return [f for f in fs if "llama" not in f]


def sample_layers(n):
    fs = all_layers()
    return fs if n is None else random.Random(0).sample(fs, n)


def old_cost_model():
    src = subprocess.run(["git", "show", f"{REF_COMMIT}:GA-Mapping/Genetic_Algorithm/cost_model.py"],
                         cwd=ROOT, capture_output=True, text=True)
    if src.returncode != 0:
        pytest.skip(f"{REF_COMMIT} not available")
    mod = types.ModuleType("cm_ref")
    sys.modules["cm_ref"] = mod
    exec(compile(src.stdout, "cm_ref", "exec"), mod.__dict__)
    return mod


def spec_for(path, sub, passes=False, max_T=None):
    s = with_num_row(apply_arch_from_file(load_problem_mlir(path), ARCH, sub), 240)
    return with_passes(s, passes, max_T) if passes else s


# --------------------------------------------------------------------------- #
# 1. T = 1 reproduces the pre-P3b model bit for bit                            #
# --------------------------------------------------------------------------- #

def _archived_genomes():
    """Genomes of the committed option-A archives, by (shape key, substrate)."""
    out = {}
    for fn in glob.glob(os.path.join(ROOT, "results_rev1", "archives_v2", "*.json")):
        x = json.load(open(fn))
        out[(x["key"], x["substrate"])] = [g for g, _v in x["archive"]]
    return out


def _shape_key(s):
    return json.dumps([s.kernel, list(s.problem), list(s.stride), list(s.dilation),
                       s.depthwise, s.operands_are_activations])


def _check_t1(n_layers, n_random):
    ref = old_cost_model()
    arch = _archived_genomes()
    rng = random.Random(7)
    n_checked = 0
    for path in sample_layers(n_layers):
        for sub in SUBS:
            s3 = spec_for(path, sub)                    # plain triples
            s4 = spec_for(path, sub, passes=True)       # 4-tuples; index j < len(triples) has L3 = 1
            hw_ref = ref.load_hardware(ARCH, sub, 240)
            genomes = list(arch.get((_shape_key(s3), sub), []))
            genomes += [random_genome(s3, rng) for _ in range(n_random)]
            for g in genomes:
                triples, combs = decode_genome(s3, g)
                kw = dict(stride=s3.stride, dilation=s3.dilation, data_width=16,
                          depthwise=s3.depthwise, operands_are_activations=s3.operands_are_activations)
                c_ref = ref.layer_counts(s3.kernel, s3.problem, triples, combs, **kw)
                b_ref = ref.evaluate(c_ref, hw_ref)
                for spec in (s3, s4):
                    c = spec_counts(spec, g)
                    # the pre-P3b reference has no input-copy time (C5 knob): compare with it off
                    b = cm.evaluate(c, replace(spec.hw, input_copy_time=False))
                    assert c.passes == 1 and b.passes == 1
                    for f, v in vars(c_ref).items():
                        assert getattr(c, f) == v, (path, sub, g, f)
                    for f, v in vars(b_ref).items():
                        assert getattr(b, f) == v, (path, sub, g, f)   # exact, not approx
                n_checked += 1
    return n_checked


def test_t1_bit_for_bit_sample():
    assert _check_t1(12, 30) > 0


@pytest.mark.skipif(not SLOW, reason="ESO_SLOW=1: all 457 layers (compute node)")
def test_t1_bit_for_bit_all_layers():
    n = _check_t1(None, 50)
    print(f"T=1 regression: {n} (layer, substrate, genome) cases identical")


def test_choice_lists_start_with_todays_triples():
    for path in sample_layers(20):
        s3, s4 = spec_for(path, "magic"), spec_for(path, "magic", passes=True)
        for i, (a, b) in enumerate(zip(s3.triple_choices, s4.triple_choices)):
            if i in cm.pass_dims(s3.kernel):
                assert [t + (1,) for t in a] == b[:len(a)]
                assert all(math.prod(t) == s3.problem[i] for t in b)
            else:
                assert a == b


# --------------------------------------------------------------------------- #
# 2. Moving a factor from L2 to L3                                             #
# --------------------------------------------------------------------------- #

def _moves(spec, g):
    """All genomes made by moving one prime factor of an L2 on a pass dim into L3."""
    from Genetic_Algorithm.ga_optimizer import prime_factors
    out = []
    for i in cm.pass_dims(spec.kernel):
        t = spec.triple_choices[i][g[i]]
        for p in set(prime_factors(t[0])) if t[0] > 1 else ():
            u = (t[0] // p, t[1], t[2], t[3] * p)
            h = list(g)
            h[i] = spec.triple_index[i][u]
            out.append((p, h))
    return out


def _check_moves(n_layers, n_genomes):
    rng = random.Random(11)
    n = 0
    for path in sample_layers(n_layers):
        for sub in SUBS:
            spec = spec_for(path, sub, passes=True)
            for _ in range(n_genomes):
                g = random_genome(spec, rng)
                a = evaluate_full(spec, g)
                for p, h in _moves(spec, g):
                    b = evaluate_full(spec, h)
                    ca, cb, ba, bb = a.counts, b.counts, a.breakdown, b.breakdown
                    assert cb.n_pe * p == ca.n_pe and cb.passes == ca.passes * p
                    assert cb.bits_in == ca.bits_in and cb.bits_out == ca.bits_out
                    assert (cb.unique_in_bits, cb.unique_out_bits, cb.unique_filt_bits) == \
                        (ca.unique_in_bits, ca.unique_out_bits, ca.unique_filt_bits)
                    assert cb.bits_filt * p == ca.bits_filt          # weight copies / p
                    assert (cb.rows_needed, cb.col_pe, cb.in_col, cb.fil_col, cb.out_col,
                            cb.n_mult, cb.n_red, cb.macs) == \
                        (ca.rows_needed, ca.col_pe, ca.in_col, ca.fil_col, ca.out_col,
                         ca.n_mult, ca.n_red, ca.macs)
                    assert cb.n_mult * cb.n_pe * cb.col_pe * cb.passes == cb.macs or spec.depthwise
                    assert (bb.e_in, bb.e_out, bb.e_mul, bb.e_red) == (ba.e_in, ba.e_out, ba.e_mul, ba.e_red)
                    if spec.operands_are_activations:
                        # attention (D12, approved 2026-12-07): the stationary operand is an
                        # activation, stored p times fewer, so its per-inference cost drops
                        assert bb.e_act_operand <= ba.e_act_operand and bb.total <= ba.total
                    else:
                        assert bb.total == ba.total                 # exact
                        assert bb.e_filt_once <= ba.e_filt_once
                    per_pass = cb.n_mult * spec.hw.l_mul + cb.n_red * spec.hw.l_add
                    assert bb.t_compute == per_pass * math.ceil(cb.n_pe / spec.hw.concurrent_pes) * cb.passes
                    if cb.n_pe >= spec.hw.num_channels:
                        assert bb.t_io == ba.t_io
                    n += 1
    return n


def test_l2_to_l3_move_sample():
    assert _check_moves(16, 25) > 100


@pytest.mark.skipif(not SLOW, reason="ESO_SLOW=1: all 457 layers (compute node)")
def test_l2_to_l3_move_all_layers():
    n = _check_moves(None, 20)
    print(f"L2->L3 property: {n} moves checked")


def test_t1_equivalent_mapping_same_energy():
    """A T > 1 mapping and its T = 1 equivalent (L2 x L3, L1, L0) have equal energy and bits;
    PEs and weight copies differ by T, compute time per wave by T."""
    rng = random.Random(5)
    for path in sample_layers(12):
        spec = spec_for(path, "majority", passes=True)
        for _ in range(30):
            g = random_genome(spec, rng)
            h = list(g)
            for i in cm.pass_dims(spec.kernel):
                t = spec.triple_choices[i][g[i]]
                h[i] = spec.triple_index[i][(t[0] * t[3], t[1], t[2], 1)]
            a, b = evaluate_full(spec, g), evaluate_full(spec, h)
            T = a.counts.passes
            assert b.counts.passes == 1 and b.counts.n_pe == a.counts.n_pe * T
            assert b.counts.bits_filt == a.counts.bits_filt * T
            assert b.counts.bits_in == a.counts.bits_in
            if not spec.operands_are_activations:
                assert b.breakdown.total == a.breakdown.total


def test_pass_on_weighted_dim_rejected():
    with pytest.raises(ValueError):
        cm.layer_counts("conv2d", [1, 4, 2, 2, 1, 1, 1],
                        [(1, 1, 1, 1), (2, 1, 1, 2), (2, 1, 1, 1), (2, 1, 1, 1), (1, 1, 1), (1, 1, 1), (1, 1, 1)],
                        (0, 0, 0, 0), stride=(1, 1), dilation=(1, 1), data_width=16)
    with pytest.raises(ValueError):   # GEMM: N is not weight-free
        cm.layer_counts("gemm", [2, 1, 2, 2, 2], [(1, 1, 1, 2), (1, 1, 1), (2, 1, 1), (2, 1, 1), (2, 1, 1)],
                        None, stride=(1, 1), dilation=(1, 1), data_width=16)


# --------------------------------------------------------------------------- #
# 3. Independent brute force over the loop nest                                #
# --------------------------------------------------------------------------- #

def _coords(bound, t, comb):
    """Every index of a dimension as (pass, pe, column, value). The layout is the T = 1 layout
    (L2 L3, L1, L0) with loop order ``comb`` (coefficients.comb_vectors; natural order for
    dims without an order gene); pass = the high part of its L2 index."""
    L2, L1, L0 = t[0], t[1], t[2]
    L3 = t[3] if len(t) == 4 else 1
    L2p = L2 * L3
    if comb is None:
        c0, c1, c2 = 1, L0, L1 * L0
    else:
        c0, c1, c2 = comb_vectors(L2p, L1, L0)[comb]
    out = []
    for i2p in range(L2p):
        for i1 in range(L1):
            for i0 in range(L0):
                v = i2p * c2 + i1 * c1 + i0 * c0
                out.append((i2p // L2, i2p % L2, i1, v))
    assert sorted(o[3] for o in out) == list(range(bound))
    return out


def brute_conv(problem, tuples, combs, stride=(1, 1), dil=(1, 1)):
    """Distinct inputs / weights / outputs per (pass, PE, column) of a conv2d mapping."""
    N, K, P, Q, C, R, S = problem
    order = {2: combs[0], 3: combs[1], 5: combs[2], 6: combs[3]}
    cs = [_coords(problem[d], tuples[d], order.get(d)) for d in range(7)]
    ins, wts, outs = {}, {}, {}
    for n_, k_, p_, q_, c_, r_, s_ in itertools.product(*cs):
        pas = (n_[0], p_[0], q_[0])
        pe = (n_[1], k_[1], p_[1], q_[1], c_[1], r_[1], s_[1])
        col = (n_[2], k_[2], p_[2], q_[2], c_[2], r_[2], s_[2])
        key = (pas, pe, col)
        h = p_[3] * stride[0] + r_[3] * dil[0]
        w = q_[3] * stride[1] + s_[3] * dil[1]
        ins.setdefault(key, set()).add((n_[3], c_[3], h, w))
        wts.setdefault(key, set()).add((k_[3], c_[3], r_[3], s_[3]))
        outs.setdefault(key, set()).add((n_[3], k_[3], p_[3], q_[3]))
    return ins, wts, outs


CASES = [
    ([1, 2, 4, 6, 2, 3, 3], [(1, 1, 1, 1), (2, 1, 1), (1, 1, 2, 2), (2, 1, 1, 3), (1, 1, 2), (1, 1, 3), (1, 3, 1)], (0, 3, 2, 3)),
    ([2, 2, 6, 4, 1, 3, 1], [(1, 1, 1, 2), (1, 2, 1), (1, 3, 1, 2), (2, 1, 2, 1), (1, 1, 1), (1, 1, 3), (1, 1, 1)], (1, 4, 5, 0)),
    ([1, 3, 8, 8, 2, 2, 2], [(1, 1, 1, 1), (3, 1, 1), (2, 1, 2, 2), (1, 2, 2, 2), (2, 1, 1), (1, 1, 2), (1, 2, 1)], (2, 0, 1, 4)),
]


@pytest.mark.parametrize("problem,tuples,combs", CASES)
def test_brute_force_passes(problem, tuples, combs):
    D = 16
    ins, wts, outs = brute_conv(problem, tuples, combs)
    c = cm.layer_counts("conv2d", problem, tuples, combs, stride=(1, 1), dilation=(1, 1), data_width=D)
    T = c.passes
    assert T > 1
    # weight-stationary: a (PE, column) needs the same weights in every pass
    by_slot = {}
    for (pas, pe, col), w in wts.items():
        by_slot.setdefault((pe, col), []).append(frozenset(w))
    assert len(by_slot) == c.n_pe * c.col_pe
    assert all(len(set(v)) == 1 and len(v) == T for v in by_slot.values())
    # stored weights = the model's bits_filt (T times fewer than the T = 1 equivalent)
    assert sum(len(v[0]) for v in by_slot.values()) * D == c.bits_filt
    # outputs and inputs over all passes: what the model counts (inputs: tau is exact or an
    # upper bound, Appendix A), and identical to the T = 1 equivalent mapping
    assert sum(len(v) for v in outs.values()) * D == c.bits_out
    assert sum(len(v) for v in ins.values()) * D <= c.bits_in
    t1 = [(t[0] * t[3], t[1], t[2]) if len(t) == 4 else t for t in tuples]
    ins1, _w1, outs1 = brute_conv(problem, t1, combs)
    c1 = cm.layer_counts("conv2d", problem, t1, combs, stride=(1, 1), dilation=(1, 1), data_width=D)
    assert sum(len(v) for v in ins1.values()) == sum(len(v) for v in ins.values())
    assert sum(len(v) for v in outs1.values()) == sum(len(v) for v in outs.values())
    assert (c1.bits_in, c1.bits_out, c1.bits_filt, c1.n_pe) == (c.bits_in, c.bits_out, c.bits_filt * T, c.n_pe * T)


# --------------------------------------------------------------------------- #
# 4. Hand-computed example: ResNet50 layer 9 (paper.md section 3)              #
# --------------------------------------------------------------------------- #

def test_resnet50_layer9_example():
    """56 x 56 outputs. A T = 1 mapping with N0 P0 Q0 = 1 that spreads P and Q over 56 x 56 PE
    groups stores each weight 3,136 times; T = 7 on Q (7 x 8) stores it 448 times, uses 7x fewer
    PEs, and on SIM-DRAM (8,192 concurrent PEs) 7 passes x 1 wave = 7 waves today."""
    f = [p for p in all_layers() if "resnet50" in p]
    path = next(p for p in f if load_problem_mlir(p).problem[2:4] == [56, 56]
                and load_problem_mlir(p).problem[5] == 3)
    spec = spec_for(path, "majority", passes=True)
    N, K, P, Q, C, R, S = spec.problem
    assert (P, Q, R, S) == (56, 56, 3, 3)
    # T = 1 as in paper.md section 3: 56 x 56 groups of 18 PEs (K: 2, R: 3, S: 3) = 56,448 PEs
    assert (K, C) == (64, 64)
    base = [(1, 1, 1, 1), (2, 32, 1), (56, 1, 1, 1), (56, 1, 1, 1), (1, 1, C), (3, 1, 1), (3, 1, 1)]
    passed = list(base)
    passed[3] = (8, 1, 1, 7)
    combs = (0, 0, 0, 0)
    kw = dict(stride=spec.stride, dilation=spec.dilation, data_width=16)
    a = cm.layer_counts("conv2d", spec.problem, base, combs, **kw)
    b = cm.layer_counts("conv2d", spec.problem, passed, combs, **kw)
    copies_a = a.bits_filt // a.unique_filt_bits
    copies_b = b.bits_filt // b.unique_filt_bits
    assert (copies_a, copies_b) == (3136, 448)
    assert a.n_pe == 7 * b.n_pe and b.passes == 7
    hw = spec.hw
    ea, eb = cm.evaluate(a, hw), cm.evaluate(b, hw)
    assert ea.total == eb.total
    assert (a.n_pe, b.n_pe, hw.concurrent_pes) == (56448, 8064, 8192)
    assert eb.t_compute == ea.t_compute       # 7 waves today = 7 passes x 1 wave
