"""
Whole-model weights-in-memory allocation (rev1 P3; decisions D3, D4, D4b, D5, D13, D14, D19).

Per layer the GA returns an archive of feasible mappings (``Fitness`` archive, F13):
non-dominated points (energy per inference, energy + one-time weight load, PEs). The allocator
picks one point per layer.

1. Fit (D3: each PE belongs to one layer). Exact multiple-choice knapsack
       min sum_l E_l   s.t.  sum_l PE_l <= chip PEs
   (PuLP/CBC; a dynamic-programming fallback is used for small instances and in tests).
   If it is feasible, all weights stay resident: no reloads.
2. Does not fit (D4). The model runs as consecutive layer groups G1..Gm whose weights are
   (re)loaded every inference; each layer then costs E_l + F_l (F_l = its one-time weight load,
   now paid every inference, same rule for every method). Layers pick the point minimising
   E_l + F_l under the per-group capacity, and consecutive layers are split into groups:
     sequential (baselines, D14):   PE(G_i) <= chip;
                                    step_i = T(G_i) + T_reload(G_{i+1})
     pipelined (ours, D4b, D19):    the reload of G_{i+1} overlaps the compute of G_i only if
                                    the two groups fit in disjoint banks (a reload writes only
                                    into banks that are not computing):
                                    banks(G_i) + banks(G_{i+1}) <= chip banks ->
                                    step_i = T_io(G_i) + max(T_compute(G_i), T_reload(G_{i+1}));
                                    otherwise that step is sequential, as for the baselines.
   Reload traffic uses the same channels as the activation I/O, so in the pipelined step the
   reload overlaps only with compute, never with the layer's own I/O. The split minimises
   latency among the energy-minimal choices (D13).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

from . import cost_model as cm


@dataclass(frozen=True)
class Point:
    energy: float        # pJ per inference, weights resident
    energy_reload: float # energy + one-time weight load (paid every inference when reloading)
    pe: int
    latency: float       # ns
    t_io: float
    t_compute: float
    e_filt: float
    bits_filt: float          # weight bits on the host link per reload (unique bits with the buffer)
    array_bits: float = 0.0   # weight bits written into the arrays per reload (all copies)
    genome: Tuple[int, ...] = ()


def points_from_archive(archive: Dict[Tuple[int, ...], Tuple[float, ...]]) -> List[Point]:
    pts = [Point(energy=v[0], energy_reload=v[1], pe=int(v[2]), latency=v[3], t_io=v[4],
                 t_compute=v[5], e_filt=v[6], bits_filt=v[7],
                 array_bits=v[8] if len(v) > 8 else v[7], genome=k)
           for k, v in archive.items()]
    pts.sort(key=lambda p: (p.pe, p.energy))
    return pts


def pareto(points: Sequence[Point], key: str) -> List[Point]:
    """Points non-dominated in (pe, ``key``), sorted by pe."""
    out: List[Point] = []
    best = math.inf
    for p in sorted(points, key=lambda p: (p.pe, getattr(p, key))):
        v = getattr(p, key)
        if v < best:
            out.append(p)
            best = v
    return out


# ------------------------------------------------------------------------- #
# Multiple-choice knapsack                                                   #
# ------------------------------------------------------------------------- #

def mckp(layers: Sequence[Sequence[Point]], cap: int, key: str = "energy",
         solver: str = "auto") -> Optional[List[int]]:
    """Exact: one point per layer, sum of pe <= cap, minimise the sum of ``key``.
    Returns the chosen index per layer (into ``layers[l]``) or None if infeasible."""
    if any(len(c) == 0 for c in layers):
        return None
    if sum(min(p.pe for p in c) for c in layers) > cap:
        return None
    if solver == "dp" or (solver == "auto" and _dp_size(layers, cap) <= 2_000_000):
        return _mckp_dp(layers, cap, key)
    return _mckp_ilp(layers, cap, key)


def _dp_size(layers, cap) -> int:
    return len(layers) * min(cap + 1, sum(max(p.pe for p in c) for c in layers) + 1) * \
        max(len(c) for c in layers) // 8


def _mckp_dp(layers, cap, key):
    """DP over the distinct reachable PE totals (sparse dict); exact."""
    # state: total pe -> (cost, back-pointers)
    states: Dict[int, Tuple[float, Tuple[int, ...]]] = {0: (0.0, ())}
    for c in layers:
        nxt: Dict[int, Tuple[float, Tuple[int, ...]]] = {}
        for tot, (cost, path) in states.items():
            for j, p in enumerate(c):
                t = tot + p.pe
                if t > cap:
                    continue
                v = cost + getattr(p, key)
                cur = nxt.get(t)
                if cur is None or v < cur[0]:
                    nxt[t] = (v, path + (j,))
        # prune dominated states (more pe and not cheaper)
        pruned: Dict[int, Tuple[float, Tuple[int, ...]]] = {}
        best = math.inf
        for t in sorted(nxt):
            if nxt[t][0] < best:
                pruned[t] = nxt[t]
                best = nxt[t][0]
        states = pruned
        if not states:
            return None
    return list(min(states.values(), key=lambda s: s[0])[1])


def _mckp_ilp(layers, cap, key):
    import pulp

    prob = pulp.LpProblem("mckp", pulp.LpMinimize)
    x = {(l, j): pulp.LpVariable(f"x_{l}_{j}", cat="Binary")
         for l, c in enumerate(layers) for j in range(len(c))}
    # scale the objective to keep CBC's tolerances meaningful
    scale = max(getattr(p, key) for c in layers for p in c) or 1.0
    prob += pulp.lpSum(getattr(layers[l][j], key) / scale * v for (l, j), v in x.items())
    for l, c in enumerate(layers):
        prob += pulp.lpSum(x[(l, j)] for j in range(len(c))) == 1
    prob += pulp.lpSum(layers[l][j].pe * v for (l, j), v in x.items()) <= cap
    prob.solve(pulp.PULP_CBC_CMD(msg=False, gapRel=0.0, gapAbs=0.0))
    if pulp.LpStatus[prob.status] != "Optimal":
        return None
    return [max(range(len(c)), key=lambda j: x[(l, j)].value()) for l, c in enumerate(layers)]


# ------------------------------------------------------------------------- #
# Whole model                                                                #
# ------------------------------------------------------------------------- #

@dataclass
class Plan:
    fits: bool
    mode: str                       # "resident" | "pipelined" | "sequential"
    choice: List[int]               # index into each layer's point list
    groups: List[Tuple[int, int]]   # [start, end) layer ranges
    pe_used: int                    # resident: total PEs; groups: max over steps
    energy: float                   # pJ per inference (incl. reloads)
    e_reload: float                 # part of ``energy`` spent on weight reloads
    e_filt_once: float              # one-time weight load (D5; resident case)
    reload_bits: float              # weight bits over the host link per inference
    reload_array_bits: float        # weight bits written into the arrays per inference (wear)
    latency: float                  # ns per inference
    latency_sequential: float       # same groups without overlap (for the "hidden" metric)
    notes: List[str] = field(default_factory=list)


def _banks(pe: int, hw: cm.Hardware) -> int:
    return math.ceil(pe / hw.pes_per_bank)


def plan_model(layers: Sequence[Sequence[Point]], hw: cm.Hardware, pipelined: bool,
               chip_pe: Optional[int] = None) -> Plan:
    cap = hw.max_pe if chip_pe is None else int(chip_pe)
    choice = mckp(layers, cap, "energy")
    if choice is not None:
        pts = [layers[l][j] for l, j in enumerate(choice)]
        return Plan(
            fits=True, mode="resident", choice=choice, groups=[(0, len(layers))],
            pe_used=sum(p.pe for p in pts), energy=sum(p.energy for p in pts), e_reload=0.0,
            e_filt_once=sum(p.e_filt for p in pts), reload_bits=0.0, reload_array_bits=0.0,
            latency=sum(p.latency for p in pts), latency_sequential=sum(p.latency for p in pts),
        )
    return _plan_groups(layers, hw, pipelined, cap)


def _plan_groups(layers, hw: cm.Hardware, pipelined: bool, cap: int) -> Plan:
    total_banks = cap // hw.pes_per_bank
    # every layer must fit the chip on its own; choose the point minimising energy + reload
    layer_cap = cap
    choice: List[int] = []
    for l, c in enumerate(layers):
        ok = [j for j, p in enumerate(c) if p.pe <= layer_cap]
        if not ok:
            raise ValueError(f"layer {l}: no mapping fits in {layer_cap} PEs")
        choice.append(min(ok, key=lambda j: (c[j].energy_reload, c[j].latency)))
    pts = [layers[l][j] for l, j in enumerate(choice)]
    n = len(pts)
    bw = hw.num_channels * hw.ch_bw  # reload streams over all channels

    pref: Dict[str, List[float]] = {}
    for attr in ("t_io", "t_compute", "latency", "bits_filt", "pe"):
        acc = [0.0]
        for p in pts:
            acc.append(acc[-1] + getattr(p, attr))
        pref[attr] = acc
    bacc = [0]
    for p in pts:
        bacc.append(bacc[-1] + _banks(p.pe, hw))

    def gsum(i, j, attr):
        return pref[attr][j] - pref[attr][i]

    def gbanks(i, j):
        return bacc[j] - bacc[i]

    def t_reload(i, j):
        return gsum(i, j, "bits_filt") / bw

    # DP over consecutive groups. State (i, j): last group is [i, j). Feasibility:
    #   sequential: banks(G) <= total_banks
    #   pipelined:  banks(G_prev) + banks(G) <= total_banks
    # cost of a step: sequential  T(G) + T_reload(G_next)
    #                 pipelined   T_io(G) + max(T_comp(G), T_reload(G_next))
    # Steady state is cyclic (G1 reloads while Gm computes); we close the cycle with the
    # last -> first group transition.
    INF = math.inf
    def fits_alone_f(i, j):
        return gbanks(i, j) <= total_banks

    def overlap_ok(g, nxt):
        return pipelined and gbanks(*g) + gbanks(*nxt) <= total_banks

    def step(g, nxt):
        i, j = g
        a, b = nxt
        if overlap_ok(g, nxt):  # D19: the reload writes only into banks that are idle
            return gsum(i, j, "t_io") + max(gsum(i, j, "t_compute"), t_reload(a, b))
        return gsum(i, j, "latency") + t_reload(a, b)

    best = (INF, None)
    # enumerate the first group, then DP the rest with the cycle closed at the end
    for f in range(1, n + 1):
        if not fits_alone_f(0, f):
            break
        g0 = (0, f)
        # dp[(i,j)] = min latency of steps for groups g0..(i,j) excluding the step of (i,j)
        dp: Dict[Tuple[int, int], Tuple[float, Tuple[int, int]]] = {g0: (0.0, None)}
        frontier = [g0]
        order = []
        while frontier:
            new = []
            for g in frontier:
                order.append(g)
                i, j = g
                for k in range(j + 1, n + 1):
                    if not fits_alone_f(j, k):
                        break
                    v = dp[g][0] + step(g, (j, k))
                    if (j, k) not in dp or v < dp[(j, k)][0]:
                        if (j, k) not in dp:
                            new.append((j, k))
                        dp[(j, k)] = (v, g)
            frontier = new
        for g, (v, _prev) in dp.items():
            if g[1] != n or g == g0:
                continue
            tot = v + step(g, g0)
            if tot < best[0]:
                best = (tot, (g, dp))
    if best[1] is None:
        raise ValueError("no feasible grouping")
    last, dp = best[1]
    groups = [last]
    while dp[groups[-1]][1] is not None:
        groups.append(dp[groups[-1]][1])
    groups.reverse()
    seq = sum(gsum(i, j, "latency") + t_reload(*groups[(k + 1) % len(groups)])
              for k, (i, j) in enumerate(groups))
    e_reload = sum(p.energy_reload - p.energy for p in pts)
    return Plan(
        fits=False, mode="pipelined" if pipelined else "sequential", choice=choice,
        groups=groups,
        pe_used=int(max(gsum(i, j, "pe") for i, j in groups)),
        energy=sum(p.energy_reload for p in pts), e_reload=e_reload, e_filt_once=0.0,
        reload_bits=sum(p.bits_filt for p in pts),
        reload_array_bits=sum(p.array_bits for p in pts), latency=best[0], latency_sequential=seq,
    )
