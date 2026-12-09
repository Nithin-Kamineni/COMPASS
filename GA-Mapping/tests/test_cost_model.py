"""Cost-model tests (rev1 P1). Run from GA-Mapping/:  python3 -m pytest -q tests"""
from __future__ import annotations

import glob
import importlib.util
import math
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
    apply_arch_from_file, decode_genome, load_problem_mlir, random_genome, spec_counts,
    genome_trace,
)
from Genetic_Algorithm.trace_simdram import parse_trace_to_layout_inputs  # noqa: E402

ARCH = os.path.join(ROOT, "data_config", "dram.json")


def hw(**over):
    base = dict(
        substrate="majority", data_width=16, num_row=240, num_col=256, num_channels=8,
        banks_per_channel=32, pes_per_bank=4096, concurrent_pes_per_bank=4096,
        e_mul=1000.0, e_add=100.0, l_mul=50.0, l_add=10.0, e_host_bit=4.0, e_local_bit=1.0,
        e_array_write_bit=0.5, ch_bw=256.0, input_buffer=False,
    )
    base.update(over)
    return cm.Hardware(**base)


def exact_distinct(n_out, n_tap, a_out, a_tap):
    return len({a_out * p + a_tap * r for p in range(n_out) for r in range(n_tap)})


# --------------------------- A1: input reuse ------------------------------ #

def test_appendix_sanity_case():
    # s = d = 1, spatial loops innermost (alpha = 1): P0 + R0 - 1
    for P0 in range(1, 9):
        for R0 in range(1, 8):
            assert cm.tau(P0, R0, 1, 1) == P0 + R0 - 1


def test_tau_is_appendix_formula_and_upper_bound():
    rng = random.Random(1)
    for _ in range(3000):
        n_out, n_tap = rng.randint(1, 12), rng.randint(1, 7)
        a_out, a_tap = rng.choice([1, 2, 3, 4, 6, 8, 12]), rng.choice([1, 2, 3, 5, 7])
        t = cm.tau(n_out, n_tap, a_out, a_tap)
        g = math.gcd(a_out, a_tap)
        assert t == min(n_out * n_tap, (a_out * (n_out - 1) + a_tap * (n_tap - 1)) // g + 1)
        ex = exact_distinct(n_out, n_tap, a_out, a_tap)
        assert t >= ex  # never under-counts the inputs a column must hold
        if a_out % a_tap == 0 or a_tap % a_out == 0:
            assert t == ex  # exact when one step divides the other (incl. all s=d=1 innermost)


def test_stride_and_dilation_enter_reuse():
    # stride 2, innermost: coordinates 2p + r, P0 = 4, R0 = 3 -> 0..8 -> 9
    assert cm.tau(4, 3, 2, 1) == 9
    # dilation 2: p + 2r, P0 = 4, R0 = 3 -> 0..7 -> 8
    assert cm.tau(4, 3, 1, 2) == 8
    # stride = kernel (no overlap): 3p + r -> 12 = P0 R0
    assert cm.tau(4, 3, 3, 1) == 12


def test_alpha_matches_trace_coefficients():
    """alpha_level0(comb) equals the level-0 coefficient the trace writer emits."""
    for (L2, L1, L0) in [(2, 3, 5), (4, 1, 7), (1, 1, 1), (3, 4, 2)]:
        for comb in range(6):
            assert cm.alpha_level0(comb, L2, L1) == comb_vectors(L2, L1, L0)[comb][0]


def _layers(n=12):
    fs = sorted(glob.glob(os.path.join(ROOT, "nn_models", "*", "single_layers", "65536banks", "*.mlir")))
    fs = [f for f in fs if "llama" not in f]
    rng = random.Random(0)
    return rng.sample(fs, n)


def test_counts_match_trace_and_pre_rev1_except_reuse():
    """Every count except N_col^in is unchanged from pre-rev1; alpha read from the trace."""
    old_src = subprocess.run(
        ["git", "show", "pre-rev1:GA-Mapping/Genetic_Algorithm/milp_analytical.py"],
        cwd=ROOT, capture_output=True, text=True,
    )
    if old_src.returncode != 0:
        pytest.skip("pre-rev1 tag not available")
    mod = types.ModuleType("old_milp")
    sys.modules["old_milp"] = mod
    exec(compile(old_src.stdout, "old_milp", "exec"), mod.__dict__)
    rng = random.Random(3)
    for path in _layers():
        spec = apply_arch_from_file(load_problem_mlir(path), ARCH, "majority")
        old_arch = mod.ArchAnalytical(num_row=240, num_col=256, sys_bandwidth=256, data_width=16,
                                      row_act=0, mul_lat=1, add_lat=1, mul_energy=1, add_energy=1)
        for _ in range(200):
            g = random_genome(spec, rng)
            c = spec_counts(spec, g)
            triples, combs = decode_genome(spec, g)
            if spec.kernel == "conv2d":
                _k, _l, _p, _d, cmap = parse_trace_to_layout_inputs(genome_trace(spec, g))
                old = mod.compute_conv2d_analytical(triples, old_arch, cmap)
                # alpha from the trace text == alpha from the genome
                for name, comb, t in (("P", combs[0], triples[2]), ("Q", combs[1], triples[3]),
                                      ("R", combs[2], triples[5]), ("S", combs[3], triples[6])):
                    assert cmap[f"Coeff_{name}0"] == cm.alpha_level0(comb, t[0], t[1])
            else:
                old = mod.compute_gemm_analytical(triples, old_arch)
                assert c.in_col == old.tmpnum_in_col
            assert c.n_pe == old.num_banks
            assert c.col_pe == old.num_col_pe
            assert c.n_mult == old.mul_operations
            assert c.n_red == old.red_operations
            assert c.fil_col == old.tmpnum_fil_col
            assert c.out_col == old.tmpnum_out_col
            if not spec.depthwise:
                assert c.n_mult * c.n_pe * c.col_pe == c.macs


def test_depthwise_counts():
    c = cm.layer_counts("conv2d", [1, 32, 8, 8, 1, 3, 3],
                        [(1, 1, 1), (1, 2, 16), (1, 4, 2), (1, 8, 1), (1, 1, 1), (1, 1, 3), (1, 1, 3)],
                        (3, 3, 3, 3), stride=(1, 1), dilation=(1, 1), data_width=16, depthwise=True)
    # inputs depend on the channel: in_col = N0 * K0 * tau_PR * tau_QS * C0
    assert c.in_col == 1 * 16 * (2 + 3 - 1) * (1 + 3 - 1) * 1
    assert c.fil_col == 16 * 3 * 3
    assert c.macs == 32 * 8 * 8 * 9 == c.n_mult * c.n_pe * c.col_pe
    assert c.unique_filt_bits == 32 * 9 * 16


def test_parsed_depthwise_and_transposed_layers():
    dw = load_problem_mlir(os.path.join(
        ROOT, "nn_models/mobilenet_v2/single_layers/65536banks/005_mobilenet_v2_features_2_conv_1_0.mlir"))
    assert dw.depthwise and dw.problem == [1, 96, 56, 56, 1, 3, 3] and dw.stride == (2, 2)
    up = load_problem_mlir(os.path.join(
        ROOT, "nn_models/unet/single_layers/65536banks/layerinfo.unet.l9u.upconv0.linalg.mlir"))
    # ConvTranspose2d(512, 256, k=2, s=2) on 14x14 = 1x1 conv with 4*256 outputs on 14x14
    assert up.problem == [1, 1024, 14, 14, 512, 1, 1]
    macs = math.prod(up.problem)
    assert macs == 28 * 28 * 256 * 512 * 1  # MACs of the transposed conv (one tap per output)
    qk = load_problem_mlir(os.path.join(
        ROOT, "nn_models/bert/single_layers/65536banks/layerinfo.bert.l1.fc1.linalg.mlir"))
    av = load_problem_mlir(os.path.join(
        ROOT, "nn_models/bert/single_layers/65536banks/layerinfo.bert.l2.fc2.linalg.mlir"))
    assert qk.operands_are_activations and av.operands_are_activations
    assert qk.problem == [12, 1, 128, 64, 128] and av.problem == [12, 1, 128, 128, 64]


# --------------------------- energy / latency ----------------------------- #

def test_hand_computed_layer():
    # 1x1 conv, N=1 K=4 P=2 Q=2 C=8 R=S=1; mapping: K split (2,2,1), C in L0 (1,1,8),
    # P (1,1,2), Q (2,1,1)
    triples = [(1, 1, 1), (2, 2, 1), (1, 1, 2), (2, 1, 1), (1, 1, 8), (1, 1, 1), (1, 1, 1)]
    c = cm.layer_counts("conv2d", [1, 4, 2, 2, 8, 1, 1], triples, (3, 3, 3, 3),
                        stride=(1, 1), dilation=(1, 1), data_width=16)
    assert (c.n_pe, c.col_pe) == (4, 2)
    assert c.out_col == 2 and c.fil_col == 8 and c.in_col == 2 * 8
    assert c.n_mult == 16 and c.n_red == 2 * 7
    assert c.rows_needed == (16 + 8 + 2) * 16
    h = hw()
    b = cm.evaluate(c, h)
    bits_in = 4 * 2 * 16 * 16
    bits_out = 4 * 2 * 2 * 16
    assert b.e_in == pytest.approx(bits_in * (4.0 + 0.5))
    assert b.e_out == pytest.approx(bits_out * 4.0)
    # per-lane energies, charged on all 256 columns of each PE (DRAM row activation)
    assert b.e_mul == pytest.approx(16 * 4 * 256 * 1000.0)
    assert b.e_red == pytest.approx(14 * 4 * 256 * 100.0)
    b2 = cm.evaluate(c, hw(compute_per_active_column=True))   # MAGIC: only the 2 used columns
    assert b2.e_mul == pytest.approx(16 * 4 * 2 * 1000.0)
    assert b.e_filt_once == pytest.approx(4 * 2 * 8 * 16 * (4.0 + 0.5))
    assert b.total == pytest.approx(b.e_in + b.e_out + b.e_mul + b.e_red)
    assert b.t_io == pytest.approx((bits_in + bits_out) / (4 * 256.0))  # 4 PEs -> 4 channels
    assert b.t_compute == pytest.approx(16 * 50.0 + 14 * 10.0)


def test_buffer_charges_unique_bits_on_host_link():
    triples = [(1, 1, 1), (2, 2, 1), (1, 1, 2), (2, 1, 1), (1, 1, 8), (1, 1, 1), (1, 1, 1)]
    c = cm.layer_counts("conv2d", [1, 4, 2, 2, 8, 1, 1], triples, (3, 3, 3, 3),
                        stride=(1, 1), dilation=(1, 1), data_width=16)
    h = hw(input_buffer=True)
    b = cm.evaluate(c, h)
    assert c.unique_in_bits == 8 * 2 * 2 * 16
    assert b.e_in == pytest.approx(c.unique_in_bits * (4.0 - 1.0) + c.bits_in * (1.0 + 0.5))
    assert cm.evaluate(c, hw(input_buffer=False)).e_in > b.e_in


def test_io_time_never_below_channel_cap():
    """Adding PEs at fixed traffic cannot push I/O time below bits / (all channels x BW)."""
    h = hw()
    for n_pe in (1, 2, 8, 64, 4096):
        triples = [(1, 1, 1), (n_pe, 1, 1), (1, 1, 1), (1, 1, 1), (1, 1, 4), (1, 1, 1), (1, 1, 1)]
        c = cm.layer_counts("conv2d", [1, n_pe, 1, 1, 4, 1, 1], triples, (3, 3, 3, 3),
                            stride=(1, 1), dilation=(1, 1), data_width=16)
        b = cm.evaluate(c, h)
        assert b.t_io >= (c.bits_in + c.bits_out) / (h.num_channels * h.ch_bw) - 1e-9


def test_compute_waves_beyond_concurrency():
    h = hw(concurrent_pes_per_bank=1)   # 8 x 32 = 256 PEs at a time
    triples = [(1, 1, 1), (512, 1, 1), (1, 1, 1), (1, 1, 1), (1, 1, 2), (1, 1, 1), (1, 1, 1)]
    c = cm.layer_counts("conv2d", [1, 512, 1, 1, 2, 1, 1], triples, (3, 3, 3, 3),
                        stride=(1, 1), dilation=(1, 1), data_width=16)
    assert cm.evaluate(c, h).t_compute == pytest.approx(2 * (2 * 50.0 + 1 * 10.0))


def test_constraints():
    h = hw()
    triples = [(1, 1, 1), (1, 512, 1), (1, 1, 1), (1, 1, 1), (1, 1, 1), (1, 1, 1), (1, 1, 1)]
    c = cm.layer_counts("conv2d", [1, 512, 1, 1, 1, 1, 1], triples, (3, 3, 3, 3),
                        stride=(1, 1), dilation=(1, 1), data_width=16)
    v = cm.violations(c, h)
    assert v.col == pytest.approx(1.0) and not v.feasible
    c2 = cm.layer_counts("conv2d", [1, 1, 1, 1, 64, 1, 1],
                         [(1, 1, 1)] * 4 + [(1, 1, 64), (1, 1, 1), (1, 1, 1)], (3, 3, 3, 3),
                         stride=(1, 1), dilation=(1, 1), data_width=16)
    assert c2.rows_needed == (64 + 64 + 1) * 16 and cm.violations(c2, h).row > 0
    assert cm.violations(c, h, pe_budget=1).pe == pytest.approx(0.0)


def test_attention_operand_charged_per_inference():
    c = cm.layer_counts("gemm", [12, 1, 128, 64, 128],
                        [(12, 1, 1), (1, 1, 1), (1, 128, 1), (1, 1, 8), (128, 1, 1)], None,
                        stride=(1, 1), dilation=(1, 1), data_width=16,
                        operands_are_activations=True)
    b = cm.evaluate(c, hw())
    assert b.e_filt_once == 0.0 and b.e_act_operand > 0
    assert b.total == pytest.approx(b.e_in + b.e_out + b.e_mul + b.e_red + b.e_act_operand)


def test_weight_load_banks_knob():
    """C5: a baseline's weight copies are written by the banks its PEs occupy (spread, default) or by
    ceil(PEs / pes_per_bank) banks (packed, pre-C5)."""
    from dataclasses import replace
    from Genetic_Algorithm import cost_model as cm
    import os
    arch = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data_config", "dram.json")
    hw = cm.load_hardware(arch, "majority")
    assert hw.weight_load_banks in ("spread", "packed")
    sp, pk = replace(hw, weight_load_banks="spread"), replace(hw, weight_load_banks="packed")
    assert cm.weight_load_banks(6272, pk) == 2 and cm.weight_load_banks(6272, sp) == 196   # 32 PEs per bank
    assert cm.weight_load_banks(10 ** 6, sp) == 256 and cm.weight_load_banks(1, sp) == 1
    mg = replace(cm.load_hardware(arch, "magic"), weight_load_banks="spread")
    assert cm.weight_load_banks(6272, mg) == cm.weight_load_banks(6272, replace(mg, weight_load_banks="packed"))


def test_input_copy_time_knob():
    """C5: with input_copy_time the replicated input copies take bits_in / (banks x arrayWrite rate)
    of latency (banks the PEs occupy); energy is unchanged; off = pre-C5 latency."""
    import os
    from dataclasses import replace
    from Genetic_Algorithm import cost_model as cm
    arch = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data_config", "dram.json")
    hw = cm.load_hardware(arch, "majority")
    c = cm.layer_counts("conv2d", [1, 64, 56, 56, 64, 3, 3], [(1, 1, 1), (16, 1, 4), (1, 4, 14), (14, 4, 1),
                        (1, 4, 16), (1, 1, 3), (1, 1, 3)], (3, 3, 3, 3), stride=(1, 1), dilation=(1, 1), data_width=16)
    on = cm.evaluate(c, replace(hw, input_copy_time=True))
    off = cm.evaluate(c, replace(hw, input_copy_time=False))
    banks = min(256, -(-c.n_pe // 32))
    assert off.t_copy == 0.0 and off.latency == off.t_io + off.t_compute
    assert on.t_copy == c.bits_in / (banks * hw.array_write_bw_per_bank)
    assert on.latency == on.t_io + on.t_compute + on.t_copy and on.total == off.total
