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


# --------------------------------------------------------------------------- #
# P3b: two-objective selection, max_T, fixed T                                 #
# --------------------------------------------------------------------------- #

def Q(e, pe, lat, T=1):
    return al.Point(energy=e, energy_reload=e, pe=pe, latency=lat, t_io=0.0, t_compute=lat,
                    e_filt=0.0, bits_filt=0.0, passes=T)


def brute_obj(layers, cap, objective, limit=None):
    best = None
    for ch in itertools.product(*[range(len(c)) for c in layers]):
        if sum(layers[l][j].pe for l, j in enumerate(ch)) > cap:
            continue
        e = sum(layers[l][j].energy for l, j in enumerate(ch))
        t = sum(layers[l][j].latency for l, j in enumerate(ch))
        if objective == "energy_then_latency":
            k = (e, t)
        elif objective == "tol":
            k = None
        elif objective == "latency_then_energy":
            k = (t, e)
        elif objective == "edp":
            k = (e * t,)
        else:
            if t > limit:
                continue
            k = (e, t)
        if best is None or k < best[0]:
            best = (k, ch)
    return best


def _toy(rng):
    """Layers whose points come in T-groups with equal energy (as pass variants do)."""
    layers = []
    for _ in range(rng.randint(2, 5)):
        c = []
        for _m in range(rng.randint(1, 2)):
            e = float(rng.randint(10, 60))
            pe0, lat0 = rng.randint(4, 40), float(rng.randint(5, 30))
            for T in (1, 2, 4)[: rng.randint(1, 3)]:
                c.append(Q(e, max(1, pe0 // T), lat0 * T if rng.random() < 0.7 else lat0, T))
        layers.append(c[:5])
    return layers


@pytest.mark.parametrize("objective", ["energy_then_latency", "latency_then_energy", "edp", "energy_under_latency"])
def test_select_equals_brute_force(objective):
    rng = random.Random({"energy_then_latency": 1, "latency_then_energy": 2, "edp": 3,
                         "energy_under_latency": 4}[objective])
    n = 0
    for it in range(500):
        layers = _toy(rng)
        cap = rng.randint(5, 120)
        limit = float(rng.randint(20, 200))
        b = brute_obj(layers, cap, objective, limit)
        for solver in (("dp", "ilp") if it < N_ILP else ("dp",)):
            ch = al.select(layers, cap, objective, limit, solver=solver)
            if b is None:
                assert ch is None
                continue
            assert ch is not None
            assert sum(layers[l][j].pe for l, j in enumerate(ch)) <= cap
            e, t = al._sums(layers, ch)
            if objective == "energy_then_latency":
                assert e == pytest.approx(b[0][0]) and t == pytest.approx(b[0][1])
            elif objective == "latency_then_energy":
                assert t == pytest.approx(b[0][0]) and e == pytest.approx(b[0][1])
            elif objective == "edp":
                assert e * t == pytest.approx(b[0][0])
            else:
                assert t <= limit + 1e-9 and e == pytest.approx(b[0][0]) and t == pytest.approx(b[0][1])
            n += 1
    assert n > 200


N_ILP = int(os.environ.get("ESO_ILP_TOYS", "25"))   # CBC calls are slow; the review run uses 500


def test_stage_two_never_raises_energy():
    rng = random.Random(8)
    for _ in range(N_ILP):
        layers = _toy(rng)
        cap = rng.randint(5, 120)
        ch = al.select(layers, cap, "energy_then_latency", solver="ilp")
        e1 = al.mckp(layers, cap, solver="ilp")
        if ch is None:
            assert e1 is None
            continue
        assert al._sums(layers, ch)[0] <= al._sums(layers, e1)[0] * (1 + 1e-9)


def test_max_T_and_fixed_T_equal_brute_force():
    rng = random.Random(9)
    for _ in range(500):
        layers = _toy(rng)
        cap = rng.randint(5, 120)
        mt = rng.choice([None, 1, 2, 4])
        ch, _ = al.solve_model(layers, cap, max_T=mt, solver="dp")
        sub = [[p for p in c if mt is None or p.passes <= mt] for c in layers]
        b = None if any(not c for c in sub) else brute_obj(sub, cap, "energy_then_latency")
        if b is None:
            assert ch is None
        else:
            assert all(mt is None or layers[l][j].passes <= mt for l, j in enumerate(ch))
            assert al._sums(layers, ch) == pytest.approx(b[0])
        # fixed: the smallest uniform T that fits, by brute force over T
        chf, tu = al.solve_model(layers, cap, t_mode="fixed", solver="dp")
        want = None
        for t in sorted({p.passes for c in layers for p in c}):
            r = []                       # independent of al.restrict
            for c in layers:
                ts = {p.passes for p in c}
                below = [x for x in ts if x <= t]
                u = max(below) if below else min(ts)
                r.append([p for p in c if p.passes == u])
            bb = brute_obj(r, cap, "energy_then_latency")
            if bb is not None:
                want = (t, bb[0])
                break
        if want is None:
            assert chf is None
        else:
            assert tu == want[0] and al._sums(layers, chf) == pytest.approx(want[1])


def test_plan_model_passes_fit_where_t1_does_not():
    """Two layers that need 2 x 60 PEs at T = 1 on a 64-PE chip fit with T = 2 at the same energy."""
    hw = cm.Hardware(substrate="magic", data_width=16, num_row=240, num_col=256, num_channels=1,
                     banks_per_channel=1, pes_per_bank=64, concurrent_pes_per_bank=64, e_mul=1, e_add=1,
                     l_mul=1, l_add=1, e_host_bit=1, e_local_bit=1, e_array_write_bit=0, ch_bw=1)
    layers = [[Q(10, 60, 5, 1), Q(10, 30, 10, 2)], [Q(20, 60, 5, 1), Q(20, 30, 10, 2)]]
    pl = al.plan_model(layers, hw, pipelined=True)
    assert pl.fits and pl.energy == 30 and pl.passes == [2, 2]
    pl1 = al.plan_model(layers, hw, pipelined=True, max_T=1)
    assert not pl1.fits and pl1.passes == [1, 1]


def test_group_reload_includes_array_write_time():
    """A2-6: two groups on a 2-bank chip, sequential: step = latency + link + copies / (banks x rate)."""
    base = dict(substrate="majority", data_width=16, num_row=240, num_col=256, num_channels=1,
                banks_per_channel=2, pes_per_bank=10, concurrent_pes_per_bank=10, e_mul=1, e_add=1,
                l_mul=1, l_add=1, e_host_bit=1, e_local_bit=1, e_array_write_bit=0, ch_bw=100.0)
    def pt(pe):
        return al.Point(energy=1.0, energy_reload=2.0, pe=pe, latency=50.0, t_io=10.0, t_compute=40.0,
                        e_filt=1.0, bits_filt=1000.0, array_bits=8000.0)
    layers = [[pt(15)], [pt(15)]]       # each layer needs both banks -> 2 groups, no overlap
    hw0 = cm.Hardware(**base)
    hw1 = cm.Hardware(**base, array_write_bw_per_bank=20.0)
    p0 = al.plan_model(layers, hw0, pipelined=True)
    p1 = al.plan_model(layers, hw1, pipelined=True)
    assert not p0.fits and len(p1.groups) == 2
    # per step: 50 + 1000/100 (+ 8000 / (2 banks x 20) = 200 with the write rate)
    assert p0.latency == pytest.approx(2 * (50 + 10))
    assert p1.latency == pytest.approx(2 * (50 + 10 + 200))
    assert p1.t_array_write == pytest.approx(400)
    assert al.plan_model(layers, hw1, pipelined=False).latency >= p1.latency


def test_energy_tolerance_equals_brute_force():
    """energy_then_latency with a tolerance: least latency among selections within (1 + tol)
    of the minimum energy (user decision 2026-12-08)."""
    rng = random.Random(21)
    for it in range(400):
        layers = _toy(rng)
        cap = rng.randint(5, 120)
        tol = rng.choice([0.0, 0.01, 0.05, 0.2])
        sel = []
        for ch in itertools.product(*[range(len(c)) for c in layers]):
            if sum(layers[l][j].pe for l, j in enumerate(ch)) <= cap:
                sel.append(al._sums(layers, ch))
        for solver in (("dp", "auto", "ilp") if it < N_ILP else ("dp", "auto")):
            ch = al.select(layers, cap, "energy_then_latency", solver=solver, energy_tolerance=tol)
            if not sel:
                assert ch is None
                continue
            emin = min(e for e, _ in sel)
            want = min((l, e) for e, l in sel if e <= emin * (1 + tol) * (1 + 1e-12))
            e, l = al._sums(layers, ch)
            assert sum(layers[li][j].pe for li, j in enumerate(ch)) <= cap
            assert e <= emin * (1 + tol) * (1 + 1e-9) and l == pytest.approx(want[0])
