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

Weight-stationary passes (P3b, D20). A layer's points now include mappings that differ only in
the pass count T (same energy, fewer PEs, more compute time), so the archive is non-dominated
in (energy, energy + weight load, PEs, latency). ``solve_model`` replaces step 1: one point per
layer within the chip, for the chosen objective (``allocator_objective`` in experiment.json):
    energy_then_latency (default)  min sum latency among selections with sum E within
                                   energy_tolerance of the minimum (0 = strict lexicographic)
    latency_then_energy            the mirror image
    edp                            min (sum E) x (sum latency), exact over the (sum E, sum L) front
    energy_under_latency           min sum E  s.t.  sum latency <= limit
``max_T`` drops points with more passes; ``t_mode="fixed"`` restricts every layer to one uniform
T (the smallest that fits; a layer uses its largest available T <= it). Step 2 (groups) runs
only when even the fewest-PE points do not fit.
"""
from __future__ import annotations

import bisect
import os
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
    passes: int = 1           # T (P3b)


def points_from_archive(archive: Dict[Tuple[int, ...], Tuple[float, ...]]) -> List[Point]:
    pts = [Point(energy=v[0], energy_reload=v[1], pe=int(v[2]), latency=v[3], t_io=v[4],
                 t_compute=v[5], e_filt=v[6], bits_filt=v[7],
                 array_bits=v[8] if len(v) > 8 else v[7], genome=k,
                 passes=int(v[9]) if len(v) > 9 else 1)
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
    # exact shortcut: each layer's best point (fewest PEs among ties) already fits together
    free = [min(range(len(c)), key=lambda j: (getattr(c[j], key), c[j].pe)) for c in layers]
    if solver == "auto" and sum(layers[l][j].pe for l, j in enumerate(free)) <= cap:
        return free
    if solver == "dp":
        return _mckp_dp(layers, cap, key)
    if solver == "auto":
        # the sparse DP keeps only non-dominated (PE total, cost) states, which stay few in
        # practice (BERT: 97 layers in 0.1 s); fall back to the ILP if they do not
        try:
            return _mckp_dp(layers, cap, key, max_states=DP_MAX_STATES)
        except _TooManyStates:
            pass
    return _mckp_ilp(layers, cap, key)


class _TooManyStates(Exception):
    pass


DP_MAX_STATES = 2_000_000
FRONT_MAX_POINTS = 200_000


def _dp_size(layers, cap) -> int:
    return len(layers) * min(cap + 1, sum(max(p.pe for p in c) for c in layers) + 1) * \
        max(len(c) for c in layers) // 8


def _mckp_dp(layers, cap, key, max_states=None):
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
        if max_states is not None and len(states) > max_states:
            raise _TooManyStates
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
# Two-objective selection (P3b)                                              #
# ------------------------------------------------------------------------- #

class _Staircase:
    """Non-dominated (E, L) points, E ascending and L strictly descending."""

    def __init__(self):
        self.E: List[float] = []
        self.L: List[float] = []

    def dominated(self, e: float, l: float) -> bool:
        i = bisect.bisect_right(self.E, e) - 1
        return i >= 0 and self.L[i] <= l

    def add(self, e: float, l: float) -> None:
        i = bisect.bisect_left(self.E, e)
        j = i
        while j < len(self.E) and self.L[j] >= l:
            j += 1
        self.E[i:j] = [e]
        self.L[i:j] = [l]


def _front_dp(layers, cap, max_points=None):
    """Exact Pareto front of (sum energy, sum latency) over one point per layer with
    sum pe <= cap. State: total pe -> non-dominated (E, L, path); a candidate is dropped if a
    state with no more PEs already has a point no worse in both (future additions are the same
    for both, and fewer PEs leave more room). ``max_points`` caps the kept states."""
    states: Dict[int, List[Tuple[float, float, Tuple[int, ...]]]] = {0: [(0.0, 0.0, ())]}
    for c in layers:
        nxt: Dict[int, List[Tuple[float, float, Tuple[int, ...]]]] = {}
        for tot, lst in states.items():
            for j, p in enumerate(c):
                t = tot + p.pe
                if t > cap:
                    continue
                nxt.setdefault(t, []).extend((e + p.energy, l + p.latency, path + (j,)) for e, l, path in lst)
        pruned: Dict[int, List[Tuple[float, float, Tuple[int, ...]]]] = {}
        sc = _Staircase()
        n = 0
        for t in sorted(nxt):
            keep = []
            for e, l, path in sorted(nxt[t], key=lambda x: (x[0], x[1])):
                if sc.dominated(e, l):
                    continue
                sc.add(e, l)
                keep.append((e, l, path))
            if keep:
                pruned[t] = keep
                n += len(keep)
        if max_points is not None and n > max_points:
            raise _TooManyStates
        states = pruned
        if not states:
            return []
    allp = [x for lst in states.values() for x in lst]
    out = []
    for e, l, path in sorted(allp, key=lambda x: (x[0], x[1])):
        if out and out[-1][1] <= l:
            continue
        out.append((e, l, path))
    return out


def _pick(front, objective, latency_limit=None, energy_tolerance=0.0):
    """Choose from a Pareto front [(E, L, path)] sorted by E (L strictly decreasing)."""
    if not front:
        return None
    if objective == "energy_then_latency":
        ok = [x for x in front if x[0] <= front[0][0] * (1 + energy_tolerance)]
        return ok[-1]          # the least latency within the tolerance
    if objective == "latency_then_energy":
        return front[-1]
    if objective == "edp":
        return min(front, key=lambda x: (x[0] * x[1], x[0]))
    if objective == "energy_under_latency":
        ok = [x for x in front if x[1] <= latency_limit]
        return ok[0] if ok else None
    raise ValueError(objective)


def _ilp_select(layers, cap, primary, bounds=()):
    """Exact ILP (PuLP/CBC, gap 0): min sum ``primary`` s.t. sum pe <= cap and, for each
    (attr, limit) in ``bounds``, sum attr <= limit. Returns the chosen indices or None."""
    import pulp

    prob = pulp.LpProblem("sel", pulp.LpMinimize)
    x = {(l, j): pulp.LpVariable(f"x_{l}_{j}", cat="Binary")
         for l, c in enumerate(layers) for j in range(len(c))}
    scale = max(getattr(p, primary) for c in layers for p in c) or 1.0
    prob += pulp.lpSum(getattr(layers[l][j], primary) / scale * v for (l, j), v in x.items())
    for l, c in enumerate(layers):
        prob += pulp.lpSum(x[(l, j)] for j in range(len(c))) == 1
    prob += pulp.lpSum(layers[l][j].pe * v for (l, j), v in x.items()) <= cap
    for attr, lim in bounds:
        s2 = max(getattr(p, attr) for c in layers for p in c) or 1.0
        prob += pulp.lpSum(getattr(layers[l][j], attr) / s2 * v for (l, j), v in x.items()) <= lim / s2
    prob.solve(pulp.PULP_CBC_CMD(msg=False, gapRel=0.0, gapAbs=0.0))
    if pulp.LpStatus[prob.status] != "Optimal":
        return None
    return [max(range(len(c)), key=lambda j: x[(l, j)].value()) for l, c in enumerate(layers)]


REL_TOL = 1e-9   # stage-2 bound: sum of the stage-1 objective <= optimum x (1 + REL_TOL)
EDP_STEP = 1e-6  # edp walk: next front point must be cheaper by this fraction (CBC's tolerance)


def _sums(layers, ch):
    return (sum(layers[l][j].energy for l, j in enumerate(ch)),
            sum(layers[l][j].latency for l, j in enumerate(ch)))


def _slack_filter(layers, attr, limit):
    """Exact reduction: a point whose ``attr`` exceeds its layer's minimum by more than the
    slack (limit - sum of the minima) cannot be in any selection with sum attr <= limit.
    Returns (reduced layers, index map)."""
    mins = [min(getattr(p, attr) for p in c) for c in layers]
    slack = limit - sum(mins)
    tol = abs(limit) * 1e-12
    idx = [[j for j, p in enumerate(c) if getattr(p, attr) - mins[l] <= slack + tol]
           for l, c in enumerate(layers)]
    return [[layers[l][j] for j in js] for l, js in enumerate(idx)], idx


def _lex_ilp(layers, cap, first, second, bound=None):
    b1 = [] if bound is None else [bound]
    if bound is not None:
        layers0 = layers
        layers, idx0 = _slack_filter(layers, bound[0], bound[1])
        if any(not c for c in layers):
            return None
    # stage 1: the exact single-constraint knapsack (DP when small) unless a bound applies
    ch = mckp(layers, cap, key=first) if bound is None else _ilp_select(layers, cap, first, b1)
    if ch is None:
        return None
    best = sum(getattr(layers[l][j], first) for l, j in enumerate(ch))
    lim = best * (1 + REL_TOL)
    red, idx = _slack_filter(layers, first, lim)
    if all(len({getattr(p, first) for p in c}) == 1 for c in red) and bound is None:
        # every layer must take a point at its minimum of ``first``: a single-constraint MCKP
        ch2 = mckp(red, cap, key=second)
    else:
        ch2 = _ilp_select(red, cap, second, b1 + [(first, lim)])
    out = ch if ch2 is None else [idx[l][j] for l, j in enumerate(ch2)]
    if bound is not None:
        out = [idx0[l][j] for l, j in enumerate(out)]
    return out


def select(layers: Sequence[Sequence[Point]], cap: int, objective: str = "energy_then_latency",
           latency_limit: Optional[float] = None, solver: str = "auto",
           energy_tolerance: float = 0.0, info: Optional[dict] = None) -> Optional[List[int]]:
    """One point per layer within ``cap`` PEs, best for ``objective`` (exact).
    ``energy_tolerance`` (energy_then_latency only): least latency among the selections whose
    energy is within that fraction of the minimum."""
    if any(len(c) == 0 for c in layers) or sum(min(p.pe for p in c) for c in layers) > cap:
        return None
    idx = None
    if objective == "energy_then_latency":
        # exact reduction: points that cannot be part of a selection within the tolerance
        e1 = mckp(layers, cap, key="energy", solver="dp" if solver == "dp" else "auto")
        if e1 is None:
            return None
        lim = _sums(layers, e1)[0] * (1 + energy_tolerance) * (1 + REL_TOL)
        layers, idx = _slack_filter(layers, "energy", lim)
    out = None
    if solver == "dp":
        x = _pick(_front_dp(layers, cap), objective, latency_limit, energy_tolerance)
        out = None if x is None else list(x[2])
    else:
        try:
            if solver == "ilp":
                raise _TooManyStates
            x = _pick(_front_dp(layers, cap, max_points=FRONT_MAX_POINTS), objective, latency_limit,
                      energy_tolerance)
            out = None if x is None else list(x[2])
            if info is not None:
                info["solver"] = "front_dp (exact)"
        except _TooManyStates:
            if info is not None:
                info["solver"] = "ilp"
            out = _select_ilp(layers, cap, objective, latency_limit, energy_tolerance, info)
    if out is None or idx is None:
        return out
    return [idx[l][j] for l, j in enumerate(out)]


ILP_TIME_LIMIT_S = int(os.environ.get("ESO_ILP_TIME_LIMIT_S", "600"))  # CBC limit (two-constraint selection); LP gap recorded


def _ilp_latency_within_energy(layers, cap, lim, info):
    """min sum latency s.t. sum pe <= cap, sum energy <= lim (CBC, scaled: PEs by cap, energy as
    offsets from each layer's minimum). Records the LP-relaxation lower bound and the gap of the
    returned selection in ``info`` (CBC may stop at ILP_TIME_LIMIT_S)."""
    import pulp

    mins = [min(p.energy for p in c) for c in layers]
    sl = max(p.latency for c in layers for p in c) or 1.0
    se = max(lim - sum(mins), 1e-30)

    def build(cat):
        prob = pulp.LpProblem("tol", pulp.LpMinimize)
        x = {(l, j): pulp.LpVariable(f"x_{l}_{j}", lowBound=0, upBound=1, cat=cat)
             for l, c in enumerate(layers) for j in range(len(c))}
        prob += pulp.lpSum(layers[l][j].latency / sl * v for (l, j), v in x.items())
        for l, c in enumerate(layers):
            prob += pulp.lpSum(x[(l, j)] for j in range(len(c))) == 1
        prob += pulp.lpSum(layers[l][j].pe / cap * v for (l, j), v in x.items()) <= 1
        prob += pulp.lpSum((layers[l][j].energy - mins[l]) / se * v for (l, j), v in x.items()) <= 1
        return prob, x

    import sys as _sys, time as _time
    print(f"[{_time.strftime('%H:%M:%S')}] allocator ILP: {sum(map(len, layers))} candidates, "
          f"time limit {ILP_TIME_LIMIT_S} s", file=_sys.stderr, flush=True)
    lp, _ = build("Continuous")
    lp.solve(pulp.PULP_CBC_CMD(msg=False))
    bound = pulp.value(lp.objective) * sl if pulp.LpStatus[lp.status] == "Optimal" else None
    prob, x = build("Binary")
    prob.solve(pulp.PULP_CBC_CMD(msg=False, gapRel=0.0, gapAbs=0.0, timeLimit=ILP_TIME_LIMIT_S))
    if pulp.value(prob.objective) is None:
        return None
    ch = [max(range(len(c)), key=lambda j: x[(l, j)].value() or 0) for l, c in enumerate(layers)]
    if sum(layers[l][j].pe for l, j in enumerate(ch)) > cap or _sums(layers, ch)[0] > lim * (1 + 1e-9):
        return None
    lat = _sums(layers, ch)[1]
    info["ilp_lp_bound_ns"] = bound
    info["ilp_gap"] = None if bound is None else (lat - bound) / lat
    return ch


def _select_ilp(layers, cap, objective, latency_limit, energy_tolerance, info=None):
    info = {} if info is None else info
    if objective == "energy_then_latency":
        ch = mckp(layers, cap, key="energy")
        if ch is None:
            return None
        lim = _sums(layers, ch)[0] * (1 + energy_tolerance) * (1 + REL_TOL)
        ch2 = _ilp_latency_within_energy(layers, cap, lim, info)
        if ch2 is None or _sums(layers, ch2)[1] > _sums(layers, ch)[1]:
            return ch
        return ch2
    if objective == "latency_then_energy":
        return _lex_ilp(layers, cap, "latency", "energy")
    if objective == "energy_under_latency":
        return _lex_ilp(layers, cap, "energy", "latency", ("latency", latency_limit))
    if objective == "edp":
        # walk the (sum E, sum L) front from the latency end by epsilon-constraint
        best, eps = None, None
        while True:
            ch = _lex_ilp(layers, cap, "latency", "energy", None if eps is None else ("energy", eps))
            if ch is None:
                break
            e, l = _sums(layers, ch)
            if eps is not None and e > eps * (1 + EDP_STEP):
                break                       # solver tolerance: no strictly cheaper point left
            if best is None or e * l < best[0]:
                best = (e * l, ch)
            if e <= 0:
                break
            eps = e * (1 - EDP_STEP)
        return None if best is None else best[1]
    raise ValueError(objective)


def restrict(layers: Sequence[Sequence[Point]], max_T: Optional[int] = None,
             fixed_T: Optional[int] = None) -> Tuple[List[List[Point]], List[List[int]]]:
    """Candidate points per layer (and their indices in ``layers``): at most ``max_T`` passes;
    with ``fixed_T`` only the layer's largest available T <= fixed_T (if a layer has none, its
    smallest T)."""
    out, idx = [], []
    for c in layers:
        js = [j for j, p in enumerate(c) if max_T is None or p.passes <= max_T]
        if fixed_T is not None and js:
            ts = {c[j].passes for j in js}
            below = [t for t in ts if t <= fixed_T]
            t_use = max(below) if below else min(ts)
            js = [j for j in js if c[j].passes == t_use]
        out.append([c[j] for j in js])
        idx.append(js)
    return out, idx


def solve_model(layers: Sequence[Sequence[Point]], cap: int, objective: str = "energy_then_latency",
                latency_limit: Optional[float] = None, t_mode: str = "searched",
                max_T: Optional[int] = None, solver: str = "auto",
                energy_tolerance: float = 0.0, info: Optional[dict] = None) -> Tuple[Optional[List[int]], Optional[int]]:
    """(choice into ``layers``, uniform T for t_mode="fixed" else None); (None, None) if the
    model does not fit with these points."""
    if t_mode == "searched":
        cand, idx = restrict(layers, max_T)
        ch = select(cand, cap, objective, latency_limit, solver, energy_tolerance, info)
        return (None if ch is None else [idx[l][j] for l, j in enumerate(ch)]), None
    if t_mode != "fixed":
        raise ValueError(t_mode)
    ts = sorted({p.passes for c in layers for p in c if max_T is None or p.passes <= max_T})
    for tu in ts:
        cand, idx = restrict(layers, max_T, tu)
        ch = select(cand, cap, objective, latency_limit, solver, energy_tolerance, info)
        if ch is not None:
            return [idx[l][j] for l, j in enumerate(ch)], tu
    return None, None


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
    passes: List[int] = field(default_factory=list)   # T of each layer's chosen point (P3b)
    fixed_T: Optional[int] = None                     # uniform T (t_mode="fixed")
    t_array_write: float = 0.0                        # ns per inference writing copies (groups)


def _banks(pe: int, hw: cm.Hardware) -> int:
    return math.ceil(pe / hw.pes_per_bank)


def plan_model(layers: Sequence[Sequence[Point]], hw: cm.Hardware, pipelined: bool,
               chip_pe: Optional[int] = None, objective: str = "energy_then_latency",
               latency_limit: Optional[float] = None, t_mode: str = "searched",
               max_T: Optional[int] = None, energy_tolerance: float = 0.0) -> Plan:
    cap = hw.max_pe if chip_pe is None else int(chip_pe)
    info: dict = {}
    choice, tu = solve_model(layers, cap, objective, latency_limit, t_mode, max_T,
                             energy_tolerance=energy_tolerance, info=info)
    if choice is not None:
        pts = [layers[l][j] for l, j in enumerate(choice)]
        return Plan(
            notes=[f"selection: {info}"] if info else [],
            fits=True, mode="resident", choice=choice, groups=[(0, len(layers))],
            pe_used=sum(p.pe for p in pts), energy=sum(p.energy for p in pts), e_reload=0.0,
            e_filt_once=sum(p.e_filt for p in pts), reload_bits=0.0, reload_array_bits=0.0,
            latency=sum(p.latency for p in pts), latency_sequential=sum(p.latency for p in pts),
            passes=[p.passes for p in pts], fixed_T=tu,
        )
    # fallback (does not fit even with the fewest-PE points): layer groups; each layer takes its
    # point with the least energy + reload (D4), so t_mode / objective do not apply here
    cand, idx = restrict(layers, max_T)
    plan = _plan_groups(cand, hw, pipelined, cap)
    plan.notes.append(f"layer-group fallback: t_mode={t_mode!r} and objective={objective!r} not applied")
    plan.choice = [idx[l][j] for l, j in enumerate(plan.choice)]
    plan.passes = [layers[l][j].passes for l, j in enumerate(plan.choice)]
    return plan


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
    for attr in ("t_io", "t_compute", "latency", "bits_filt", "array_bits", "pe"):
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

    wbw = hw.array_write_bw_per_bank

    def t_reload(i, j):
        """Host link (unique bits) + writing every copy into the group's banks, which write in
        parallel at ``array_write_bw_per_bank`` each (A2-6; copies spread evenly)."""
        t = gsum(i, j, "bits_filt") / bw
        if wbw:
            t += gsum(i, j, "array_bits") / (max(1, gbanks(i, j)) * wbw)
        return t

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
        t_array_write=(sum(gsum(i, j, "array_bits") / (max(1, gbanks(i, j)) * wbw) for i, j in groups)
                       if wbw else 0.0),
        notes=[] if wbw else ["array write time not modelled (no arrayWrite in the hardware)"],
    )
