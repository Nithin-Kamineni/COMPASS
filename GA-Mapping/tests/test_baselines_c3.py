"""Session C3 baselines (P6c): HEUR gap rule, CIMWise, PIM-DL (PACT'21), TriCIM allocator.
Run (TriCIM's BO needs scikit-learn: ``ml python/3.10``): python3 -m pytest -q tests/test_baselines_c3.py"""
from __future__ import annotations

import glob
import itertools
import json
import math
import os
import random
import sys
import tempfile
from dataclasses import replace
from types import SimpleNamespace

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import layer_baselines as lb  # noqa: E402
from Genetic_Algorithm import allocator as al  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm.baselines import cimwise, heur, pimdl, tricim_alloc  # noqa: E402
from Genetic_Algorithm.baselines import import_optipim as imp  # noqa: E402
from Genetic_Algorithm.baselines import search_common as sc  # noqa: E402
from Genetic_Algorithm.ga_optimizer import decode_genome, evaluate_full  # noqa: E402

EXP = cfg.load_experiment()
NN = os.path.join(ROOT, "nn_models")
CONV = os.path.join(NN, "resnet50/single_layers/65536banks/layerinfo.resnet50.l22.conv22.linalg.mlir")
FC = os.path.join(NN, "vgg16/single_layers/65536banks/layerinfo.vgg16.l15.fc2.linalg.mlir")
DW = os.path.join(NN, "mobilenet_v2/single_layers/65536banks/009_mobilenet_v2_features_3_conv_2.mlir")
TRACES = os.path.abspath(os.path.join(ROOT, "..", "..", "ESO", "Baselines", "OptiPIM", "baseline_mappings"))
if not os.path.isdir(TRACES):
    TRACES = os.path.abspath(os.path.join(ROOT, "..", "Baselines", "OptiPIM", "baseline_mappings"))


# ------------------------------------------------------------------ HEUR (P6c-4)

def _trace_match(variant, fill=None):
    """(traces, exact matches) of the rule against every shipped simdram trace of ``variant``."""
    n = ok = 0
    for p in glob.glob(os.path.join(TRACES, variant, "simdram_baseline", "*", "0.trace")):
        txt = open(p).read()
        t = imp.parse_trace_file(txt)
        mine = heur.trace_text(t["problem"], t["kernel"], variant)
        a, b = imp.trace_to_result(txt, "m", "l"), imp.trace_to_result(mine, "m", "l")
        pm = imp.parse_trace_file(mine)
        n += 1
        ok += pm["triples"] == t["triples"] and pm["coeffs"] == t["coeffs"] and a.combs == b.combs
    return n, ok


@pytest.mark.skipif(not os.path.isdir(TRACES), reason="OptiPIM repo not cloned")
@pytest.mark.parametrize("variant", ["heuristic_1", "heuristic_2"])
def test_heur_rule_reproduces_every_shipped_trace(variant):
    n, ok = _trace_match(variant)
    assert n == 368 and ok == n


@pytest.mark.skipif(not os.path.isdir(TRACES), reason="OptiPIM repo not cloned")
def test_heur_rule_mutant_fails(monkeypatch):
    """Mutation: heuristic_1 with heuristic_2's fill order no longer reproduces the traces."""
    monkeypatch.setitem(heur.FILL, ("conv2d", "heuristic_1"), heur.FILL[("conv2d", "heuristic_2")])
    n, ok = _trace_match("heuristic_1")
    assert ok < n - 50


def test_heur_greedy_is_prime_prefix_not_largest_divisor():
    assert heur.greedy(112, 36) == 16          # 2*2*2*2, then 7 does not fit (28 would)
    assert heur.greedy(784, 512) == 112
    tri, order = heur.rule([1, 144, 56, 56, 1, 3, 3], "conv2d", "heuristic_1")
    assert tri[1] == (16, 9, 1)                 # depthwise channels in the K slot: 16 of 32 banks
    assert order[2][:2] == ["N", "K"]


@pytest.mark.skipif(not os.path.isdir(TRACES), reason="OptiPIM repo not cloned")
def test_heur_gap_layers_get_rule_rows():
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "h.jsonl")
        imp.import_heur(TRACES, "heuristic_1", cfg.ARCH, out)
        rows = [json.loads(x) for x in open(out)]
    mb = [r for r in rows if r["model"] in ("mobilenet_v2", "efficientnet_b0")]
    assert len(mb) == 103 and all(r["status"] == "ok" and r["heur_trace"].startswith("rule") for r in mb)
    assert sum(r["heur_trace"].startswith("rule") for r in rows) == 107
    assert all(r["status"] == "ok" for r in rows)


# ------------------------------------------------------------------ CIMWise (P6c-1)

def _cimwise(path, sub, budget, seed, mod=cimwise):
    s = replace(lb.spec_for(path, sub, EXP, 8), objective=mod.OBJECTIVE)
    fit = sc.BudgetFitness(s, budget)
    try:
        mod.search(s, fit, random.Random(seed))
    except sc.Exhausted:
        pass
    g, f = min(fit.cache.items(), key=lambda kv: kv[1])
    return s, fit, list(g), f


def test_cimwise_point_budget_seed_and_no_passes():
    s, fit, g, f = _cimwise(CONV, "majority", 3000, 1)
    assert not s.passes and all(len(t) == 3 for t in decode_genome(s, g)[0])
    assert fit.evals <= 3000
    ev = evaluate_full(s, g)
    assert ev.feasible and ev.fitness == f
    rec = lb.record(s, g)
    assert rec["energy_pj"] == ev.breakdown.total and rec["capacity_pes"] == ev.counts.n_pe
    assert _cimwise(CONV, "majority", 3000, 1)[2] == g          # same seed, same result
    s2, fit2, g2, f2 = _cimwise(FC, "magic", 2000, 0)          # GEMM: inner moves are L1/L0 only
    assert evaluate_full(s2, g2).feasible and fit2.evals <= 2000


def test_cimwise_moves_partition_the_genome():
    s = lb.spec_for(CONV, "majority", EXP, 8)
    rng = random.Random(3)
    g = [0] * len(s.problem) + [0, 0, 0, 0]
    g = [s.triple_index[d][(1, b, 1)] for d, b in enumerate(s.problem)] + [0, 0, 0, 0]
    for k in range(200):
        h = cimwise.inner_move(s, g, k, rng)
        if h is None:
            continue
        t0, t1 = decode_genome(s, g)[0], decode_genome(s, h)[0]
        assert [a[0] for a in t0] == [a[0] for a in t1]           # inner never touches L2
        h = cimwise.outer_move(s, g, rng)
        t1 = decode_genome(s, h)[0]
        assert h[len(s.problem):] == g[len(s.problem):]            # outer never touches loop orders
        assert sum(a[0] != b[0] for a, b in zip(t0, t1)) == 1      # one dimension's L2 changes


def test_cimwise_inner_search_is_live(monkeypatch):
    """The inner SA makes moves and some of them are accepted (it is not a no-op), and the best
    mapping found does not rely on the initial loop orders only."""
    made, accepted = [0], [0]
    real_inner, real_accept = cimwise.inner_move, cimwise._accept

    def inner(spec, g, k, rng):
        h = real_inner(spec, g, k, rng)
        made[0] += h is not None
        return h
    monkeypatch.setattr(cimwise, "inner_move", inner)
    _s, _f, g, f = _cimwise(CONV, "majority", 4000, 2)
    assert made[0] > 1000
    # mutation: an inner SA that never moves loses the loop-order search: the stored best then
    # always has the initial genome's order genes or ones reached by no move at all
    monkeypatch.setattr(cimwise, "inner_move", lambda spec, g_, k, rng: None)
    s, fit, g2, f2 = _cimwise(CONV, "majority", 4000, 2)
    orders = {tuple(k[len(s.problem):]) for k in fit.cache}
    assert len(orders) == 1


# ------------------------------------------------------------------ PIM-DL (P6c-3)

def test_pimdl_candidates_follow_families():
    s = lb.spec_for(CONV, "majority", EXP)
    cs = dict(pimdl.candidates(s))
    assert "OUT-1" in cs and "IN-2" in cs
    out1 = decode_genome(s, cs["OUT-1"])[0]
    assert [t[2] for t in out1] == [1] * 7                          # fully parallel
    for lab, g in cs.items():
        ev = evaluate_full(s, g)
        assert ev.feasible and ev.counts.rows_needed <= s.hw.num_row
        assert ev.counts.col_pe <= s.hw.num_col
        tri = decode_genome(s, g)[0]
        fold = set(pimdl.FOLD[("conv2d", lab.split("-")[0])])
        assert all(t[2] == 1 for d, t in enumerate(tri) if d not in fold)   # only family dims folded
        assert decode_genome(s, g)[1] == (2, 2, 2, 2)


def test_pimdl_mckp_is_exact():
    rng = random.Random(5)
    for _ in range(300):
        L = rng.randint(1, 4)
        layers = [[(rng.randint(1, 9), rng.randint(1, 30) * 1.0, rng.random()) for _ in range(rng.randint(1, 3))]
                  for _ in range(L)]
        cap = rng.randint(3, 25)
        best = None
        for ch in itertools.product(*[range(len(o)) for o in layers]):
            pe = sum(layers[l][j][0] for l, j in enumerate(ch))
            if pe > cap:
                continue
            k = (sum(layers[l][j][1] for l, j in enumerate(ch)), sum(layers[l][j][2] for l, j in enumerate(ch)))
            best = k if best is None or k < best else best
        r = pimdl.mckp(layers, cap)
        if best is None:
            assert r is None
        else:
            assert r[0] == pytest.approx(best[0]) and r[1] == pytest.approx(best[1])


def test_pimdl_plan_static_and_hybrid():
    hw = SimpleNamespace(max_pe=10, pes_per_bank=4, num_channels=2, ch_bw=1.0, array_write_bw_per_bank=1.0,
                         weight_load_banks="packed")  # plan logic under the pre-C5 bank rule
    p = lambda pe, e, lab: dict(pe=pe, energy=e, latency=1.0, e_filt_once=100.0, host_bits=2.0, array_bits=4.0, label=lab)
    st = pimdl.plan([[p(4, 5.0, "a"), p(8, 3.0, "b")], [p(5, 5.0, "c")]], hw)
    assert st["mode"] == "static" and st["choice"] == ["a", "c"] and st["energy"] == 10.0
    hy = pimdl.plan([[p(8, 3.0, "b")], [p(6, 5.0, "c")]], hw)       # 14 > 10 PEs: two groups
    assert hy["mode"] == "hybrid" and hy["groups"] == [[0, 1], [1, 2]]
    assert hy["energy"] == 3.0 + 5.0 + 200.0                       # every group's weights each inference
    # loads: host 2 bits / (2 ch x 1) + 4 bits / (banks x 1): 8 PEs -> 2 banks, 6 PEs -> 2 banks
    assert hy["latency"] == pytest.approx(2.0 + (1.0 + 2.0) * 2)


# ------------------------------------------------------------------ TriCIM (P6c-2)

def _pt(pe, e, lat=1.0, ef=10.0, passes=1):
    return al.Point(energy=e, energy_reload=e + ef, pe=pe, latency=lat, t_io=0.0, t_compute=lat, e_filt=ef,
                    bits_filt=2.0, array_bits=4.0, passes=passes)


def test_pimdl_hybrid_chooses_layouts_on_energy_plus_load():
    """Review finding: in a hybrid plan every group reloads, so a layout with less replication
    (smaller weight load) wins even at a slightly higher energy per inference."""
    hw = SimpleNamespace(max_pe=10, pes_per_bank=4, num_channels=2, ch_bw=1.0, array_write_bw_per_bank=1.0,
                         weight_load_banks="packed")  # plan logic under the pre-C5 bank rule
    p = lambda pe, e, ef, lab: dict(pe=pe, energy=e, latency=1.0, e_filt_once=ef, host_bits=2.0, array_bits=4.0, label=lab)
    r = pimdl.plan([[p(6, 10.0, 100.0, "copy"), p(6, 11.0, 1.0, "lean")], [p(6, 5.0, 1.0, "c")]], hw)
    assert r["mode"] == "hybrid" and r["choice"] == ["lean", "c"] and r["energy"] == 11.0 + 1.0 + 5.0 + 1.0


def test_tricim_bo_samples_meet_the_sum_limit():
    pytest.importorskip("sklearn")
    seen = []
    f = lambda x: (seen.append(list(x)), sum((a - 7) ** 2 for a in x))[1]
    lo, hi = [2] * 40, [20] * 40
    x, fx, n = tricim_alloc._bo(f, lo, hi, 200, random.Random(0), calls=30)
    assert n == 30 and all(sum(v) <= 200 for v in seen) and len({tuple(v) for v in seen}) == 30


def test_tricim_greedy_and_layer_cost():
    x = tricim_alloc.greedy([2, 3, 1], [1.0, 1.0, 2.0], 20)
    assert sum(x) == 20 and all(a >= m for a, m in zip(x, [2, 3, 1]))
    c = tricim_alloc.LayerCost([_pt(4, 9.0), _pt(2, 10.0), _pt(8, 7.0), _pt(8, 6.0)], lambda p: (p.energy, p.latency))
    assert c.min_pe == 2 and c.at(1) is None and c.at(3).energy == 10.0 and c.at(100).energy == 6.0


def test_tricim_dfs_groupings_valid():
    rng = random.Random(1)
    for _ in range(50):
        L = rng.randint(1, 9)
        mins = [rng.randint(1, 5) for _ in range(L)]
        macs = [rng.randint(1, 100) * 1.0 for _ in range(L)]
        cap = rng.randint(5, 15)
        for gr in tricim_alloc.dfs_groupings(mins, macs, cap):
            assert gr[0][0] == 0 and gr[-1][1] == L
            assert all(a[1] == b[0] for a, b in zip(gr, gr[1:]))
            for i, j in gr:
                assert 1 <= j - i <= tricim_alloc.DFS_MAX_LAYERS
                assert j - i == 1 or sum(mins[i:j]) <= cap


def test_tricim_timeline_hand_example():
    """Two groups of one layer each on a 10-PE chip, 6 and 8 PEs. Load of a layer: host 2 bits /
    (1 ch x 1) = 2 + 4 array bits / (banks x 1). Layer 0: banks ceil(6/4) = 2 -> load 2 + 2 = 4,
    compute 4..5. Layer 1 needs 8 PEs, 4 idle: waits for layer 0 to end (5), banks 2 -> load
    5..9, compute 9..12."""
    hw = SimpleNamespace(pes_per_bank=4, num_channels=1, ch_bw=1.0, array_write_bw_per_bank=1.0, weight_load_banks="packed")
    pts = [_pt(6, 1.0, lat=1.0), _pt(8, 1.0, lat=3.0)]
    assert tricim_alloc.timeline([[0, 1], [1, 2]], [6, 8], pts, hw, 10) == pytest.approx(12.0)
    # 4 PEs fit the 4 idle ones: no wait, the load starts when the link is free (4), 1 bank ->
    # 2 + 4 = 6 -> 4..10, compute 10..13 (it would be 5 + 6 + 3 = 14 if it waited for layer 0)
    assert tricim_alloc.timeline([[0, 1], [1, 2]], [6, 4], [pts[0], _pt(4, 1.0, lat=3.0)], hw, 10) == pytest.approx(13.0)


def test_tricim_plan_uses_only_T1_points_and_is_seeded():
    pytest.importorskip("sklearn")
    hw = SimpleNamespace(max_pe=64, pes_per_bank=8, num_channels=1, ch_bw=1.0, array_write_bw_per_bank=1.0, weight_load_banks="packed")
    layers = [[_pt(4, 10.0), _pt(16, 8.0), _pt(2, 1.0, passes=4)], [_pt(8, 5.0), _pt(32, 4.0)]]
    r = tricim_alloc.plan(layers, [1.0, 1.0], hw, seed=0)
    assert r["mode"] == "model-stationary" and r["energy"] == 12.0      # the T = 4 point is never used
    assert tricim_alloc.plan(layers, [1.0, 1.0], hw, seed=0) == r
    small = SimpleNamespace(max_pe=20, pes_per_bank=8, num_channels=1, ch_bw=1.0, array_write_bw_per_bank=1.0, weight_load_banks="packed")
    r2 = tricim_alloc.plan([[_pt(12, 1.0)], [_pt(12, 1.0)]], [1.0, 1.0], small, seed=0)
    assert r2["mode"] == "layer-stationary" and r2["energy"] == 2 * (1.0 + 10.0)


def test_tricim_template_weights_once_then_duplicate_q_then_p():
    """CiMLoop template (spatial_map_all_weights_Q): reduction in the column, [M, C] in the columns,
    every weight on exactly one PE at min_pe, spare tiles duplicate Q first, then P; the rest of the
    output positions run over time (L3), so energy does not depend on the tiles."""
    from Genetic_Algorithm.ga_optimizer import with_passes
    s = with_passes(lb.spec_for(CONV, "majority", EXP), True)
    c = tricim_alloc.TemplateCost(s)
    tri = decode_genome(s, c.genome(c.min_pe))[0]
    assert [t[2] for t in tri][:4] == [1, 1, 1, 1]                 # one output (N,K,P,Q) per column
    assert evaluate_full(s, c.genome(c.min_pe)).counts.bits_filt == evaluate_full(s, c.genome(c.min_pe)).counts.unique_filt_bits
    assert tri[2][3] * tri[3][3] == 28 * 28                         # all output positions over time
    t4 = decode_genome(s, c.genome(4 * c.min_pe))[0]
    assert t4[3][0] == 4 and t4[2][0] == 1                          # Q duplicated before P
    assert c.genome(c.min_pe - 1) is None
    assert c.at(c.min_pe).energy == pytest.approx(c.at(1 << 20).energy)
    assert c.at(1 << 20).latency < c.at(c.min_pe).latency
