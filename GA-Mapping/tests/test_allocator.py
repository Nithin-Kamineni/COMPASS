"""Allocator tests (rev1 P3): knapsack == brute force, sum constraint, pipelined <= sequential."""
from __future__ import annotations

import itertools
import os
import random
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from Genetic_Algorithm import allocator as al  # noqa: E402
from Genetic_Algorithm import cost_model as cm  # noqa: E402


def P(e, pe, f=0.0, t_io=1.0, t_c=10.0, bits=1000.0):
    return al.Point(energy=e, energy_reload=e + f, pe=pe, latency=t_io + t_c, t_io=t_io,
                    t_compute=t_c, e_filt=f, bits_filt=bits)


def brute(layers, cap):
    best = None
    for ch in itertools.product(*[range(len(c)) for c in layers]):
        if sum(layers[l][j].pe for l, j in enumerate(ch)) <= cap:
            v = sum(layers[l][j].energy for l, j in enumerate(ch))
            if best is None or v < best[0]:
                best = (v, ch)
    return best


def test_three_layer_toy_equals_brute_force():
    layers = [[P(10, 8), P(6, 16), P(3, 40)],
              [P(20, 4), P(9, 30)],
              [P(7, 10), P(5, 12), P(1, 60)]]
    for cap in (22, 30, 40, 50, 60, 80, 120):
        b = brute(layers, cap)
        for solver in ("dp", "ilp"):
            ch = al.mckp(layers, cap, solver=solver)
            if b is None:
                assert ch is None
                continue
            assert sum(layers[l][j].energy for l, j in enumerate(ch)) == pytest.approx(b[0])
            assert sum(layers[l][j].pe for l, j in enumerate(ch)) <= cap


def test_random_instances_dp_ilp_brute_agree():
    rng = random.Random(7)
    for _ in range(40):
        layers = [[P(rng.uniform(1, 100), rng.randint(1, 50)) for _ in range(rng.randint(1, 4))]
                  for _ in range(rng.randint(1, 5))]
        cap = rng.randint(5, 150)
        b = brute(layers, cap)
        dp = al.mckp(layers, cap, solver="dp")
        ilp = al.mckp(layers, cap, solver="ilp")
        if b is None:
            assert dp is None and ilp is None
        else:
            for ch in (dp, ilp):
                assert sum(layers[l][j].energy for l, j in enumerate(ch)) == pytest.approx(b[0])
                assert sum(layers[l][j].pe for l, j in enumerate(ch)) <= cap


def hw(pes_per_bank=4):
    return cm.Hardware(substrate="majority", data_width=16, num_row=240, num_col=256,
                       num_channels=1, banks_per_channel=4, pes_per_bank=pes_per_bank,
                       concurrent_pes_per_bank=pes_per_bank, e_mul=1, e_add=1, l_mul=1, l_add=1,
                       e_host_bit=4.0, e_local_bit=1.0, e_array_write_bit=0.0, ch_bw=100.0)


def test_resident_when_it_fits():
    h = hw()  # 16 PEs
    layers = [[P(5, 4), P(2, 8)], [P(4, 4), P(1, 8)]]
    plan = al.plan_model(layers, h, pipelined=True)
    assert plan.fits and plan.mode == "resident" and plan.pe_used <= 16 and plan.e_reload == 0
    assert plan.energy == pytest.approx(3.0)


def test_groups_pipelined_never_slower_and_constraints_hold():
    rng = random.Random(3)
    h = hw()  # 4 banks x 4 PEs
    for _ in range(30):
        layers = [[P(rng.uniform(1, 9), rng.choice([2, 4, 8]), f=rng.uniform(1, 5),
                     t_io=rng.uniform(1, 5), t_c=rng.uniform(1, 50), bits=rng.uniform(100, 5000))]
                  for _ in range(rng.randint(3, 8))]
        if sum(c[0].pe for c in layers) <= 16:
            continue
        seq = al.plan_model(layers, h, pipelined=False)
        pip = al.plan_model(layers, h, pipelined=True)
        for plan, pipelined in ((seq, False), (pip, True)):
            assert not plan.fits and len(plan.groups) >= 2
            assert plan.groups[0][0] == 0 and plan.groups[-1][1] == len(layers)
            assert all(a[1] == b[0] for a, b in zip(plan.groups, plan.groups[1:]))
            banks = [sum(-(-layers[l][0].pe // 4) for l in range(i, j)) for i, j in plan.groups]
            assert all(b <= 4 for b in banks)
            assert plan.energy == pytest.approx(sum(c[0].energy_reload for c in layers))
        # the pipelined plan's latency never exceeds its own groups run sequentially,
        # and equals it when no adjacent pair fits in disjoint banks (D19)
        assert pip.latency <= pip.latency_sequential + 1e-9
        banks = [sum(-(-layers[l][0].pe // 4) for l in range(i, j)) for i, j in pip.groups]
        if all(banks[k] + banks[(k + 1) % len(banks)] > 4 for k in range(len(banks))):
            assert pip.latency == pytest.approx(pip.latency_sequential)
