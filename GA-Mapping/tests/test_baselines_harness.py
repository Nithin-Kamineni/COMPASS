"""P6a-4/6/7/8: re-scored imports (rule-2 points), the shared baseline harness, Random and the
Timeloop mapper. Run: python3 -m pytest -q tests/test_baselines_harness.py"""
from __future__ import annotations

import json
import math
import os
import random
import sys
from dataclasses import replace

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import fit_report as fr  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm import cost_model as cm  # noqa: E402
from Genetic_Algorithm.baselines import import_optipim as imp  # noqa: E402
from Genetic_Algorithm.baselines import random_map, search_common as sc, timeloop_mapper as tl  # noqa: E402
from Genetic_Algorithm.ga_optimizer import (archive_point, evaluate_full, pass_variants,  # noqa: E402
                                            spec_counts)

EXP = cfg.load_experiment()
NN = os.path.join(ROOT, "nn_models")
CONV = os.path.join(NN, "resnet50/single_layers/65536banks/layerinfo.resnet50.l22.conv22.linalg.mlir")
FC = os.path.join(NN, "vgg16/single_layers/65536banks/layerinfo.vgg16.l15.fc2.linalg.mlir")
# 5 OptiPIM bank-level layers for the hand check: 2 fit one subarray, 3 spread over v > 1
HAND = [("alexnet", "layerinfo.alexnet.l7.fc2.linalg.mlir"), ("vgg16", "layerinfo.vgg16.l15.fc2.linalg.mlir"),
        ("resnet50", "layerinfo.resnet50.l51.conv51.linalg.mlir"), ("bert", "layerinfo.bert.l28.fc28.linalg.mlir"),
        ("resnet50", "layerinfo.resnet50.l19.conv19.linalg.mlir")]


def spec_of(path, sub):
    return fr.layer_spec(path, sub, EXP)


def rows(sub):
    fn = os.path.join(ROOT, f"Results_rev1/optipim/bank_{sub}.jsonl")
    if not os.path.exists(fn):
        pytest.skip("re-scored OptiPIM JSONL missing (tools/rescore_imports.py import)")
    return {(r["model"], r["layer"]): r for r in map(json.loads, open(fn))}


# ----------------------------------------------------------------- P6a-4: rule-2 points

@pytest.mark.parametrize("sub", ["magic", "majority"])
def test_five_layers_by_hand_against_evaluate_full(sub):
    """Rule-2 point of the converted genome = evaluate_full of the genome + the copies computed
    here by hand from the published per-copy values; PEs = compute PEs x v."""
    R = rows(sub)
    d = cfg.dram()["substrates"][sub]
    for key in HAND:
        r = R[key]
        assert r["status"] == "ok"
        spec = spec_of(os.path.join(NN, key[0], "single_layers/65536banks", key[1]), sub)
        ev = evaluate_full(spec, r["genome"])
        n_pe, v = ev.counts.n_pe, r["vertical_spread"]
        e_hand = t_hand = 0.0
        for hop, n in r["intra_row_copies_per_pe"].items():
            if sub == "majority":
                lisa = d["LISA_copy"]
                e_bit = imp.lisa_interp(lisa["hops"], lisa["energy_uJ_per_row"], int(hop)) * 1e6 / 65536
                t_row = imp.lisa_interp(lisa["hops"], lisa["latency_ns"], int(hop))
                waves = math.ceil(n_pe / (8 * 32 * 32))
            else:
                e_bit = 2 * 7 / 1.2 / 384 + 2 * 20.7 / 1.2 / 256 + 0.0238 + 0.00032 + 0.0248 - (2 * 7 / 1.2 / 384 + 2 * 20.7 / 1.2 / 256) + 0.754
                t_row = 2 * 256 * math.ceil(n_pe / 256) / 460.8 + 2.2
                waves = 1
            e_hand += n * 256 * n_pe * e_bit
            t_hand += n * t_row * waves
        p = imp.rule2_point(spec, r["genome"], v, r["intra_row_copies_per_pe"], d, sub_rows=256)
        assert p is not None
        assert p[0] == pytest.approx(ev.breakdown.total + e_hand, rel=1e-4)   # e_bit rounded to 5 digits
        assert p[2] == n_pe * v == r["capacity_pes"]
        assert p[3] == pytest.approx(ev.breakdown.latency + t_hand, rel=1e-9)
        # the JSONL row (score()) agrees with the point
        assert p[0] == pytest.approx(r["energy_pj"], rel=1e-12)
        if v == 1:
            assert not r["intra_row_copies_per_pe"]
            assert p == archive_point(ev)              # no copies: exactly our scoring


def test_rule2_pass_variants_keep_energy():
    """Moving L2 factors of weight-free dims into L3: same energy (weight layer), capacity / T."""
    R = rows("majority")
    key = ("resnet50", "layerinfo.resnet50.l51.conv51.linalg.mlir")
    r = R[key]
    spec = spec_of(os.path.join(NN, key[0], "single_layers/65536banks", key[1]), "majority")
    d = cfg.dram()["substrates"]["majority"]
    p1 = imp.rule2_point(spec, r["genome"], r["vertical_spread"], r["intra_row_copies_per_pe"], d)
    vs = [h for h in pass_variants(spec, r["genome"]) if spec_counts(spec, h).passes > 1]
    assert vs
    for h in vs[:10]:
        p = imp.rule2_point(spec, h, r["vertical_spread"], r["intra_row_copies_per_pe"], d)
        T = spec_counts(spec, h).passes
        assert p[0] == pytest.approx(p1[0], rel=1e-12)
        assert p[2] * T == p1[2]
        assert p[9] == T


def test_rule2_infeasible_when_capacity_exceeded():
    spec = spec_of(CONV, "majority")
    d = cfg.dram()["substrates"]["majority"]
    g = [0] * len(spec.triple_choices) + [0, 0, 0, 0]
    n_pe = spec_counts(spec, g).n_pe
    assert imp.rule2_point(spec, g, spec.hw.max_pe // n_pe + 1, {1: 1.0}, d) is None


# ----------------------------------------------------------------- P6a-6: harness

def test_budget_fitness_stops_at_budget_and_cache_is_free():
    spec = spec_of(CONV, "magic")
    fit = sc.BudgetFitness(spec, 5)
    rng = random.Random(0)
    gs = [random_map.random_genome(spec, rng) for _ in range(5)]
    for g in gs:
        fit(g)
    assert fit.evals == 5
    fit(gs[0])                                     # cached: no new evaluation
    with pytest.raises(sc.Exhausted):
        fit(random_map.random_genome(spec, rng))
    assert fit.evals == 5


def test_split_budget():
    assert sc.split_budget(27, 13) == [3] + [2] * 12
    assert sum(sc.split_budget(4375936, 13)) == 4375936


@pytest.mark.parametrize("method", ["random_map", "timeloop_mapper"])
def test_method_run_is_deterministic_stores_true_points_and_respects_budget(method, tmp_path):
    spec = spec_of(CONV, "majority")
    a1, i1 = sc.run_method(method, spec, 13 * 400, 13, seed=3)
    a2, _ = sc.run_method(method, spec, 13 * 400, 13, seed=3)
    a3, _ = sc.run_method(method, spec, 13 * 400, 13, seed=4)
    assert a1 == a2
    assert a1 != a3
    assert i1["evals"] <= 13 * 400
    assert all(e <= 400 for e in i1["evals_per_budget"])
    fn = sc.write_archive(str(tmp_path / "x.json"), key="k", layer="l", sub="majority", archive=a1,
                          evals=i1["evals"], seconds=0.0, settings={}, provenance={})
    x = json.load(open(fn))
    for g, v in x["archive"]:
        assert tuple(v) == archive_point(evaluate_full(spec, g))   # the stored point is the model's


def test_load_archives_reads_a_baseline_file(tmp_path):
    spec = spec_of(FC, "magic")
    arc, info = sc.run_method("random_map", spec, 13 * 50, 13, seed=0)
    key = fr.shape_key(spec)
    sc.write_archive(str(tmp_path / sc.archive_name(key, "magic")), key=key,
                     layer=os.path.relpath(FC, ROOT), sub="magic", archive=arc, evals=info["evals"],
                     seconds=0.0, settings={}, provenance=cfg.provenance(EXP, spec.hw))
    pts = fr.load_archives(str(tmp_path), EXP)[(key, "magic")]
    assert sorted(p.genome for p in pts) == sorted(arc)


# ----------------------------------------------------------------- P6a-7 / P6a-8 methods

def test_random_mutation_breaks_result(monkeypatch):
    """Mutation test: a sampler that always draws the same genome changes the result."""
    spec = spec_of(CONV, "magic")
    a1, _ = sc.run_method("random_map", spec, 13 * 300, 13, seed=0)
    fixed = random_map.random_genome(spec, random.Random(0))
    monkeypatch.setattr(random_map, "random_genome", lambda s, r: list(fixed))
    a2, i2 = sc.run_method("random_map", spec, 13 * 300, 13, seed=0)
    assert a1 != a2
    assert i2["evals"] < 13 * 300                  # stopped by the duplicate guard


def test_timeloop_pruning_collapses_unit_factor_orders():
    assert tl.pruned_orders((1, 1, 1)) == [0]                    # all unit: one order
    assert len(tl.pruned_orders((2, 3, 5))) == 6
    # L2 = 1: coefficients of level 2 do not matter
    full = tl.pruned_orders((1, 3, 5))
    assert len(full) < 6
    # L3 slices L2: (1, 3, 5, 2) has the layout of (2, 3, 5)
    assert tl.pruned_orders((1, 3, 5, 2)) == tl.pruned_orders((2, 3, 5))


def test_timeloop_victory_condition_and_mutation(monkeypatch):
    spec = spec_of(CONV, "magic")
    a1, i1 = sc.run_method("timeloop_mapper", spec, 13 * 2000, 13, seed=0)
    monkeypatch.setattr(tl, "pruned_orders", lambda t: [0])      # broken pruning: one order only
    a2, _ = sc.run_method("timeloop_mapper", spec, 13 * 2000, 13, seed=0)
    assert a1 != a2
    # victory condition: a tiny budget-free run ends by itself
    monkeypatch.setattr(tl, "VICTORY_CONDITION", 3)
    monkeypatch.setattr(tl, "TIMEOUT", 3)
    fit = sc.BudgetFitness(replace(spec, objective="energy"), 10 ** 9)
    out = tl.search(spec, fit, random.Random(0))
    assert fit.evals < 10 ** 9 and len(out) <= 1


def test_timeloop_rejects_invalid_mappings(monkeypatch):
    """No repair: every genome is evaluated exactly as drawn. The draws are recorded; each must
    be in the cache with its own (unrepaired) fitness, and invalid draws must occur and score
    the plain penalty."""
    from Genetic_Algorithm.ga_optimizer import PENALTY_FIT
    spec = spec_of(CONV, "majority")
    sk = replace(spec, pe_budget=spec.hw.max_pe >> 12)
    fit = sc.BudgetFitness(sk, 3000, graded=False)
    drawn = []
    real = tl.random_if
    monkeypatch.setattr(tl, "random_if", lambda s, r: drawn.append(real(s, r)) or list(drawn[-1]))
    try:
        tl.search(sk, fit, random.Random(1))
    except sc.Exhausted:
        pass
    n = len(sk.problem)
    bad = 0
    for k, f in fit.cache.items():
        assert list(k[:n]) in drawn                 # the factor genes are exactly a draw
        ev = evaluate_full(sk, k)
        if not ev.feasible:
            bad += 1
            assert f == PENALTY_FIT
        else:
            assert f == ev.fitness
    assert bad > 0
    assert cm is not None


@pytest.mark.slow
def test_method_ga_reproduces_our_archive(tmp_path):
    """fit_report archive (--method ga, the default) on one shape reproduces our archive file
    except timings and provenance hashes (dram.json changed in P6a-2, git moved)."""
    ours = os.path.join(ROOT, "results_rev1", "archives_p3b_ga1024")
    path = os.path.join(NN, "bert/single_layers/65536banks/layerinfo.bert.l3.fc3.linalg.mlir")
    spec = spec_of(path, "magic")
    key = fr.shape_key(spec)
    fn = fr.archive_job((key, path, "magic", str(tmp_path), EXP))
    new, old = json.load(open(fn)), json.load(open(os.path.join(ours, sc.archive_name(key, "magic"))))
    for x in (new, old):
        x.pop("seconds")
        x["provenance"].pop("git")
        x["provenance"]["sha256"].pop("dram.json")
        x["layer"] = None          # any layer with this shape
    assert new == old
