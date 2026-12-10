"""Hierarchical MIP scheduler with checkpoints (P8b, D-1, D-4, DD-4).

Parameters (paper Sec. "Hierarchical MIP Formulation"):
  k     window size in time steps; k >= number of gates = monolithic MIP
  frac  fraction of the k steps that are fine (one gate each) and fixed after
        the window is solved ("overlapping subproblems"); frac = 1 = plain
        decomposition into partitions
  m     gates per step in the other k - round(frac*k) steps (coarse look-ahead;
        m = 1: overlap without look-ahead). The last coarse step holds only the
        gates that remain (fixes the old `min(5, timeSteps - t)`, which counted
        time steps instead of remaining gates).
  coarse_memory "counted" (coarse steps enter the memory objective, as the paper
        describes the look-ahead), "ignored" (the pre-rev1 code: coarse steps
        only enforce precedence) or "secondary" (coarse-step memory is a
        tie-break after the exact memory of the fine steps). A coarse step
        counts its m gates as computed at once with no release among them, an
        over-estimate, which is why "counted" can dominate the objective.

Progress and resume (DD-4): every window start, every solver log line and every
incumbent is printed with a time stamp. The checkpoint JSON (written atomically
after every incumbent and every window) holds the fixed sequence, the per-window
results and the best order of the window in progress; re-running the same
command resumes: finished windows are skipped and the window in progress
restarts from its best order as a MIP start, with the time it already used
subtracted from its limit.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import time

import mipmodel
import solvers
from checker import verify_schedule
from netlist import Netlist, topo_order_of

CONFIG_KEYS = ("k", "frac", "m", "k0", "k_min", "k_max", "coarse_memory", "solver", "window_time", "threads",
               "asap_alap", "warm", "z_binary", "cplex_settings", "seed")


def default_config(**kw) -> dict:
    cfg = {"k": 100, "frac": 0.5, "m": 5, "coarse_memory": "counted", "solver": "cplex",
           "window_time": 4 * 3600.0, "threads": 4, "asap_alap": True, "warm": "greedy",
           "z_binary": True, "cplex_settings": [], "seed": 0, "chunk": 900.0,
           # k = "adaptive": start at k0; grow x1.25 after a window whose peak M the solver
           # proved minimal (lower bound = M), shrink x0.8 after a window where it did not (R2.5)
           "k0": 100, "k_min": 50, "k_max": 400}
    cfg.update({k: v for k, v in kw.items() if v is not None})
    return cfg


# ---------------------------------------------------------------- statistics / rule
def netlist_stats(net: Netlist) -> dict:
    order = topo_order_of(net.gates, net.preds)
    level = {}
    for g in order:
        level[g] = 1 + max((level[p] for p in net.preds[g] if p in net.gates), default=0)
    depth = max(level.values())
    width = max(sum(1 for g in level if level[g] == d) for d in range(1, depth + 1))
    fanin = sum(len(net.preds[g]) for g in net.gates) / len(net.gates)
    return {"gates": len(net.gates), "depth": depth, "width": width, "mean_fanin": round(fanin, 3)}


def rule_parameters(net: Netlist, k_max: int = 200) -> dict:
    """Structure rule of R2.5: k = clamp(4 W ceil(f), 50, k_max), frac 0.5, m = ceil(|V| / D)."""
    s = netlist_stats(net)
    k = max(50, min(k_max, 4 * s["width"] * math.ceil(s["mean_fanin"])))
    m = max(1, math.ceil(s["gates"] / s["depth"]))
    return {"k": k, "frac": 0.5, "m": m, "stats": s}


# ---------------------------------------------------------------- greedy (MIP start)
def greedy_order(net: Netlist, done, U) -> list:
    """Complete the sequence from `done`: always the ready gate that adds the fewest
    live values (ties: topological position)."""
    gates = net.gates
    doneset = set(done)
    remaining = {n: sum(1 for s in net.succs[n] if s not in doneset) for n in net.succs}
    pos = {g: i for i, g in enumerate(U)}
    left = set(U)
    out = []
    ready = {g for g in U if all(p not in gates or p in doneset for p in net.preds[g])}
    while left:
        def delta(v):
            d = 1 if remaining[v] > 0 else 0
            return d - sum(1 for p in net.preds[v] if p in gates and remaining[p] == 1)
        v = min(ready, key=lambda g: (delta(g), pos[g]))
        ready.discard(v)
        left.discard(v)
        doneset.add(v)
        out.append(v)
        for p in net.preds[v]:
            remaining[p] -= 1
        for s in net.succs[v]:
            if s in left and all(p not in gates or p in doneset for p in net.preds[s]):
                ready.add(s)
    return out


# ---------------------------------------------------------------- windows
def reach_m(nU: int, k: int, frac: float) -> int:
    """m = "reach": the smallest m with which the (1 - frac) k coarse steps of the
    window cover every gate left after its fine steps (the look-ahead reaches the
    end of the netlist)."""
    f = max(1, min(k, int(round(frac * k))))
    return max(1, math.ceil((nU - f) / max(1, k - f)))


def window_steps(nU: int, cfg: dict):
    """(steps, counted, n_fixed, final) for a window over nU remaining gates.
    cfg["k"] must be an int here (run() resolves "adaptive"); cfg["m"] may be "reach"."""
    k, frac = int(cfg["k"]), float(cfg["frac"])
    if nU <= k:
        return [1] * nU, [True] * nU, nU, True
    m = reach_m(nU, k, frac) if cfg["m"] == "reach" else int(cfg["m"])
    f = max(1, min(k, int(round(frac * k))))
    steps = [1] * f
    left = nU - f
    for _ in range(k - f):
        if left <= 0:
            break
        s = min(m, left)
        steps.append(s)
        left -= s
    cm = cfg["coarse_memory"]
    counted = [True] * f + [True if (m == 1 or cm == "counted") else
                            ("secondary" if cm == "secondary" else False) for s in steps[f:]]
    return steps, counted, f, False


def _fingerprint(net: Netlist, cfg: dict) -> str:
    keep = {k: cfg.get(k) for k in CONFIG_KEYS}
    return hashlib.sha1((net.sha1 + json.dumps(keep, sort_keys=True)).encode()).hexdigest()[:16]


# keys that change the result; threads / time limits / chunk may differ on resume
METHOD_KEYS = ("k", "frac", "m", "k0", "k_min", "k_max", "coarse_memory", "solver", "asap_alap", "warm", "z_binary",
               "cplex_settings", "seed")


def _same_method(state, net, cfg) -> bool:
    old = state.get("config", {})
    return (state.get("netlist", {}).get("sha1") == net.sha1 and
            all(old.get(k, default_config().get(k)) == cfg.get(k) for k in METHOD_KEYS))


def _save(path, state):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f, indent=1)
    os.replace(tmp, path)


def run(net: Netlist, cfg: dict, ckpt: str, workdir: str, log=solvers.default_log) -> dict:
    fp = _fingerprint(net, cfg)
    state = None
    if os.path.exists(ckpt):
        with open(ckpt) as f:
            state = json.load(f)
        if not _same_method(state, net, cfg):
            raise SystemExit(f"checkpoint {ckpt} was written for another netlist/config "
                             f"({state.get('fingerprint')} != {fp}); use another --out")
        log(f"resuming from {ckpt}: {len(state['fixed'])} gates fixed, "
            f"{len(state['windows'])} windows done")
    else:
        state = {"fingerprint": fp, "netlist": net.summary(), "config": cfg, "fixed": [],
                 "windows": [], "current": None, "done": False, "started": solvers.stamp()}
        _save(ckpt, state)
    if state["done"]:
        log("checkpoint says the run is complete")
        return state
    topo = topo_order_of(net.gates, net.preds)
    carry = None
    # improvement pass: a finished run's full order is offered as a start in every window
    seed_order = None
    if cfg.get("seed_run"):
        with open(cfg["seed_run"]) as f:
            seed_order = json.load(f)["fixed"]
    while len(state["fixed"]) < len(net.gates):
        fixed = state["fixed"]
        fs = set(fixed)
        U = [g for g in topo if g not in fs]
        adaptive = cfg["k"] == "adaptive"
        k_now = int(state.get("k_cur") or cfg["k0"]) if adaptive else int(cfg["k"])
        wcfg = dict(cfg, k=k_now)
        steps, counted, nfix, final = window_steps(len(U), wcfg)
        m_now = steps[nfix] if len(steps) > nfix else 1
        widx = len(state["windows"])
        w = mipmodel.build_window(net, fixed, U, steps, counted, asap_alap=cfg["asap_alap"],
                                  z_binary=cfg["z_binary"])
        cur = state["current"] if state["current"] and state["current"]["index"] == widx else None
        if cur is None:
            cur = {"index": widx, "elapsed": 0.0, "best_order": None, "best_obj": None,
                   "bound": None, "restarts": 0}
        else:
            cur["restarts"] += 1
        state["current"] = cur
        log(f"window {widx}: k={k_now} m={m_now}; {len(fixed)} fixed, {len(U)} left, {len(steps)} steps "
            f"({steps.count(1)} fine, look-ahead {sum(steps)} gates), fixes {nfix}; "
            f"model {w.model.stats()}")
        # MIP start: the window's saved incumbent (resume) > carried order > greedy
        start_order, start = None, None
        if cur["best_order"]:
            start_order = cur["best_order"]
            start = mipmodel.assignment_from_order(w, net, start_order)
        elif cfg["warm"] != "none":
            cands = {}
            if cfg["warm"] in ("greedy", "carry", "best"):
                cands["greedy"] = greedy_order(net, fixed, U)
            if cfg["warm"] in ("dfs", "best"):
                cands["dfs"] = dfs_order(net, fixed, U)
            if cfg["warm"] in ("carry", "best") and carry:
                rest = [g for g in carry if g not in fs]
                cands["carry"] = _topo_complete(net, fixed, rest, U)
            if seed_order:
                cands["seed"] = _topo_complete(net, fixed, [g for g in seed_order if g not in fs], U)
            scored = {k: mipmodel.assignment_from_order(w, net, o) for k, o in cands.items()}
            best = min(scored, key=lambda k: (scored[k]["M"], scored[k].get("Mc", 0)))
            start_order, start = cands[best], scored[best]
            log(f"window {widx}: start candidates " +
                ", ".join(f"{k} M={v['M']}" for k, v in scored.items()) + f"; using {best}")
        if start is not None:
            log(f"window {widx}: MIP start with M = {start['M']}")
        t_start = time.time()
        elapsed0 = cur["elapsed"]

        def on_inc(vals, obj, bound, secs):
            order = mipmodel.order_from_values(w, lambda n: vals.get(n, 0.0))
            cur["best_order"] = order + [g for g in U if g not in set(order)] \
                if len(order) < len(U) else order
            # keep only a valid topological completion as the saved start
            cur["best_order"] = _topo_complete(net, fixed, cur["best_order"], U)
            cur["best_obj"] = obj
            cur["best_M"] = vals.get("M")
            cur["bound"] = bound
            cur["elapsed"] = elapsed0 + (time.time() - t_start)
            _save(ckpt, state)
            extra = "" if "Mc" not in w.model.vtype else f" (objective {obj}, bound {bound}; weighted M and look-ahead Mc)"
            log(f"window {widx}: incumbent M = {vals.get('M')}" +
                (extra or f", bound = {bound}") + ", checkpoint saved")

        limit = max(1.0, float(cfg["window_time"]) - elapsed0)
        if cfg["solver"] == "cplex":
            res = solvers.solve_cplex(w.model, os.path.join(workdir, f"w{widx}"), limit,
                                      threads=cfg["threads"], start=start, chunk=cfg.get("chunk", 900.0),
                                      log=log, on_incumbent=on_inc, settings=cfg["cplex_settings"])
        elif cfg["solver"] == "cpsat":
            res = solvers.solve_cpsat(w.model, limit, threads=cfg["threads"], start=start, log=log,
                                      on_incumbent=on_inc, seed=cfg["seed"])
        else:
            raise ValueError(cfg["solver"])
        if res["values"] is None:
            if start_order is None:
                raise RuntimeError(f"window {widx}: no solution and no start")
            log(f"window {widx}: solver returned no solution; using the start order")
            order = start_order
            res["obj"] = start["M"]
        else:
            order = mipmodel.order_from_values(w, lambda n: res["values"].get(n, 0.0))
        order = _topo_complete(net, fixed, order, U)
        fixed_now = order[:nfix]
        window_secs = elapsed0 + (time.time() - t_start)
        prefix_peak = verify_schedule_prefix(net, fixed + fixed_now)
        state["windows"].append({
            "index": widx, "left": len(U), "steps": len(steps), "fine": steps.count(1),
            "lookahead_gates": sum(steps), "fixed": nfix, "status": res["status"],
            "obj": res["obj"], "bound": res["bound"],
            "M": (res["values"] or {}).get("M", start["M"] if start else None), "seconds": round(window_secs, 2),
            "restarts": cur["restarts"], "model": w.model.stats(), "prefix_peak": prefix_peak,
            "k": k_now, "m": m_now})
        rec = state["windows"][-1]
        rec["M_lb"] = primary_lower_bound(w, res["bound"])
        rec["M_proven"] = rec["M"] is not None and rec["M_lb"] is not None and rec["M_lb"] >= rec["M"]
        if adaptive:
            if rec["M_proven"]:
                state["k_cur"] = min(int(cfg["k_max"]), int(round(k_now * 1.25)))
            else:
                state["k_cur"] = max(int(cfg["k_min"]), int(round(k_now * 0.8)))
            log(f"window {widx}: M={rec['M']} lower bound {rec['M_lb']}; adaptive k {k_now} -> {state['k_cur']}")
        state["fixed"] = fixed + fixed_now
        carry = order[nfix:]
        state["current"] = None
        _save(ckpt, state)
        log(f"window {widx} done: status={res['status']} M={state['windows'][-1]['M']} "
            f"objective={res['obj']} bound={res['bound']} "
            f"{window_secs:.0f}s; peak of the fixed prefix so far = {prefix_peak}")
    v = verify_schedule(net, state["fixed"])
    state["done"] = True
    state["peak"] = v["peak"]
    state["verified"] = v["ok"]
    state["seconds"] = round(sum(w["seconds"] for w in state["windows"]), 2)
    state["finished"] = solvers.stamp()
    _save(ckpt, state)
    log(f"done: peak = {v['peak']} (checker ok={v['ok']}), {state['seconds']:.0f}s in "
        f"{len(state['windows'])} windows")
    return state


def primary_lower_bound(w, bound):
    """Lower bound on the window's peak M from the solver bound. With the tie-break
    objective W*M + Mc (0 <= Mc <= W - 1): M >= ceil((bound - (W - 1)) / W)."""
    if bound is None:
        return None
    W = w.model.obj.get("M", 1)
    if "Mc" in w.model.obj:
        return int(math.ceil((bound - (W - 1)) / W - 1e-9))
    return int(math.ceil(bound - 1e-6))


def _topo_complete(net, fixed, order, U) -> list:
    """`order` restricted to U, repaired into a topological order of U (stable)."""
    gates = net.gates
    done = set(fixed)
    pos = {g: i for i, g in enumerate(order)}
    rest_pos = len(order)
    key = {g: pos.get(g, rest_pos + i) for i, g in enumerate(U)}
    import heapq
    indeg = {g: sum(1 for p in net.preds[g] if p in gates and p not in done) for g in U}
    h = [(key[g], g) for g in U if indeg[g] == 0]
    heapq.heapify(h)
    out = []
    Us = set(U)
    while h:
        _, g = heapq.heappop(h)
        out.append(g)
        for s in net.succs[g]:
            if s in Us:
                indeg[s] -= 1
                if indeg[s] == 0:
                    heapq.heappush(h, (key[s], s))
    assert len(out) == len(U)
    return out


def verify_schedule_prefix(net, prefix) -> int:
    """Peak memory of a prefix (the rest not yet scheduled)."""
    r = verify_schedule(net, prefix)
    return r["peak"]


def dfs_order(net: Netlist, done, U) -> list:
    """Post-order depth-first completion (Sethi-Ullman style): outputs in file
    order; before a gate, its unprocessed operands, the one with the larger
    unprocessed cone first. A constructive MIP start (D-5 candidate)."""
    gates = net.gates
    Us = set(U)
    seen = set(done)
    out = []
    cone_size: dict = {}

    def size(g):
        if g in cone_size:
            return cone_size[g]
        stack, s = [g], set()
        while stack:
            x = stack.pop()
            if x in s or x in seen or x not in Us:
                continue
            s.add(x)
            stack.extend(p for p in net.preds[x] if p in gates)
        cone_size[g] = len(s)
        return cone_size[g]

    def visit(g):
        # iterative post-order to avoid deep recursion on long carry chains
        stack = [(g, False)]
        while stack:
            x, expanded = stack.pop()
            if x in seen or x not in Us:
                continue
            if expanded:
                seen.add(x)
                out.append(x)
                continue
            stack.append((x, True))
            ops = [p for p in net.preds[x] if p in gates and p not in seen and p in Us]
            for p in sorted(ops, key=size):          # largest pushed last = visited first
                stack.append((p, False))

    roots = [o for o in net.outputs if o in Us] + [g for g in U if not net.succs[g]]
    for r in roots:
        cone_size.clear()
        visit(r)
    out += [g for g in U if g not in seen]           # gates no output depends on
    return _topo_complete(net, done, out, U)
