"""Tests of the rev1 MIP scheduler (P8b): checker, exact search, MIP model,
hierarchical windows, functional replay. CP-SAT is used for the MIP tests so they
run without CPLEX; CPLEX is cross-checked against CP-SAT in the cluster runs.

  MILP-Scheduling/.venv/bin/python -m pytest MILP-Scheduling/tests/test_mip_scheduler.py -q
"""
import os
import random
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))

import exact  # noqa: E402
import mipmodel  # noqa: E402
import netlist as nl  # noqa: E402
import replay  # noqa: E402
import scheduler  # noqa: E402
import solvers  # noqa: E402
from checker import verify_schedule  # noqa: E402
from netlist import topo_order_of  # noqa: E402

SMALL = ["adder_1bit", "add1_MAJ-NOT", "add2_MAJ-NOT", "adder_2bit", "add4_MAJ-NOT", "adder_4bit"]


def quiet(msg):
    pass


# ---------------------------------------------------------------- netlist
def test_netlist_counts_settle_paper_vs_logs():
    """D-0: the 16-bit MAJ adder has 168 gates + 32 inputs = 200 nodes and 306
    distinct edges (the logs' 200/306; the paper's 201/291 is not the file)."""
    s = nl.load("add16_MAJ-NOT").summary()
    assert (s["gates"], s["inputs"], s["nodes"], s["edges"]) == (168, 32, 200, 306)


# ---------------------------------------------------------------- checker
def test_full_adder_peak_is_4():
    """Fig. 3 full adder (MAGIC 1-bit adder: 9 intermediate + 2 output gates): peak 4."""
    net = nl.load("adder_1bit")
    assert len(net.gates) == 11
    assert exact.brute_force(net) == 4
    r = exact.optimum(net)
    assert r["optimum"] == 4
    assert verify_schedule(net, r["sequence"])["peak"] == 4


def test_checker_counts_by_hand():
    """add1_MAJ-NOT: 5 = MAJ(2,3,0); 6 = NOT 5; 7 = MAJ(2,3,1); 4 = MAJ(6,7,0).
    Order 5,6,7,4: step1 {}+1=1, step2 {5}+1=2, step3 {6}+1=2 (5 freed after 6),
    step4 {6,7}+1=3. Peak 3."""
    net = nl.load("add1_MAJ-NOT")
    r = verify_schedule(net, [5, 6, 7, 4])
    assert r["ok"] and r["profile"] == [1, 2, 2, 3] and r["peak"] == 3
    # order 7,5,6,4: {}+1, {7}+1, {7,5}+1, {7,6}+1 -> 3
    assert verify_schedule(net, [7, 5, 6, 4])["profile"] == [1, 2, 3, 3]
    # "keep" holds output 5 to the end: {}+1, {5}+1, {5,6}+1, {5,6,7}+1
    assert verify_schedule(net, [5, 6, 7, 4], "keep")["profile"] == [1, 2, 3, 4]


def test_checker_catches_mutations():
    """D-2 mutation test: a swapped dependent pair, a missing gate, a repeated gate
    and a wrong claimed peak are all reported."""
    net = nl.load("add4_MAJ-NOT")
    seq = exact.optimum(net)["sequence"]
    assert verify_schedule(net, seq, claimed_peak=5)["ok"]
    # swap a gate with its first successor that appears later
    pos = {g: i for i, g in enumerate(seq)}
    for g in seq:
        later = [s for s in net.succs[g] if s in pos]
        if later:
            s = later[0]
            break
    bad = list(seq)
    i, j = pos[g], pos[s]
    bad[i], bad[j] = bad[j], bad[i]
    r = verify_schedule(net, bad)
    assert not r["ok"] and any("before its operand" in e for e in r["errors"])
    assert not verify_schedule(net, seq[:-1])["ok"]
    assert not verify_schedule(net, seq + [seq[0]])["ok"]
    assert not verify_schedule(net, seq, claimed_peak=4)["ok"]


# ---------------------------------------------------------------- exact search
@pytest.mark.parametrize("name", ["adder_1bit", "add1_MAJ-NOT"])
def test_exact_matches_brute_force(name):
    net = nl.load(name)
    assert exact.optimum(net)["optimum"] == exact.brute_force(net)


def _random_dag(seed, n_in=3, n_gates=9):
    rnd = random.Random(seed)
    net = nl.Netlist(name=f"rand{seed}", path="", logic="NOR", inputs=list(range(1, n_in + 1)),
                     outputs=[])
    nodes = list(net.inputs)
    for k in range(n_gates):
        g = 100 + k
        ops = rnd.sample(nodes, min(len(nodes), rnd.choice([1, 2, 3])))
        net.gates[g] = ("NOR", tuple(ops))
        nodes.append(g)
    net.preds = {g: list(dict.fromkeys(ops)) for g, (_, ops) in net.gates.items()}
    net.succs = {n: [] for n in nodes}
    for g, ps in net.preds.items():
        for p in ps:
            net.succs[p].append(g)
    net.outputs = [g for g in net.gates if not net.succs[g]]
    return net


@pytest.mark.parametrize("seed", range(40))
def test_exact_free_moves_sound_on_random_dags(seed):
    """The free-move dominance rule never changes the optimum (brute force)."""
    net = _random_dag(seed)
    bf = exact.brute_force(net)
    for fm in (True, False):
        for lz in (True, False):
            assert exact.optimum(net, free_moves=fm, lazy_inputs=lz)["optimum"] == bf


def test_exact_free_moves_agree_on_4bit_adders():
    for name in ("add4_MAJ-NOT", "adder_4bit"):
        net = nl.load(name)
        ref = exact.optimum(net, free_moves=False, lazy_inputs=False)["optimum"]
        assert exact.optimum(net)["optimum"] == ref


def test_cone_bound_is_below_full_optimum():
    net = nl.load("adder_4bit")
    full = exact.optimum(net)["optimum"]
    lb = exact.cone_lower_bound(net, net.outputs[:2])["optimum"]
    assert lb <= full


# ---------------------------------------------------------------- MIP model
def _solve_monolithic(net, asap_alap=True, z_binary=True):
    U = topo_order_of(net.gates, net.preds)
    w = mipmodel.build_window(net, [], U, [1] * len(U), asap_alap=asap_alap, z_binary=z_binary)
    r = solvers.solve_cpsat(w.model, 120, threads=4, log=quiet)
    assert r["status"] == "optimal"
    order = mipmodel.order_from_values(w, lambda n: r["values"].get(n, 0))
    return round(r["obj"]), order


@pytest.mark.parametrize("name", SMALL)
def test_monolithic_mip_equals_exact_and_checker(name):
    """D-1: the paper formulation (corrected) solved to optimality gives the exact
    optimum, and its sequence re-checked independently has that peak."""
    net = nl.load(name)
    M, order = _solve_monolithic(net)
    assert M == exact.optimum(net)["optimum"]
    v = verify_schedule(net, order)
    assert v["ok"] and v["peak"] == M


def test_asap_alap_and_z_type_do_not_change_optimum():
    net = nl.load("add2_MAJ-NOT")
    ref = exact.optimum(net)["optimum"]
    assert _solve_monolithic(net, asap_alap=False)[0] == ref
    assert _solve_monolithic(net, z_binary=False)[0] == ref


def test_mip_start_is_feasible_and_scores_like_checker():
    net = nl.load("adder_4bit")
    U = topo_order_of(net.gates, net.preds)
    w = mipmodel.build_window(net, [], U, [1] * len(U))
    order = scheduler.greedy_order(net, [], U)
    val = mipmodel.assignment_from_order(w, net, order)
    assert val["M"] == verify_schedule(net, order)["peak"]
    _assert_feasible(w, val)
    # a look-ahead window (fine + coarse steps, every coarse mode)
    for cm in ("counted", "ignored", "secondary"):
        cfg = scheduler.default_config(k=12, frac=0.5, m=3, coarse_memory=cm)
        steps, counted, _, _ = scheduler.window_steps(len(U), cfg)
        w = mipmodel.build_window(net, [], U, steps, counted)
        _assert_feasible(w, mipmodel.assignment_from_order(w, net, order))


def _assert_feasible(w, val):
    for name, lin, sense, rhs in w.model.cons:
        lhs = sum(c * val[v] for v, c in lin.items())
        assert {"<=": lhs <= rhs + 1e-9, ">=": lhs >= rhs - 1e-9, "=": abs(lhs - rhs) < 1e-9}[sense], name


def test_window_steps_last_coarse_step_holds_remaining_gates():
    cfg = scheduler.default_config(k=10, frac=0.5, m=5)
    steps, counted, nfix, final = scheduler.window_steps(17, cfg)
    assert steps == [1, 1, 1, 1, 1, 5, 5, 2] and nfix == 5 and not final
    assert sum(steps) == 17
    steps, _, nfix, final = scheduler.window_steps(9, cfg)
    assert steps == [1] * 9 and nfix == 9 and final
    cfg["coarse_memory"] = "ignored"
    _, counted, _, _ = scheduler.window_steps(17, cfg)
    assert counted == [True] * 5 + [False] * 3


@pytest.mark.parametrize("mode", [(1.0, 1, "counted"), (0.5, 1, "counted"), (0.5, 3, "counted"),
                                  (0.5, 3, "ignored"), (0.5, 3, "secondary")])
def test_hierarchical_run_gives_verified_sequence(tmp_path, mode):
    net = nl.load("add4_MAJ-NOT")
    frac, m, cm = mode
    cfg = scheduler.default_config(k=12, frac=frac, m=m, coarse_memory=cm, solver="cpsat",
                                   window_time=60, threads=2)
    st = scheduler.run(net, cfg, str(tmp_path / "r.json"), str(tmp_path / "w"), log=quiet)
    assert st["done"] and st["verified"]
    assert st["peak"] >= exact.optimum(net)["optimum"]


def test_resume_skips_finished_windows(tmp_path):
    """DD-4: a run interrupted after window 0 resumes at window 1 with the same result."""
    net = nl.load("add4_MAJ-NOT")
    cfg = scheduler.default_config(k=12, frac=0.5, m=1, solver="cpsat", window_time=60, threads=2)
    full = scheduler.run(net, cfg, str(tmp_path / "a.json"), str(tmp_path / "wa"), log=quiet)
    import json
    st = json.load(open(tmp_path / "a.json"))
    st["windows"] = st["windows"][:1]
    st["fixed"] = st["fixed"][:st["windows"][0]["fixed"]]
    st["done"] = False
    json.dump(st, open(tmp_path / "b.json", "w"))
    seen = []
    res = scheduler.run(net, cfg, str(tmp_path / "b.json"), str(tmp_path / "wb"), log=seen.append)
    assert any("resuming" in s for s in seen)
    assert res["done"] and res["verified"] and len(res["windows"]) == len(full["windows"])


def test_resume_refuses_other_config(tmp_path):
    net = nl.load("add2_MAJ-NOT")
    cfg = scheduler.default_config(k=8, solver="cpsat", window_time=30, threads=1)
    scheduler.run(net, cfg, str(tmp_path / "a.json"), str(tmp_path / "w"), log=quiet)
    cfg2 = dict(cfg, k=9)
    with pytest.raises(SystemExit):
        scheduler.run(net, cfg2, str(tmp_path / "a.json"), str(tmp_path / "w"), log=quiet)


# ---------------------------------------------------------------- replay
@pytest.mark.parametrize("bits,logic", [(1, "MAJ"), (1, "NOR"), (4, "MAJ"), (4, "NOR"), (8, "MAJ")])
def test_replay_adds_within_peak_rows(bits, logic):
    """D-3c: the row program of the optimal sequence adds correctly with exactly
    `peak` intermediate rows and cannot be allocated with one row fewer."""
    net = nl.load(nl.adder_name(bits, logic))
    r = exact.optimum(net)
    ok = replay.replay_adder(net, r["sequence"], r["optimum"], bits, lanes=512)
    assert ok["ok"] and ok["wrong_lanes"] == 0
    assert not replay.replay_adder(net, r["sequence"], r["optimum"] - 1, bits, lanes=512)["ok"]


def test_replay_detects_a_broken_program():
    net = nl.load("add4_MAJ-NOT")
    r = exact.optimum(net)
    cmds = replay.program(net, r["sequence"], r["optimum"])
    ins, expect = replay._random_operands(net, 4, 0, 256)
    # drop one triple-row activation: the sums must go wrong
    k = next(i for i, c in enumerate(cmds) if c[0] == "AP")
    rows = replay.execute(net, cmds[:k] + cmds[k + 1:], ins, 256)
    _, outs = replay.adder_roles(net, 4)
    got = [sum(((rows[f"OUT{o}"] >> l) & 1) << j for j, o in enumerate(outs)) for l in range(256)]
    assert got != expect


@pytest.mark.parametrize("name", ["add8_MAJ-NOT", "adder_8bit", "mul8_MAJ-NOT"])
def test_constructive_starts_are_valid_sequences(name):
    net = nl.load(name)
    U = topo_order_of(net.gates, net.preds)
    for order in (scheduler.greedy_order(net, [], U), scheduler.dfs_order(net, [], U)):
        assert sorted(order) == sorted(U)
        assert verify_schedule(net, order)["ok"]
    # from a partial state too
    half = U[: len(U) // 2]
    rest = [g for g in U if g not in set(half)]
    for order in (scheduler.greedy_order(net, half, rest), scheduler.dfs_order(net, half, rest)):
        assert verify_schedule(net, half + order)["ok"]


def test_warm_best_picks_the_lower_start(tmp_path):
    net = nl.load("add4_MAJ-NOT")
    seen = []
    cfg = scheduler.default_config(k=200, frac=1.0, m=1, solver="cpsat", window_time=30, threads=2,
                                   warm="best")
    scheduler.run(net, cfg, str(tmp_path / "r.json"), str(tmp_path / "w"), log=seen.append)
    line = next(s for s in seen if "start candidates" in s)
    assert "greedy M=10" in line and "dfs M=6" in line and line.endswith("using dfs")


def test_cplex_window_resumes_over_stale_incumbent_file(tmp_path):
    """Review finding: a stale inc_1.sol made CPLEX ask to overwrite and hang."""
    import shutil
    if not os.path.exists(solvers.CPLEX_BIN) or not shutil.which("stdbuf"):
        pytest.skip("no CPLEX")
    net = nl.load("add2_MAJ-NOT")
    U = topo_order_of(net.gates, net.preds)
    w = mipmodel.build_window(net, [], U, [1] * len(U))
    wd = tmp_path / "w"
    wd.mkdir()
    (wd / "inc_1.sol").write_text("junk")
    r = solvers.solve_cplex(w.model, str(wd), 60, threads=1, log=quiet)
    assert r["status"] == "optimal" and round(r["obj"]) == 5


def test_replay_and_parser_on_out_of_order_files():
    """Review finding: add32_MAJ-NOT lists gates before their operands."""
    net = nl.load("add32_MAJ-NOT")
    U = topo_order_of(net.gates, net.preds)
    seq = scheduler.dfs_order(net, [], U)
    pk = verify_schedule(net, seq)["peak"]
    assert replay.replay_adder(net, seq, pk, 32, lanes=64)["ok"]
    nl.load("dc2_143")     # lists an output no line defines; accepted as the old parser did


def test_resume_accepts_more_threads_and_time(tmp_path):
    net = nl.load("add2_MAJ-NOT")
    cfg = scheduler.default_config(k=8, solver="cpsat", window_time=30, threads=1)
    scheduler.run(net, cfg, str(tmp_path / "a.json"), str(tmp_path / "w"), log=quiet)
    st = scheduler.run(net, dict(cfg, threads=2, window_time=60), str(tmp_path / "a.json"),
                       str(tmp_path / "w"), log=quiet)
    assert st["done"]


# ---------------------------------------------------------------- R2.5: adaptive k, m = "reach"
def test_reach_m_covers_the_rest():
    for nU in (30, 101, 168, 344, 711, 3187):
        for k in (50, 100, 200):
            cfg = scheduler.default_config(k=k, frac=0.5, m="reach")
            steps, counted, nfix, final = scheduler.window_steps(nU, cfg)
            if nU <= k:
                assert final and sum(steps) == nU
                continue
            assert sum(steps) == nU, (nU, k, steps)            # look-ahead reaches the end
            m = scheduler.reach_m(nU, k, 0.5)
            assert len(steps) <= k
            if m > 1:                                           # one less would not reach
                f = nfix
                assert (m - 1) * (k - f) < nU - f


def test_adaptive_k_runs_and_records_trajectory(tmp_path):
    net = nl.load("add8_MAJ-NOT")
    cfg = scheduler.default_config(k="adaptive", k0=20, k_min=10, k_max=40, frac=0.5, m="reach",
                                   coarse_memory="secondary", solver="cpsat", window_time=20,
                                   threads=1, warm="greedy")
    st = scheduler.run(net, cfg, str(tmp_path / "r.json"), str(tmp_path / "w"), log=lambda s: None)
    assert st["verified"] and st["done"]
    ks = [w["k"] for w in st["windows"]]
    assert ks[0] == 20 and all(10 <= k <= 40 for k in ks)
    for a, b, w in zip(ks, ks[1:], st["windows"]):
        if w["status"] == "optimal" and w["seconds"] < 10:
            assert b == min(40, round(a * 1.25))
        elif w["status"] != "optimal":
            assert b == max(10, round(a * 0.8))
