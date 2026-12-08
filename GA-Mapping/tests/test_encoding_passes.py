"""P3b genome encoding, repair and T-variants (weight-stationary passes, D20).

Run from GA-Mapping/:  python3 -m pytest -q tests/test_encoding_passes.py
"""
from __future__ import annotations

import json
import math
import os
import random
import subprocess
import sys
import tarfile
import io

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))

from Genetic_Algorithm import cost_model as cm  # noqa: E402
from Genetic_Algorithm.divisors import enumerate_quads, enumerate_triples  # noqa: E402
from Genetic_Algorithm.ga_optimizer import (  # noqa: E402
    GAConfig, evaluate_full, normalize_passes, pass_variants, random_genome, repair, run_ga,
    spec_counts,
)
from dataclasses import replace  # noqa: E402

from test_passes import REF_COMMIT, sample_layers, spec_for  # noqa: E402
from Genetic_Algorithm.ga_optimizer import load_problem_mlir  # noqa: E402

BENCH_LAYERS = [  # four of bench/ga_bench.py's 32 layers: conv 3x3 / 1x1, VGG conv, GEMM
    "resnet50/single_layers/65536banks/layerinfo.resnet50.l13.conv13.linalg.mlir",
    "mobilenet_v2/single_layers/65536banks/009_mobilenet_v2_features_3_conv_2.mlir",
    "vgg16/single_layers/65536banks/layerinfo.vgg16.l4.conv4.linalg.mlir",
    "bert/single_layers/65536banks/layerinfo.bert.l0.fc0.linalg.mlir",
]


def _bench_paths():
    return [os.path.join(ROOT, "nn_models", rel) for rel in BENCH_LAYERS]


def test_quads_products_and_max_T():
    for b in (1, 7, 12, 56, 128, 224):
        q = enumerate_quads(b)
        assert len(set(q)) == len(q)
        assert all(math.prod(t) == b for t in q)
        assert [t[:3] for t in q[:len(enumerate_triples(b))]] == enumerate_triples(b)
        for mt in (1, 2, 4, 8):
            qm = enumerate_quads(b, mt)
            assert all(t[3] <= mt for t in qm)
            assert set(qm) == {t for t in q if t[3] <= mt}
        # every factorisation into 4 levels appears
        n4 = sum(1 for a in range(1, b + 1) if b % a == 0 for x in range(1, b // a + 1) if (b // a) % x == 0
                 for y in range(1, b // a // x + 1) if (b // a // x) % y == 0)
        assert len(q) == n4


def test_l3_only_on_pass_dims_and_index_round_trip():
    for path in sample_layers(20):
        s = spec_for(path, "majority", passes=True, max_T=8)
        for i, opts in enumerate(s.triple_choices):
            four = len(opts[0]) == 4
            assert four == (i in cm.pass_dims(s.kernel))
            if four:
                assert all(t[3] <= 8 for t in opts)
            for j, t in enumerate(opts):
                assert s.triple_index[i][t] == j


def test_repair_resolves_pe_violation_with_passes_and_same_energy():
    rng = random.Random(2)
    n = 0
    for path in sample_layers(20):
        s = spec_for(path, "magic", passes=True)
        s = replace(s, pe_budget=max(1, s.hw.max_pe >> 8))
        for _ in range(40):
            g = random_genome(s, rng)
            v = cm.violations(spec_counts(s, g), s.hw, s.pe_budget)
            if not (v.pe > max(v.row, v.col) and v.pe > 0):
                continue
            # the first repair move on a PE violation is an L2 -> L3 move: energy unchanged
            e0 = evaluate_full(s, g).breakdown.total
            h = list(g)
            repair(s, h, random.Random(0), max_moves=1)
            ch = spec_counts(s, h)
            if ch.passes > spec_counts(s, g).passes:
                if not s.operands_are_activations:
                    assert evaluate_full(s, h).breakdown.total == e0
                n += 1
    assert n > 20


def test_repair_respects_max_T():
    """T > max_T is a violation (max_T knob); repair moves L3 factors back to L2, an L2 -> L3
    move never exceeds max_T, and the GA's result keeps T <= max_T."""
    rng = random.Random(4)
    fixed = 0
    for path in sample_layers(15):
        s = spec_for(path, "magic", passes=True, max_T=4)
        s = replace(s, pe_budget=max(1, s.hw.max_pe >> 10))
        for _ in range(30):
            g = random_genome(s, rng)
            t0 = spec_counts(s, g).passes
            repair(s, g, rng, max_moves=30)
            ev = evaluate_full(s, g)
            assert ev.feasible == (ev.viol.total == 0)
            if ev.feasible:
                assert ev.counts.passes <= 4
            assert (ev.counts.passes <= 4) or (ev.viol.t > 0)
    path = _bench_paths()[0]
    s = replace(spec_for(path, "magic", passes=True, max_T=4), pe_budget=1 << 14)
    g, f, _t, _m = run_ga(s, GAConfig(seed=0, generations=10))
    assert spec_counts(s, g).passes <= 4 and evaluate_full(s, g).feasible
    # a variant with T > 4 violates only max_T; repair brings it back
    over = [h for h in pass_variants(s, g, max_T=64) if spec_counts(s, h).passes > 4]
    assert over
    for h in over:
        assert evaluate_full(s, h).viol.t > 0
        repair(s, h, random.Random(1), max_moves=30)
        assert spec_counts(s, h).passes <= 4


def test_pass_variants_and_normalize():
    rng = random.Random(9)
    for path in sample_layers(15):
        s = spec_for(path, "majority", passes=True)
        s = replace(s, pe_budget=s.hw.max_pe >> 4)
        for _ in range(10):
            g = random_genome(s, rng)
            repair(s, g, rng)
            ev = evaluate_full(s, g)
            vs = pass_variants(s, g)
            assert list(g) in vs
            evs = [evaluate_full(s, h) for h in vs]
            assert len({e.counts.n_pe * e.counts.passes for e in evs}) == 1   # L2 x L3 kept
            if not s.operands_are_activations:
                assert all(e.breakdown.total == ev.breakdown.total for e in evs)
            if ev.feasible:
                h = normalize_passes(s, g)
                eh = evaluate_full(s, h)
                assert eh.feasible and eh.breakdown.latency <= ev.breakdown.latency
                best = min(e.breakdown.latency for e in evs if e.feasible)
                assert eh.breakdown.latency == best
            for h in pass_variants(s, g, max_T=2):
                assert spec_counts(s, h).passes <= 2


def test_passes_never_worse_energy_on_small_budget():
    """B contains A (T = 1): at a tight PE budget the GA with passes finds energy <= without."""
    for path in _bench_paths()[:2]:
        a = replace(spec_for(path, "majority"), pe_budget=1 << 12)
        b = replace(spec_for(path, "majority", passes=True), pe_budget=1 << 12)
        cfg = GAConfig(seed=0, generations=30)
        _g, fa, _t, _m = run_ga(a, cfg)
        _g, fb, _t, _m = run_ga(b, cfg)
        assert fb <= fa * 1.001


def _ref_package_dir():
    """Export rev1@REF_COMMIT's GA-Mapping/Genetic_Algorithm into the pytest cache dir."""
    out = os.path.join(ROOT, ".pytest_ref", REF_COMMIT)   # git-ignored
    if not os.path.exists(os.path.join(out, "Genetic_Algorithm", "ga_optimizer.py")):
        r = subprocess.run(["git", "archive", REF_COMMIT, "GA-Mapping/Genetic_Algorithm"],
                           cwd=os.path.dirname(ROOT), capture_output=True)
        if r.returncode != 0:
            pytest.skip(f"{REF_COMMIT} not available")
        os.makedirs(out, exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(r.stdout)) as tf:
            for m in tf.getmembers():
                if "/" not in m.name.rstrip("/"):
                    continue          # pax header, top directory
                m.name = m.name.split("/", 1)[1]
                tf.extract(m, out)
    return out


REF_SCRIPT = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
from Genetic_Algorithm.ga_optimizer import GAConfig, apply_arch_from_file, load_problem_mlir, run_ga, with_num_row
out = []
for path in json.loads(sys.argv[3]):
    for sub in ("magic", "majority"):
        for seed in (0, 1, 2):
            s = with_num_row(apply_arch_from_file(load_problem_mlir(path), sys.argv[2], sub), 240)
            g, f, _t, _m = run_ga(s, GAConfig(seed=seed, generations=15, population=256, elite=10))
            out.append([path, sub, seed, list(g), f])
print(json.dumps(out))
"""


def test_passes_off_ga_identical_to_rev1():
    ref = _ref_package_dir()
    paths = _bench_paths()
    r = subprocess.run([sys.executable, "-c", REF_SCRIPT, ref, os.path.join(ROOT, "data_config", "dram.json"),
                        json.dumps(paths)], capture_output=True, text=True, cwd=ref)
    assert r.returncode == 0, r.stderr[-2000:]
    for path, sub, seed, g_ref, f_ref in json.loads(r.stdout.strip().splitlines()[-1]):
        s = spec_for(path, sub)
        g, f, _t, _m = run_ga(s, GAConfig(seed=seed, generations=15, population=256, elite=10))
        assert list(g) == g_ref and f == f_ref, (path, sub, seed)


def test_method_archive_takes_option_a_genomes():
    """Session C hand-off: a baseline's genome (no passes) is valid in the passes spec, evaluates
    identically there, and its archive holds it or a variant that is no worse in every axis."""
    from Genetic_Algorithm.ga_optimizer import method_archive
    rng = random.Random(12)
    for path in sample_layers(10):
        a, b = spec_for(path, "majority"), spec_for(path, "majority", passes=True)
        gs = []
        for _ in range(20):
            g = random_genome(a, rng)
            repair(a, g, rng)
            if evaluate_full(a, g).feasible:
                gs.append(g)
        for g in gs:
            assert evaluate_full(b, g).breakdown == replace(evaluate_full(a, g).breakdown)
        arc = method_archive(b, gs)
        for g in gs:
            e = evaluate_full(b, g)
            key = (e.breakdown.total, e.breakdown.total + e.breakdown.e_filt_once, e.counts.n_pe, e.breakdown.latency)
            assert any(all(x <= y for x, y in zip(v[:4], key)) for v in arc.values())


def test_normalize_never_raises_energy_on_attention():
    """Review finding (rule 5): attention GEMMs lose energy with more passes; normalize_passes
    must not trade that energy for latency."""
    paths = [p for p in sample_layers(None) if "bert" in p]
    rng = random.Random(3)
    att = [p for p in paths if load_problem_mlir(p).operands_are_activations][:3]
    assert att
    for path in att + paths[:2]:
        s = spec_for(path, "magic", passes=True)
        for _ in range(20):
            g = random_genome(s, rng)
            repair(s, g, rng)
            ev = evaluate_full(s, g)
            if not ev.feasible:
                continue
            h = normalize_passes(s, g)
            eh = evaluate_full(s, h)
            assert eh.fitness <= ev.fitness * (1 + 1e-12)
            assert eh.breakdown.latency <= ev.breakdown.latency or eh.fitness < ev.fitness


def test_factor_move_and_local_search_with_max_T():
    from Genetic_Algorithm.ga_optimizer import Fitness, factor_move, local_search
    rng = random.Random(1)
    for path in sample_layers(8):
        s = spec_for(path, "magic", passes=True, max_T=2)
        for _ in range(300):
            g = random_genome(s, rng)
            factor_move(s, g, rng)
            assert all(0 <= g[i] < len(s.triple_choices[i]) for i in range(len(s.problem)))
        g = random_genome(s, rng)
        repair(s, g, rng)
        local_search(s, g, Fitness(s, graded=True), rng, 200)


def test_niching_runs_and_is_off_by_default():
    """F15 knob: off by default (GAConfig().niching is False); with it on the GA still returns a
    feasible mapping and balanced elites come from several niches."""
    from Genetic_Algorithm.ga_optimizer import _balanced_elites, _niches
    assert GAConfig().niching is False
    path = _bench_paths()[0]
    s = spec_for(path, "majority", passes=True)
    for key in ("passes", "loop_order", "both"):
        g, f, _t, _m = run_ga(s, GAConfig(seed=0, generations=10, niching=True, niche_key=key))
        assert evaluate_full(s, g).feasible
    rng = random.Random(0)
    pop = [random_genome(s, rng) for _ in range(64)]
    fit = [evaluate_full(s, g).fitness for g in pop]
    ni = _niches(s, pop, fit, "both")
    el = _balanced_elites(ni, 10)
    assert len(el) == min(10, len(pop)) and len(set(el)) == len(el)
    assert len({tuple(_n) for _n in ni if set(_n) & set(el)}) >= min(len(ni), 2)
