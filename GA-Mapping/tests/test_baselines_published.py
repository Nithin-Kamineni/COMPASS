"""P6b: the as-published harness for search baselines (D27, ``baselines/published.py``).
Run: python3 -m pytest -q tests/test_baselines_published.py"""
from __future__ import annotations

import math
import os
import random
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import fit_report as fr  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm.baselines import published as pb  # noqa: E402
from Genetic_Algorithm.baselines import search_common as sc  # noqa: E402
from Genetic_Algorithm.ga_optimizer import evaluate_full, random_genome, spec_counts  # noqa: E402

EXP = cfg.load_experiment()
NN = os.path.join(ROOT, "nn_models")
CONV = os.path.join(NN, "resnet50/single_layers/65536banks/layerinfo.resnet50.l22.conv22.linalg.mlir")
FC = os.path.join(NN, "vgg16/single_layers/65536banks/layerinfo.vgg16.l15.fc2.linalg.mlir")
ATT = os.path.join(NN, "bert/single_layers/65536banks/layerinfo.bert.l1.fc1.linalg.mlir")


def pspec(path, sub, gib=8):
    s = fr.layer_spec(path, sub, EXP)
    return pb.published_spec(s, cfg.hw_for_capacity(s.hw, gib))


def feasible_genome(spec, seed=0):
    rng = random.Random(seed)
    while True:
        g = random_genome(spec, rng)
        if evaluate_full(spec, g).feasible:
            return g


def test_spec_has_no_passes_and_whole_chip():
    s = pspec(CONV, "magic", 2)
    assert not s.passes and s.pe_budget is None
    assert all(len(t) == 3 for opts in s.triple_choices for t in opts)
    assert s.hw.max_pe == cfg.hw_for_capacity(fr.layer_spec(CONV, "magic", EXP).hw, 2).max_pe
    with pytest.raises(ValueError):
        pb.run_published("gamma", fr.layer_spec(CONV, "magic", EXP), 10, 0)   # passes on


@pytest.mark.parametrize("sub", ["magic", "majority"])
def test_cost_by_hand(sub):
    """energy = total + e_filt_once; latency = latency + host bits / (channels x bw) + all weight
    copies / (banks x array-write bw)."""
    s = pspec(CONV, sub)
    g = feasible_genome(s)
    c, ev = pb.published_cost(s, g)
    b, n, hw = ev.breakdown, spec_counts(s, g), s.hw
    host = n.unique_filt_bits if hw.input_buffer else n.bits_filt
    if hw.weight_load_banks == "spread":   # C5 knob: the banks the PEs occupy, 32 per bank (SIM-DRAM)
        banks = max(1, min(hw.num_channels * hw.banks_per_channel, math.ceil(n.n_pe / hw.concurrent_pes_per_bank)))
    else:
        banks = max(1, math.ceil(n.n_pe / hw.pes_per_bank))
    t_load = host / (hw.num_channels * hw.ch_bw) + n.bits_filt / (banks * hw.array_write_bw_per_bank)
    assert c.energy == pytest.approx(b.total + b.e_filt_once, rel=1e-12)
    assert c.latency == pytest.approx(b.latency + t_load, rel=1e-12)
    assert c.e_load > 0 and c.t_load > 0 and c.pe == n.n_pe


def test_attention_gemm_has_no_weight_load():
    s = pspec(ATT, "magic")
    assert s.operands_are_activations
    c, _ev = pb.published_cost(s, feasible_genome(s))
    assert c.e_load == 0 and c.t_load == 0


def test_fitness_budget_cache_and_best():
    s = pspec(FC, "majority")
    fit = pb.PublishedFitness(s, 30, "latency")
    rng = random.Random(1)
    seen = {}
    while fit.evals < 30:
        g = tuple(random_genome(s, rng))
        seen[g] = fit(g)
    fit(next(iter(seen)))                          # cached: free
    with pytest.raises(sc.Exhausted):
        while True:
            fit(random_genome(s, rng))
    feas = {g: pb.published_cost(s, g)[0] for g in seen}
    feas = {g: c for g, c in feas.items() if c.feasible}
    if feas:
        assert fit.best_f == min(c.latency for c in feas.values())
        assert fit.point(fit.best) == (feas[fit.best].energy, feas[fit.best].latency, feas[fit.best].pe)


@pytest.mark.parametrize("method", ["gamma", "ares", "medea"])
def test_stored_result_is_the_model_and_within_budget(method, tmp_path):
    s = pspec(CONV, "majority")
    r = pb.run_published(method, s, 3000, seed=2)
    assert r["evals"] <= 3000 and r["feasible"]
    c, _ = pb.published_cost(s, r["genome"])
    assert (r["energy"], r["latency"], r["pe"]) == (c.energy, c.latency, c.pe)
    fn = pb.write_result(str(tmp_path / "x.json"), r)
    assert os.path.exists(fn) and not os.path.exists(fn + ".tmp")


def test_compare_baselines_load_formula_matches():
    """tools/compare_baselines.layer_cost and published_cost charge the same weight load."""
    import compare_baselines as cb
    s = pspec(CONV, "magic")
    g = feasible_genome(s)
    c, ev = pb.published_cost(s, g)
    n = spec_counts(s, g)
    row = dict(model="resnet50", layer=os.path.basename(CONV), capacity_pes=n.n_pe, genome=g,
               energy_pj=ev.breakdown.total, breakdown=ev.breakdown.as_dict(),
               latency_with_intra_ns=ev.breakdown.latency)
    e, l = cb.layer_cost(row, "magic", 8)
    assert e == pytest.approx(c.energy, rel=1e-12) and l == pytest.approx(c.latency, rel=1e-12)


# ----------------------------------------------------------------- result cache (fingerprint)

def test_fingerprint_same_shape_same_key_and_changes_with_inputs(monkeypatch):
    s = pspec(CONV, "magic")
    fp = pb.fingerprint("gamma", s, 1000, 0)
    assert fp == pb.fingerprint("gamma", pspec(CONV, "magic"), 1000, 0)
    assert fp != pb.fingerprint("gamma", s, 1001, 0)                    # budget
    assert fp != pb.fingerprint("gamma", s, 1000, 1)                    # seed
    assert fp != pb.fingerprint("ares", s, 1000, 0)                     # method
    assert fp != pb.fingerprint("gamma", pspec(CONV, "magic", 2), 1000, 0)   # capacity
    assert fp != pb.fingerprint("gamma", pspec(CONV, "majority"), 1000, 0)   # substrate
    from Genetic_Algorithm.baselines import gamma
    monkeypatch.setitem(gamma.SETTINGS, "population", 201)
    assert fp != pb.fingerprint("gamma", s, 1000, 0)                    # a setting


def test_code_hash_ignores_comments_and_docstrings(tmp_path, monkeypatch):
    import importlib
    import types
    a = "def f(x):\n    '''doc'''\n    return x + 1  # comment\n"
    b = "def f(x):\n    '''other doc'''\n\n    return x + 1\n"
    c = "def f(x):\n    return x + 2\n"
    hs = []
    for i, src in enumerate((a, b, c)):
        fn = tmp_path / f"m{i}.py"
        fn.write_text(src)
        mod = types.SimpleNamespace(__file__=str(fn))
        monkeypatch.setattr(importlib, "import_module", lambda name, mod=mod: mod)
        hs.append(pb._code_hash(f"m{i}"))
    assert hs[0] == hs[1] != hs[2]


def test_cached_reuses_only_the_same_fingerprint(tmp_path):
    fn = str(tmp_path / "r.json")
    assert not pb.cached(fn, "a")
    pb.write_result(fn, {"fingerprint": "a"})
    assert pb.cached(fn, "a") and not pb.cached(fn, "b")


def test_random_search_has_no_repair(monkeypatch):
    from Genetic_Algorithm import ga_optimizer
    from Genetic_Algorithm.baselines import random_search
    called = []
    monkeypatch.setattr(ga_optimizer, "repair", lambda *a, **k: called.append(1))
    r = pb.run_published("random_search", pspec(FC, "magic"), 500, 0)
    assert not called and r["evals"] == 500
    assert random_search.SETTINGS["repair"] is False
