"""TriCIM allocator baseline (P6c-2): Wang, Zhang, Lin, "TriCIM: A General CIM-Capacity-Aware
Framework for Optimizing Model, Layer, and Tile-Stationary Dataflows in CIM Accelerators", IEEE TVLSI
34(7), 2026 (``Baseline-Papers/TriCIM/``; code github.com/yf1024871763/TriCIM, read at commit
27354ee). Only the allocator differs from ours: the per-layer mappings are **our** archive points,
restricted to T = 1 (TriCIM has no weight-stationary passes, D27).

**Per-layer mappings (since 2026-12-08, user decision): TriCIM's own mapper.** TriCIM maps every
layer with CiMLoop/Timeloop at the tile count the allocator gives it (code ``parallel_executor.py``,
``N_TILE = tiles_l``; ``mapper.yaml``: random_pruned, victory_condition 100, search_size 10000).
``layer_points`` runs our Timeloop mapper (``timeloop_mapper.py``: random_pruned on our genome, no
passes) with those settings, one search per PE limit chip >> k (k < budget_steps, as our archives),
objective energy (D23; TriCIM's mapper.yaml optimizes delay). The mapper at x PEs = the best of the
searches at limits <= x (a power-of-two grid; TriCIM's own code snaps group allocations to powers of
two or divisors). The earlier variant fed TriCIM our GA's mappings, i.e. our search (kept only as a
check row, "TriCIM on our mappings").

TriCIM as published, and how each step maps onto our chip (PE = TriCIM tile; a layer's cost at x
PEs = its best archive point with at most x PEs, as TriCIM's per-layer mapper at N_TILE = x):
* Region (Sec. III; code main.py:104-215): model-stationary if the model fits, else
  layer-stationary; tile-stationary only when a layer alone does not fit (never on our chip). The
  code compares raw weight bits with capacity; in our space a layer's smallest footprint is the
  fewest PEs of its archive (columns also hold inputs and outputs), so the test here is
  sum_l min_pe_l <= chip PEs (our adaptation, recorded in ``SETTINGS``).
* Model-stationary (Sec. IV-B): min tiles (Eq. 3) = min_pe_l; greedy expansion in proportion to
  the layer's MACs (Eqs. 4-5) with the floor remainder handed out by largest fractional part
  (code ``greedy_tile_allocation``); Bayesian optimization (GP, Matern 5/2, expected improvement)
  over the per-layer PE counts within the Eq. 6-7 bounds (code ``_build_cnn_bo_bounds``:
  [max(min, round(g/2)), min(g + alpha * T, 2g)], alpha = 0.2), sum <= chip PEs; 10 initial points,
  100 evaluations, stop after 30 without improvement (configs/default.yaml).
* Layer-stationary (Sec. V): DFS groupings of consecutive layers (code ``_dfs``: at most 16 layers,
  group MACs within [0.3, 4] x the ideal MACs per group, sum of min PEs <= chip PEs; a single-layer
  group gets the whole chip), proportional PE allocation inside each group (MAC-proportional extra
  PEs on top of min_pe), and BO over the grouping index (the code's CNN path: one variable, 100
  evaluations). Weight reload between groups every inference; overlapped reload (Eq. 8): a layer of
  group K starts loading once the finished layers of group K-1 have freed enough PEs, loads are
  serialized on the host link (code), and a layer computes after its load ends.
* Cross-layer loop-order alignment (Sec. IV-C) acts only through inter-layer pipelining; it is inert
  under our one-layer-at-a-time execution (D19) and not modelled.
* Objective (D23): **energy** (Sec. V-A: BO minimizes "either the end-to-end network execution
  latency or the total energy consumption"; the code only returns latency). Model-stationary:
  energy per inference (weights resident; their one-time load reported apart, as for ours).
  Layer-stationary: energy per inference + every group's weight load.
* Execution: one layer at a time (D19), so the latency of a plan is the sum of layer latencies
  (model-stationary) or the Eq. 8 timeline (layer-stationary). TriCIM's inter-layer pipelining,
  which its load balancing is built for, does not exist on our chip; recorded, not added.
"""
from __future__ import annotations

import bisect
import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

NAME = "TriCIM"
OBJECTIVE = "energy"
ALPHA = 0.2
BO_CALLS = 100
BO_INIT = 10
BO_PATIENCE = 30
BO_CANDIDATES = 2000            # random feasible points on which EI is maximized (our choice)
DFS_MAX_LAYERS = 16
DFS_MAX_RATIO, DFS_MIN_RATIO = 4.0, 0.3
DFS_LIMIT = 20000               # groupings kept from the DFS (our cap; recorded)
SETTINGS = {"region_test": "sum of per-layer min PEs <= chip PEs (adapted from raw weight bits)",
            "alpha": ALPHA, "bo": f"GP Matern 5/2 (one length scale, GPy default ARD off) + EI, {BO_INIT} initial, {BO_CALLS} calls, patience {BO_PATIENCE}, "
                                  f"EI maximized over {BO_CANDIDATES} random feasible points",
            "dfs": f"<= {DFS_MAX_LAYERS} layers per group, MACs in [{DFS_MIN_RATIO}, {DFS_MAX_RATIO}] x ideal, "
                   f"first {DFS_LIMIT} groupings", "objective": OBJECTIVE, "passes": False,
            "points": "our archive, T = 1 points only", "execution": "one layer at a time (D19)"}


class LayerCost:
    """Best point of one layer with at most x PEs, by ``key`` (energy, then latency)."""

    def __init__(self, pts, key):
        pts = sorted(pts, key=lambda p: p.pe)
        self.pes, self.best = [], []
        cur = None
        for p in pts:
            if cur is None or key(p) < key(cur):
                cur = p
            if self.pes and self.pes[-1] == p.pe:
                self.best[-1] = cur
            else:
                self.pes.append(p.pe)
                self.best.append(cur)
        self.min_pe = self.pes[0]

    def at(self, x: int):
        i = bisect.bisect_right(self.pes, x) - 1
        return self.best[i] if i >= 0 else None


def greedy(mins: Sequence[int], macs: Sequence[float], cap: int) -> List[int]:
    """Eqs. 4-5 + the code's remainder rule."""
    rem = cap - sum(mins)
    tot = float(sum(macs))
    share = [rem * m / tot for m in macs]
    x = [mn + int(math.floor(s)) for mn, s in zip(mins, share)]
    left = cap - sum(x)
    for i in sorted(range(len(x)), key=lambda i: -(share[i] - math.floor(share[i])))[:max(0, left)]:
        x[i] += 1
    return x


def _bo(f, lo: Sequence[int], hi: Sequence[int], cap: int, rng: random.Random,
        calls: int = BO_CALLS) -> Tuple[List[int], float, int]:
    """Minimize f over integer vectors in [lo, hi] with sum <= cap (GP + EI). Returns (x, f(x), calls)."""
    import numpy as np
    from scipy.stats import norm
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import ConstantKernel, Matern

    n = len(lo)
    span = [max(1, h - l) for l, h in zip(lo, hi)]

    slack = cap - sum(lo)                  # >= 0: the lower bounds hold the greedy start

    def sample():
        """Uniform in the box, then the part above the lower bounds scaled onto the sum limit
        (GPyOpt samples inside the feasible region; a plain box sample of many layers almost never
        meets sum <= cap)."""
        x = [rng.randint(l, h) for l, h in zip(lo, hi)]
        extra = sum(x) - sum(lo)
        if extra > slack:
            x = [l + int((a - l) * slack / extra) for a, l in zip(x, lo)]
        return x

    def unit(x):
        return [(a - l) / s for a, l, s in zip(x, lo, span)]

    X, Y = [], []
    seen = {}

    def ev(x):
        k = tuple(x)
        if k not in seen:
            seen[k] = f(x)
            X.append(unit(x))
            Y.append(seen[k])
        return seen[k]

    for _ in range(min(BO_INIT, calls)):
        ev(sample())
    stall, best = 0, min(Y)
    while len(Y) < calls and stall < BO_PATIENCE:
        y = np.array(Y)
        mu_y, sd_y = y.mean(), y.std() or 1.0
        gp = GaussianProcessRegressor(kernel=ConstantKernel() * Matern(length_scale=1.0, nu=2.5),
                                      normalize_y=False, random_state=rng.randrange(2 ** 31), alpha=1e-6)
        gp.fit(np.array(X), (y - mu_y) / sd_y)
        cand = [sample() for _ in range(BO_CANDIDATES)]
        m, s = gp.predict(np.array([unit(c) for c in cand]), return_std=True)
        fmin = (best - mu_y) / sd_y
        z = (fmin - m) / np.maximum(s, 1e-12)
        ei = (fmin - m) * norm.cdf(z) + s * norm.pdf(z)
        order = np.argsort(-ei)
        x = next((cand[i] for i in order if tuple(cand[i]) not in seen), None)
        if x is None:
            break
        v = ev(x)
        if v < best * (1 - 1e-12):
            best, stall = v, 0
        else:
            stall += 1
    k = min(seen, key=seen.get)
    return list(k), seen[k], len(seen)


def _model_stationary(costs: List[LayerCost], macs, cap, rng):
    mins = [c.min_pe for c in costs]
    g = greedy(mins, macs, cap)
    lo, hi = [], []
    for mn, gi in zip(mins, g):
        lb = max(1, round(0.5 * gi))
        if mn < gi:
            lo.append(max(mn, lb))
            hi.append(max(max(mn, lb), min(int(gi + ALPHA * cap), 2 * gi)))
        else:
            lo.append(gi)
            hi.append(gi + 1)
    hi = [min(h, cap) for h in hi]

    def f(x):
        return sum(c.at(xi).energy for c, xi in zip(costs, x))
    x0 = g
    f0 = f(x0)
    x, fx, n = _bo(f, lo, hi, cap, rng)
    if f0 <= fx:
        x, fx = x0, f0
    pts = [c.at(xi) for c, xi in zip(costs, x)]
    return dict(fits=True, mode="model-stationary", energy=sum(p.energy for p in pts),
                latency=sum(p.latency for p in pts), e_filt_once=sum(p.e_filt for p in pts),
                pe_alloc=x, pe_used=sum(p.pe for p in pts), groups=[[0, len(costs)]], bo_calls=n,
                greedy_energy=f0)


def dfs_groupings(mins, macs, cap, limit=DFS_LIMIT):
    """Code ``TileAllocator._dfs`` (tile_allocator.py:403): consecutive groups, <= 16 layers, MACs
    within [0.3, 4] x ideal, sum of min PEs <= cap. Returns up to ``limit`` groupings (lists of [i, j))."""
    L = len(mins)
    g_min = max(1, math.ceil(sum(mins) / cap))
    ideal = sum(macs) / g_min
    hi_thr, lo_thr = DFS_MAX_RATIO * ideal, DFS_MIN_RATIO * ideal
    out = []
    stack = [(0, 0, 0, 0.0, [])]      # (layer, group start, group min PEs, group MACs, closed groups)
    while stack and len(out) < limit:
        l, s, gmin, gmac, closed = stack.pop()
        if l == L:
            out.append(closed + [[s, L]])
            continue
        n = l - s
        phys = n < DFS_MAX_LAYERS and gmin + mins[l] <= cap
        add = n == 0 or (phys and not gmac + macs[l] > hi_thr)
        new = n > 0 and not (phys and gmac < lo_thr)
        if new:
            stack.append((l + 1, l, mins[l], macs[l], closed + [[s, l]]))
        if add:
            stack.append((l + 1, s, gmin + mins[l], gmac + macs[l], closed))
    return out


def group_alloc(mins, macs, cap):
    """Code ``proportional_tile_allocation_group``: min PEs + MAC-proportional extra; one layer = chip."""
    if len(mins) == 1:
        return [cap]
    return greedy(mins, macs, cap)


def load_time(p, hw, pes):
    banks = max(1, math.ceil(pes / hw.pes_per_bank))
    return p.bits_filt / (hw.num_channels * hw.ch_bw) + p.array_bits / (banks * hw.array_write_bw_per_bank)


def timeline(groups, alloc, pts, hw, cap):
    """Eq. 8 with the Ava scan; loads serialized on the host link; one layer computes at a time.
    One inference from a cold start: group 0 loads its layers one after another from t = 0 (the
    code's group-0 rule); a load writes the banks of the PEs the layer's mapping uses."""
    order = [(gi, l) for gi, (i, j) in enumerate(groups) for l in range(i, j)]
    end = {}
    t_link, t_prev = 0.0, 0.0
    for gi, (i, j) in enumerate(groups):
        prev = groups[gi - 1] if gi > 0 else None
        avail = cap - (sum(alloc[l] for l in range(*prev)) if prev else 0)
        nxt_free = prev[0] if prev else None
        for l in range(i, j):
            while avail < alloc[l] and prev and nxt_free < prev[1]:
                t_link = max(t_link, end[nxt_free])
                avail += alloc[nxt_free]
                nxt_free += 1
            start_load = t_link
            t_link = start_load + load_time(pts[l], hw, pts[l].pe)
            avail -= alloc[l]
            s = max(t_link, t_prev)
            end[l] = s + pts[l].latency
            t_prev = end[l]
    return t_prev


def _layer_stationary(costs, macs, cap, hw, rng):
    mins = [c.min_pe for c in costs]
    if max(mins) > cap:
        return dict(fits=False, error="a layer does not fit the chip (tile-stationary region)")
    gs = dfs_groupings(mins, macs, cap)
    if not gs:
        return dict(fits=False, error="no grouping")

    def evaluate(groups):
        alloc = [0] * len(costs)
        for i, j in groups:
            for k, a in enumerate(group_alloc(mins[i:j], macs[i:j], cap)):
                alloc[i + k] = a
        pts = [c.at(a) for c, a in zip(costs, alloc)]
        e = sum(p.energy_reload for p in pts)
        return e, alloc, pts

    def f(x):
        return evaluate(gs[x[0]])[0]
    x, fx, n = _bo(f, [0], [len(gs) - 1], 10 ** 18, rng) if len(gs) > 1 else ([0], f([0]), 1)
    groups = gs[x[0]]
    e, alloc, pts = evaluate(groups)
    lat = timeline(groups, alloc, pts, hw, cap)
    return dict(fits=False, mode="layer-stationary", energy=e, latency=lat, groups=groups, pe_alloc=alloc,
                e_reload=sum(p.e_filt for p in pts), bo_calls=n, groupings=len(gs),
                groupings_capped=len(gs) >= DFS_LIMIT)


MAPPER_VICTORY = 100       # TriCIM mapper.yaml victory_condition
MAPPER_SEARCH_SIZE = 10000  # TriCIM mapper.yaml search_size (one search per PE limit)
SETTINGS["mapper"] = (f"Timeloop random_pruned (timeloop_mapper.py), victory {MAPPER_VICTORY}, search size "
                      f"{MAPPER_SEARCH_SIZE}, one search per PE limit chip >> k, objective energy")


def layer_points(spec, seed: int, steps: int):
    """TriCIM's per-layer mapper (see the module docstring): [(pe limit, evals, genome, archive_point)]
    for the PE limits spec.hw.max_pe >> k, k < ``steps``; ``spec`` without passes."""
    from dataclasses import replace
    from . import search_common as sc
    from . import timeloop_mapper as tl
    from ..ga_optimizer import archive_point, evaluate_full
    out = []
    for k in range(steps):
        sk = replace(spec, pe_budget=max(1, spec.hw.max_pe >> k), objective="energy")
        fit = sc.BudgetFitness(sk, MAPPER_SEARCH_SIZE, graded=False)
        try:
            tl.search(sk, fit, random.Random(sc.method_seed(seed, k)), victory=MAPPER_VICTORY, one_thread=True)
        except sc.Exhausted:
            pass
        if not fit.cache:
            continue
        g, f = min(fit.cache.items(), key=lambda kv: kv[1])
        ev = evaluate_full(spec, g)
        if ev.feasible and ev.counts.n_pe <= sk.pe_budget:
            out.append((sk.pe_budget, fit.evals, list(g), list(archive_point(ev))))
    return out


def plan(layers: Sequence[Sequence], macs: Sequence[float], hw, seed: int = 0) -> Dict:
    """TriCIM's plan for a model: ``layers[l]`` = allocator Points of layer l (our archive), ``macs``
    = MACs per layer, ``hw`` = the chip. Only T = 1 points are used."""
    rng = random.Random(seed)
    cap = hw.max_pe
    pts1 = [[p for p in ps if p.passes == 1] for ps in layers]
    if any(not ps for ps in pts1):
        return dict(fits=False, error="a layer has no T = 1 point")
    mins = [min(p.pe for p in ps) for ps in pts1]
    if sum(mins) <= cap:
        costs = [LayerCost(ps, lambda p: (p.energy, p.latency)) for ps in pts1]
        return _model_stationary(costs, macs, cap, rng)
    costs = [LayerCost(ps, lambda p: (p.energy_reload, p.latency)) for ps in pts1]
    return _layer_stationary(costs, macs, cap, hw, rng)
