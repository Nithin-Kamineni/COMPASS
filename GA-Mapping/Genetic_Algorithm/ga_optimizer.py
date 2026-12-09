"""
Genetic search over divisor triples (L2, L1, L0) per loop bound and, for convolutions, one
loop-order index (0..5) per P, Q, R, S.

Fitness = the objective from ``cost_model`` (energy per inference in pJ by default) of a
feasible mapping; infeasible mappings (Eq. con1-con3) get a penalty.

Operators (rev1, P2; each one switchable in ``GAConfig`` and measured in bench/ga_bench.py):
  F1 immigration rate, F2 factor-move mutation, F3 constraint repair, F4 feasibility-seeded
  initial population, F5 local search on the best individual, F6 annealed mutation, F7 fitness
  cache, F9 stall stopping rule, F10 graded penalty, F11 per-dimension uniform crossover,
  F12 NSGA-II (``run_nsga2``), F13 archive of non-dominated (energy, PEs) mappings.

Weight-stationary passes (P3b, D20): with ``ProblemSpec.passes`` the genes of the weight-free
dimensions (``cost_model.pass_dims``) index 4-tuples (L2, L1, L0, L3) from
``divisors.enumerate_quads``; L3 counts passes. Repair resolves a PE violation first by moving an
L2 factor of such a dimension into L3 (energy-neutral). Without ``passes`` the choice lists, the
random draws and therefore every result are exactly the pre-P3b ones.
"""

from __future__ import annotations

import json
import math
import random
import time
from dataclasses import dataclass, field, replace
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import itertools

from .divisors import enumerate_quads, enumerate_triples, get_all_divisors
from .mlir_parser import parse_mlir_layer_file
from .layout_metrics import (
    FitnessWeights,
    LayoutMetrics,
    get_spatial_hierarchy,
)
from .trace_simdram import (
    build_conv2d_trace,
    build_gemm_trace,
    parse_trace_to_layout_inputs,
)
from .milp_analytical import ArchAnalytical
from . import cost_model as cm


@dataclass
class GAConfig:
    """Defaults = the rev1 GA chosen by bench/ga_bench.py (P2, 2026-12-07): pre-rev1 settings
    (population 256, 50 generations, elite 10, tournament 3, crossover 0.85) plus F1
    immigration 0.1, F3 repair, F4 seeded initial population, F6 mutation 0.3 -> 0.05, F10
    graded penalty. F2, F5, F9, F11 are available but off: they did not improve on this set.
    Population 1024, 200 generations, elite 40 since 2026-12-08 (bench population sweep, P3b:
    runs at the best known mapping 611/640 -> 635/640, worst run +7.95% -> +2.89%; about 13 s per
    run). Earlier default: 256 / 50 / 10."""
    population: int = 1024
    generations: int = 200
    crossover_rate: float = 0.85
    # Mutation at last generation (annealing end); mutation_rate_start applies at gen 0.
    mutation_rate: float = 0.05
    mutation_rate_start: float = 0.3
    tournament_k: int = 3
    elite: int = 40
    # Independent runs per search (seeds seed, seed + 1, ...; best kept). Used by the cli
    # (--restarts) and the archive runs; run_ga itself is one run. 2 since 2026-12-08: two runs
    # of 1024 x 200 reached the best known mapping in 320/320 bench pairs.
    restarts: int = 2
    # Replace random non-elite slots with random genomes each generation (exploration).
    immigration_rate: float = 0.1
    seed: int = 0
    factor_move_rate: float = 0.0     # F2: P(extra factor-move mutation) per child
    repair: bool = True               # F3: constraint-directed factor moves after mutation
    seeded_init: bool = True          # F4: initial population from feasible (repaired) genomes
    local_search_evals: int = 0       # F5: eval budget of local search on the best, per call
    local_search_every: int = 1       # F5: call it every k generations
    stall_generations: int = 0        # F9: stop after k generations without improvement (0=off)
    stall_tol: float = 1e-6           # F9: relative improvement that counts
    graded_penalty: bool = True       # F10
    uniform_crossover: bool = False   # F11: per-dimension uniform crossover
    # F15 (P3b, after ATiM's balanced sampling, arXiv 2412.19630 Sec. 5.2.3): during the first
    # ``niching_fraction`` of the generations, elites and parents are drawn evenly from niches
    # of the population instead of from the population as a whole, so no single kind of mapping
    # crowds out the others early. Niche key (``niche_key``): "passes" = floor(log2 T),
    # "loop_order" = the P and Q loop-order genes (conv), "both" = the pair.
    niching: bool = False
    niche_key: str = "both"
    niching_fraction: float = 0.4


@dataclass
class ProblemSpec:
    kernel: str  # "conv2d" | "gemm"
    problem: List[int]
    num_banks: int
    dilation: Tuple[int, int] = (1, 1)
    stride: Tuple[int, int] = (1, 1)
    depthwise: bool = False
    operands_are_activations: bool = False
    num_row: Optional[int] = None
    num_col: Optional[int] = None
    data_width: Optional[int] = None
    mul_lat: Optional[float] = None
    add_lat: Optional[float] = None
    mul_energy: Optional[float] = None
    add_energy: Optional[float] = None
    row_act: Optional[int] = None
    sys_bandwidth: Optional[int] = None
    use_row_proxy: bool = False
    """If set, CLI may merge limits from this JSON (see ``load_problem_json`` ``arch`` key)."""
    arch_json_path: Optional[str] = None
    hw: Optional[cm.Hardware] = None
    objective: str = "energy"        # "energy" | "latency" | "energy_reload" (energy + weight load)
    pe_budget: Optional[int] = None  # PEs this layer may use (default: whole chip)
    passes: bool = False             # P3b: L3 (passes) on the weight-free dims; see ``with_passes``
    max_T: Optional[int] = None      # P3b: largest L3 per dimension (and T per layer); None = no limit
    # precomputed
    triple_choices: List[List[Tuple[int, int, int]]] = field(default_factory=list)
    triple_index: List[Dict[Tuple[int, int, int], int]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.triple_choices:
            pd = cm.pass_dims(self.kernel) if self.passes else ()
            self.triple_choices = [enumerate_quads(b, self.max_T) if i in pd else enumerate_triples(b)
                                   for i, b in enumerate(self.problem)]
        for i, opts in enumerate(self.triple_choices):
            if not opts:
                raise ValueError(f"No valid triples for bound index {i} value {self.problem[i]}")
        if not self.triple_index:
            self.triple_index = [{t: j for j, t in enumerate(o)} for o in self.triple_choices]

    @property
    def n_order_genes(self) -> int:
        return 4 if self.kernel == "conv2d" else 0


def with_passes(spec: "ProblemSpec", passes: bool, max_T: Optional[int] = None) -> "ProblemSpec":
    """Rebuild the factor lists for passes on/off (P3b). ``max_T`` = None means no limit."""
    if max_T is not None and int(max_T) < 1:
        raise ValueError("max_T must be >= 1 or None")
    return replace(spec, passes=bool(passes), max_T=None if max_T is None else int(max_T),
                   triple_choices=[], triple_index=[])


def genome_conv2d_length(n_dims: int) -> int:
    return n_dims + 4  # triple idx per dim + P,Q,R,S loop order


def random_genome(spec: ProblemSpec, rng: random.Random) -> List[int]:
    g: List[int] = []
    for opts in spec.triple_choices:
        g.append(rng.randrange(len(opts)))
    for _ in range(spec.n_order_genes):
        g.append(rng.randrange(6))  # 3! orders of (L2, L1, L0) per spatial loop
    return g


def decode_genome(
    spec: ProblemSpec, genome: Sequence[int]
) -> Tuple[List[Tuple[int, int, int]], Optional[Tuple[int, int, int, int]]]:
    n = len(spec.problem)
    triples = [spec.triple_choices[i][genome[i]] for i in range(n)]
    if spec.kernel == "conv2d":
        combs = (genome[n], genome[n + 1], genome[n + 2], genome[n + 3])
        return triples, combs
    return triples, None


def genome_fingerprint(genome: Sequence[int]) -> Tuple[int, ...]:
    """Stable key for deduplication."""
    return tuple(int(x) for x in genome)


PENALTY_FIT = 1e18


def spec_counts(spec: ProblemSpec, genome: Sequence[int]) -> cm.LayerCounts:
    triples, combs = decode_genome(spec, genome)
    assert spec.hw is not None, "apply_arch_from_file first"
    return cm.layer_counts(
        spec.kernel, spec.problem, triples, combs,
        stride=spec.stride, dilation=spec.dilation, data_width=spec.hw.data_width,
        depthwise=spec.depthwise, operands_are_activations=spec.operands_are_activations,
    )


@dataclass(frozen=True)
class Evaluation:
    fitness: float
    feasible: bool
    counts: cm.LayerCounts
    breakdown: cm.Breakdown
    viol: cm.Violations
    hw: Optional[cm.Hardware] = None


def evaluate_full(spec: ProblemSpec, genome: Sequence[int]) -> Evaluation:
    c = spec_counts(spec, genome)
    hw = spec.hw
    v = cm.violations(c, hw, spec.pe_budget, spec.max_T)
    b = cm.evaluate(c, hw)
    if spec.objective == "latency":
        obj = b.latency
    elif spec.objective == "energy_reload":
        # energy per inference + loading the layer's weights (methods that reload every layer,
        # e.g. the CIMWise baseline: its cost model counts the weights' DRAM accesses, D27)
        obj = b.total + b.e_filt_once
    else:
        obj = b.total
    return Evaluation(fitness=float(obj), feasible=v.feasible, counts=c, breakdown=b, viol=v, hw=hw)


def penalized(ev: Evaluation, graded: bool) -> float:
    if ev.feasible:
        return ev.fitness
    if graded:
        return PENALTY_FIT * (1.0 + ev.viol.total)
    return PENALTY_FIT


def evaluate_genome(
    spec: ProblemSpec,
    genome: Sequence[int],
    weights: Optional[FitnessWeights] = None,
) -> Tuple[float, str, LayoutMetrics, float]:
    """Legacy signature: (fitness, trace, metrics, balance=0). Builds the SimDRAM trace text."""
    ev = evaluate_full(spec, genome)
    trace = genome_trace(spec, genome)
    _k, _loops, ptags, dims, _cm = parse_trace_to_layout_inputs(trace)
    m = get_spatial_hierarchy(ptags, dims)
    return (ev.fitness if ev.feasible else PENALTY_FIT), trace, m, 0


def genome_trace(spec: ProblemSpec, genome: Sequence[int]) -> str:
    """SimDRAM trace of the data layout. With passes (P3b) the layout is that of the T = 1
    mapping (L2 x L3, L1, L0); the T passes run its PEs in T groups on the same PEs."""
    triples, combs = decode_genome(spec, genome)
    triples = [(t[0] * t[3], t[1], t[2]) if len(t) == 4 else tuple(t) for t in triples]
    if spec.kernel == "conv2d":
        return build_conv2d_trace(spec.problem, spec.dilation, spec.stride, triples, combs)
    return build_gemm_trace(spec.problem, triples)


# ------------------------------------------------------------------------- #
# Fitness with cache (F7) and archive (F13)                                  #
# ------------------------------------------------------------------------- #

class Fitness:
    """Memoized penalized fitness (F7). With ``archive=True`` it also keeps every feasible
    mapping that is non-dominated in (energy per inference, energy + one-time weight load,
    PEs, latency) - the per-layer archive the whole-model allocator chooses from (F13, P3;
    latency added in P3b, where mappings that differ only in T have equal energy)."""

    def __init__(self, spec: ProblemSpec, graded: bool = False, archive: bool = False):
        self.spec = spec
        self.graded = graded
        self.cache: Dict[Tuple[int, ...], float] = {}
        self.evals = 0          # distinct genomes evaluated
        self.calls = 0
        self.keep_archive = archive
        # genome -> archive_point(...)
        self.archive: Dict[Tuple[int, ...], Tuple[float, ...]] = {}

    def __call__(self, g: Sequence[int]) -> float:
        self.calls += 1
        k = tuple(g)
        f = self.cache.get(k)
        if f is None:
            ev = evaluate_full(self.spec, g)
            f = penalized(ev, self.graded)
            self.cache[k] = f
            self.evals += 1
            if self.keep_archive and ev.feasible:
                archive_add(self.archive, k, ev)
        return f


def archive_point(ev: "Evaluation") -> Tuple[float, ...]:
    """(energy, energy + weight load, PEs, latency, t_io, t_compute, weight-load energy,
    weight bits on the host link per reload, weight bits written into the arrays per reload,
    passes T).
    Attention GEMMs have no resident weights: their second operand is already charged every
    inference (energy and I/O time), so their reload terms are 0."""
    b, c = ev.breakdown, ev.counts
    if c.operands_are_activations:
        host_bits = array_bits = 0.0
    else:
        host_bits = float(cm._host_bits(c.bits_filt, c.unique_filt_bits, ev_hw(ev)))
        array_bits = float(c.bits_filt)
    # t_io slot = host I/O + input copies (knob input_copy_time): both precede the compute, so a
    # pipelined layer group (allocator) keeps them off the overlapped part, like the host I/O
    return (b.total, b.total + b.e_filt_once, float(c.n_pe), b.latency, b.t_io + b.t_copy, b.t_compute,
            b.e_filt_once, host_bits, array_bits, float(c.passes))


def ev_hw(ev: "Evaluation") -> cm.Hardware:
    return ev.hw


def archive_add(archive: Dict[Tuple[int, ...], Tuple[float, ...]], k: Tuple[int, ...],
                ev: "Evaluation") -> bool:
    """Keep points non-dominated in (energy, energy + weight load, PEs, latency)."""
    return archive_add_point(archive, k, archive_point(ev))


def archive_add_point(archive: Dict[Tuple[int, ...], Tuple[float, ...]], k: Tuple[int, ...],
                      p: Tuple[float, ...]) -> bool:
    """``archive_add`` for a point computed elsewhere (``archive_point`` layout), e.g. a converted
    baseline mapping that pays inter-subarray copies (baselines/import_optipim.rule2_point)."""
    key = p[:4]
    for q in archive.values():
        if all(a <= b for a, b in zip(q[:4], key)):
            return False
    for k2 in [k2 for k2, q in archive.items() if all(a <= b for a, b in zip(key, q[:4]))]:
        del archive[k2]
    archive[k] = p
    return True


# ------------------------------------------------------------------------- #
# Operators                                                                  #
# ------------------------------------------------------------------------- #

def tournament_select(
    pop: List[List[int]], fitness: List[float], k: int, rng: random.Random
) -> List[int]:
    """k-tournament: pick the best of k random individuals (lower fitness is better)."""
    n = len(pop)
    if n == 0:
        return []
    kt = max(1, min(k, n))
    best_i = rng.randrange(n)
    for _ in range(kt - 1):
        j = rng.randrange(n)
        if fitness[j] < fitness[best_i]:
            best_i = j
    return pop[best_i][:]


def _mutation_rate_for_generation(cfg: GAConfig, gen_index: int) -> float:
    """Linear anneal from mutation_rate_start (gen 0) to mutation_rate (last gen)."""
    a, b = cfg.mutation_rate_start, cfg.mutation_rate
    if cfg.generations <= 1:
        return b
    t = gen_index / float(cfg.generations - 1)
    return a + (b - a) * t


def crossover(
    p1: List[int], p2: List[int], rng: random.Random, rate: float
) -> Tuple[List[int], List[int]]:
    """Single-point crossover (pre-rev1)."""
    if rng.random() > rate or len(p1) < 2:
        return p1[:], p2[:]
    pt = rng.randrange(1, len(p1))
    c1 = p1[:pt] + p2[pt:]
    c2 = p2[:pt] + p1[pt:]
    return c1, c2


# conv genome: dims N,K,P,Q,C,R,S = 0..6; order genes at 7..10 for P,Q,R,S
_CONV_ORDER_GENE = {2: 7, 3: 8, 5: 9, 6: 10}


def crossover_uniform_dim(
    spec: ProblemSpec, p1: List[int], p2: List[int], rng: random.Random, rate: float
) -> Tuple[List[int], List[int]]:
    """F11: swap each dimension's (triple, loop-order) genes with probability 0.5."""
    if rng.random() > rate:
        return p1[:], p2[:]
    c1, c2 = p1[:], p2[:]
    for i in range(len(spec.problem)):
        if rng.random() < 0.5:
            idx = [i]
            if spec.kernel == "conv2d" and i in _CONV_ORDER_GENE:
                idx.append(_CONV_ORDER_GENE[i])
            for j in idx:
                c1[j], c2[j] = c2[j], c1[j]
    return c1, c2


def mutate(spec: ProblemSpec, genome: List[int], rate: float, rng: random.Random) -> None:
    """Per-gene uniform reset (pre-rev1)."""
    n = len(spec.problem)
    for i in range(len(genome)):
        if rng.random() > rate:
            continue
        if i < n:
            genome[i] = rng.randrange(len(spec.triple_choices[i]))
        else:
            genome[i] = rng.randrange(6)


_PF_CACHE: Dict[int, List[int]] = {}


def prime_factors(n: int) -> List[int]:
    r = _PF_CACHE.get(n)
    if r is not None:
        return r
    f, d, m = [], 2, n
    while d * d <= m:
        while m % d == 0:
            f.append(d)
            m //= d
        d += 1
    if m > 1:
        f.append(m)
    _PF_CACHE[n] = f
    return f


def factor_move(spec: ProblemSpec, genome: List[int], rng: random.Random) -> bool:
    """F2: move a factor of one or two levels of one dimension into another level
    (e.g. (4,6,2) -> (2,2,12)). The product is preserved, so the gene stays valid."""
    dims = [i for i in range(len(spec.problem)) if spec.problem[i] > 1]
    if not dims:
        return False
    i = rng.choice(dims)
    t = list(spec.triple_choices[i][genome[i]])
    dst = rng.randrange(len(t))
    srcs = [j for j in range(len(t)) if j != dst and t[j] > 1]
    if not srcs:
        return False
    rng.shuffle(srcs)
    for s in srcs[: rng.randint(1, len(srcs))]:
        pf = prime_factors(t[s])
        take = 1
        for p in rng.sample(pf, rng.randint(1, len(pf))):
            take *= p
        t[s] //= take
        t[dst] *= take
    j = spec.triple_index[i].get(tuple(t))
    if j is None:          # L3 above max_T: not in the choice list
        return False
    genome[i] = j
    return True


def _move_one(spec: ProblemSpec, genome: List[int], i: int, src: int, dst: int) -> bool:
    """Move the smallest prime factor of level ``src`` of dim ``i`` to level ``dst``
    (levels indexed as in the tuple: 0 = L2, 1 = L1, 2 = L0, 3 = L3 passes)."""
    t = list(spec.triple_choices[i][genome[i]])
    if t[src] <= 1:
        return False
    p = prime_factors(t[src])[0]
    t[src] //= p
    t[dst] *= p
    genome[i] = spec.triple_index[i][tuple(t)]
    return True


def repair(spec: ProblemSpec, genome: List[int], rng: random.Random, max_moves: int = 8) -> None:
    """F3: factor moves aimed at the violated constraint, up to ``max_moves``:
    rows (level 0 too large) -> move an L0 factor to L1 or L2; columns (L1 product too large)
    -> move an L1 factor to L2 or L0; PEs (L2 product too large) -> move an L2 factor to L0/L1.
    With passes (P3b) a PE violation is first resolved by moving an L2 factor of a weight-free
    dimension into L3 (same energy, T grows), as long as T stays within ``max_T``."""
    for _ in range(max_moves):
        c = spec_counts(spec, genome)
        v = cm.violations(c, spec.hw, spec.pe_budget, spec.max_T)
        if v.feasible:
            return
        worst = max((v.row, "row"), (v.col, "col"), (v.pe, "pe"), (v.t, "t"))[1]
        n = len(spec.problem)
        if worst == "t":   # too many passes (max_T): move an L3 factor back to L2
            cand = [i for i in cm.pass_dims(spec.kernel) if spec.triple_choices[i][genome[i]][3] > 1]
            _move_one(spec, genome, rng.choice(cand), 3, 0)
            continue
        if worst == "pe" and spec.passes:
            cand3 = [i for i in cm.pass_dims(spec.kernel)
                     if spec.triple_choices[i][genome[i]][0] > 1
                     and (spec.max_T is None or c.passes * prime_factors(
                         spec.triple_choices[i][genome[i]][0])[0] <= spec.max_T)]
            if cand3:
                _move_one(spec, genome, rng.choice(cand3), 0, 3)
                continue
        if worst == "row":
            src, dsts = 2, (1, 0)
        elif worst == "col":
            src, dsts = 1, (0, 2)
        else:
            src, dsts = 0, (2, 1)
        cand = [i for i in range(n) if spec.triple_choices[i][genome[i]][src] > 1]
        if not cand:
            return
        i = rng.choice(cand)
        dst = dsts[0]
        if worst == "pe":
            # prefer L1 when columns have room, else L0
            dst = 1 if c.col_pe < spec.hw.num_col else 2
        elif worst == "row":
            dst = 1 if c.col_pe < spec.hw.num_col else 0
        elif worst == "col":
            dst = 0 if (spec.pe_budget or spec.hw.max_pe) > c.n_pe else 2
        _move_one(spec, genome, i, src, dst)


def local_search(spec: ProblemSpec, g: List[int], fit: Fitness, rng: random.Random,
                 max_evals: int) -> float:
    """F5: first-improvement hill climb on the best genome with single prime-factor moves
    between levels and loop-order changes, then pairwise moves of two dimensions."""
    n = len(spec.problem)
    best = fit(g)
    start = fit.evals

    def nbrs(i: int) -> List[int]:
        if i >= n:
            return [c for c in range(6) if c != g[i]]
        t = spec.triple_choices[i][g[i]]
        out = set()
        for s_ in range(len(t)):
            for p in set(prime_factors(t[s_])) if t[s_] > 1 else ():
                for d_ in range(len(t)):
                    if d_ != s_:
                        u = list(t)
                        u[s_] //= p
                        u[d_] *= p
                        j = spec.triple_index[i].get(tuple(u))
                        if j is not None:      # None: L3 above max_T
                            out.add(j)
        return list(out)

    genes = list(range(len(g)))
    improved = True
    while improved and fit.evals - start < max_evals:
        improved = False
        rng.shuffle(genes)
        for i in genes:
            for c in nbrs(i):
                old = g[i]
                g[i] = c
                f = fit(g)
                if f < best:
                    best, improved = f, True
                    break
                g[i] = old
                if fit.evals - start >= max_evals:
                    break
            if improved or fit.evals - start >= max_evals:
                break
        if improved:
            continue
        # pairwise moves (escape single-move local optima)
        dims = list(range(n))
        rng.shuffle(dims)
        for a in dims:
            for b in dims:
                if b <= a:
                    continue
                for ca in nbrs(a):
                    oa = g[a]
                    g[a] = ca
                    for cb in nbrs(b):
                        ob = g[b]
                        g[b] = cb
                        f = fit(g)
                        if f < best:
                            best, improved = f, True
                            break
                        g[b] = ob
                    if improved:
                        break
                    g[a] = oa
                    if fit.evals - start >= max_evals:
                        break
                if improved or fit.evals - start >= max_evals:
                    break
            if improved or fit.evals - start >= max_evals:
                break
    return best


# ------------------------------------------------------------------------- #
# Passes: T-variants of a mapping (P3b)                                      #
# ------------------------------------------------------------------------- #

def pass_variants(spec: ProblemSpec, genome: Sequence[int],
                  max_T: Optional[int] = None) -> List[List[int]]:
    """Every mapping that differs from ``genome`` only in how each weight-free dimension's
    L2 x L3 product is split between L2 (PEs) and L3 (passes), with T <= ``max_T`` (default
    ``spec.max_T``). All variants have the same energy per inference (cost_model, P3b); they
    trade PEs and weight copies against compute time. Includes ``genome`` itself."""
    if not spec.passes:
        return [list(genome)]
    max_T = spec.max_T if max_T is None else max_T
    pd = cm.pass_dims(spec.kernel)
    opts = []
    for i in pd:
        t = spec.triple_choices[i][genome[i]]
        m = t[0] * t[3]
        opts.append([(i, (m // x, t[1], t[2], x)) for x in get_all_divisors(m)
                     if spec.max_T is None or x <= spec.max_T])
    out = []
    for combo in itertools.product(*opts):
        T = math.prod(q[3] for _i, q in combo)
        if max_T is not None and T > max_T:
            continue
        g = list(genome)
        for i, q in combo:
            g[i] = spec.triple_index[i][q]
        out.append(g)
    return out


def normalize_passes(spec: ProblemSpec, genome: Sequence[int]) -> List[int]:
    """The variant of ``genome`` (``pass_variants``) that fits ``spec.pe_budget`` with the
    smallest latency (ties: fewer PEs, then fewer passes) among those whose objective is not
    worse than ``genome``'s. For weight layers every variant has the same energy; attention
    GEMMs store their stationary activation T times fewer, so more passes can lower energy there
    and a variant with fewer passes may cost more (it is then not taken)."""
    e0 = evaluate_full(spec, genome)
    f0 = e0.fitness
    best, key = list(genome), None
    for g in pass_variants(spec, genome):
        ev = evaluate_full(spec, g)
        if not ev.feasible or ev.fitness > f0 * (1 + 1e-12):
            continue
        k = (ev.fitness, ev.breakdown.latency, ev.counts.n_pe, ev.counts.passes)
        if key is None or k < key:
            best, key = g, k
    return best


def expand_archive(spec: ProblemSpec, merged: Dict[Tuple[int, ...], Tuple[float, ...]]) -> int:
    """Add every pass variant of every archived mapping (P3b): same energy, other PE/latency.
    Used by our archive runs (tools/fit_report.py) and the baseline harness alike. Returns the
    number of feasible variants evaluated."""
    n = 0
    for g in list(merged):
        for h in pass_variants(spec, g):
            ev = evaluate_full(spec, h)
            if ev.feasible:
                archive_add(merged, tuple(h), ev)
                n += 1
    return n


def method_archive(spec: ProblemSpec, genomes: Sequence[Sequence[int]],
                   max_T: Optional[int] = None) -> Dict[Tuple[int, ...], Tuple[float, ...]]:
    """Fairness rule (D20, hand-off to session C): any method's mappings get the same pass loop
    and the same allocator. ``genomes`` may come from a spec without passes: the choice lists of a
    passes spec start with the same triples in the same order, so the indices are unchanged.
    Returns the non-dominated archive of the genomes and all their feasible pass variants, ready
    for ``allocator.points_from_archive`` and ``allocator.plan_model``."""
    arc: Dict[Tuple[int, ...], Tuple[float, ...]] = {}
    for g in genomes:
        for h in pass_variants(spec, g, max_T):
            ev = evaluate_full(spec, h)
            if ev.feasible:
                archive_add(arc, tuple(h), ev)
    return arc


# ------------------------------------------------------------------------- #
# GA driver                                                                  #
# ------------------------------------------------------------------------- #

@dataclass
class GAStats:
    evals: int = 0
    generations_run: int = 0
    seconds: float = 0.0
    curve: List[float] = field(default_factory=list)
    archive: Dict[Tuple[int, ...], Tuple[float, ...]] = field(default_factory=dict)


def _niche_of(spec: ProblemSpec, g: Sequence[int], key: str) -> Tuple[int, ...]:
    out: Tuple[int, ...] = ()
    if key in ("passes", "both"):
        T = 1
        for i in (cm.pass_dims(spec.kernel) if spec.passes else ()):
            T *= spec.triple_choices[i][g[i]][3]
        out += (T.bit_length() - 1,)
    if key in ("loop_order", "both") and spec.kernel == "conv2d":
        n = len(spec.problem)
        out += (g[n], g[n + 1])        # loop orders of P and Q
    if key not in ("passes", "loop_order", "both"):
        raise ValueError(f"niche_key {key!r}")
    return out


def _niches(spec, pop, f, key) -> List[List[int]]:
    """Population indices grouped by niche, each group sorted best first."""
    groups: Dict[Tuple[int, ...], List[int]] = {}
    for i, g in enumerate(pop):
        groups.setdefault(_niche_of(spec, g, key), []).append(i)
    return [sorted(v, key=lambda i: f[i]) for _k, v in sorted(groups.items())]


def _balanced_elites(niches: List[List[int]], n: int) -> List[int]:
    """Round-robin over niches (best niches first), taking each niche's next best."""
    order = sorted(niches, key=lambda v: v[0])
    out, depth = [], 0
    while len(out) < n and any(depth < len(v) for v in order):
        for v in order:
            if depth < len(v) and len(out) < n:
                out.append(v[depth])
        depth += 1
    return out


def _niche_tournament(pop, f, niches, k, rng) -> List[int]:
    v = niches[rng.randrange(len(niches))]
    best = v[rng.randrange(len(v))]
    for _ in range(max(1, min(k, len(v))) - 1):
        j = v[rng.randrange(len(v))]
        if f[j] < f[best]:
            best = j
    return pop[best][:]


def _initial_population(spec: ProblemSpec, cfg: GAConfig, rng: random.Random,
                        fit: Fitness) -> List[List[int]]:
    if not cfg.seeded_init:
        return [random_genome(spec, rng) for _ in range(cfg.population)]
    pop: List[List[int]] = []
    tries = 0
    while len(pop) < cfg.population and tries < 50 * cfg.population:
        g = random_genome(spec, rng)
        tries += 1
        if cfg.repair:
            repair(spec, g, rng)
        if fit(g) < PENALTY_FIT:
            pop.append(g)
    while len(pop) < cfg.population:
        pop.append(random_genome(spec, rng))
    return pop


def run_ga(
    spec: ProblemSpec,
    cfg: Optional[GAConfig] = None,
    weights: Optional[FitnessWeights] = None,
    stats: Optional[GAStats] = None,
    keep_archive: bool = False,
) -> Tuple[List[int], float, str, LayoutMetrics]:
    """Returns (best_genome, best_fitness, best_trace, metrics). Fills ``stats`` if given."""
    cfg = cfg or GAConfig()
    t0 = time.time()
    rng = random.Random(cfg.seed)
    fit = Fitness(spec, graded=cfg.graded_penalty, archive=keep_archive)
    pop = _initial_population(spec, cfg, rng, fit)
    f = [fit(g) for g in pop]
    curve = [min(f)]
    best_seen = min(f)
    stall = 0
    gens_run = 0
    for gen in range(cfg.generations):
        gens_run = gen + 1
        mrate = _mutation_rate_for_generation(cfg, gen)
        ranked = sorted(range(len(pop)), key=lambda i: f[i])
        niches = None
        if cfg.niching and gen < cfg.niching_fraction * cfg.generations:
            niches = _niches(spec, pop, f, cfg.niche_key)
        if niches is None:
            new_pop: List[List[int]] = [pop[ranked[i]][:] for i in range(min(cfg.elite, len(pop)))]
        else:
            new_pop = [pop[i][:] for i in _balanced_elites(niches, min(cfg.elite, len(pop)))]
        while len(new_pop) < cfg.population:
            if niches is None:
                p1 = tournament_select(pop, f, cfg.tournament_k, rng)
                p2 = tournament_select(pop, f, cfg.tournament_k, rng)
            else:  # F15: pick a niche uniformly, then a tournament inside it
                p1 = _niche_tournament(pop, f, niches, cfg.tournament_k, rng)
                p2 = _niche_tournament(pop, f, niches, cfg.tournament_k, rng)
            if cfg.uniform_crossover:
                c1, c2 = crossover_uniform_dim(spec, p1, p2, rng, cfg.crossover_rate)
            else:
                c1, c2 = crossover(p1, p2, rng, cfg.crossover_rate)
            for c in (c1, c2):
                mutate(spec, c, mrate, rng)
                if cfg.factor_move_rate and rng.random() < cfg.factor_move_rate:
                    factor_move(spec, c, rng)
                if cfg.repair:
                    repair(spec, c, rng)
            new_pop.append(c1)
            if len(new_pop) < cfg.population:
                new_pop.append(c2)
        elite_n = min(cfg.elite, len(new_pop))
        imm = min(int(cfg.immigration_rate * cfg.population), max(0, cfg.population - elite_n))
        if imm > 0:
            pool = list(range(elite_n, cfg.population))
            rng.shuffle(pool)
            for idx in pool[:imm]:
                g = random_genome(spec, rng)
                if cfg.repair:
                    repair(spec, g, rng)
                new_pop[idx] = g
        pop = new_pop[: cfg.population]
        f = [fit(g) for g in pop]
        if cfg.local_search_evals > 0 and (gen % max(1, cfg.local_search_every) == 0):
            b = min(range(len(pop)), key=lambda i: f[i])
            if f[b] < PENALTY_FIT:
                f[b] = local_search(spec, pop[b], fit, rng, cfg.local_search_evals)
        cur = min(f)
        curve.append(cur)
        if cur < best_seen * (1.0 - cfg.stall_tol) or (best_seen >= PENALTY_FIT > cur):
            best_seen = cur
            stall = 0
        else:
            stall += 1
            if cfg.stall_generations and stall >= cfg.stall_generations and cur < PENALTY_FIT:
                break
    best_i = min(range(len(pop)), key=lambda i: f[i])
    if spec.passes and f[best_i] < PENALTY_FIT:
        # same energy, smallest latency among the best mapping's L2/L3 splits
        pop[best_i] = normalize_passes(spec, pop[best_i])
        f[best_i] = fit(pop[best_i])
    if stats is not None:
        stats.evals = fit.evals
        stats.generations_run = gens_run
        stats.seconds = time.time() - t0
        stats.curve = curve
        stats.archive = dict(fit.archive)
    trace = genome_trace(spec, pop[best_i])
    _k, _loops, ptags, dims, _cmap = parse_trace_to_layout_inputs(trace)
    m = get_spatial_hierarchy(ptags, dims)
    return pop[best_i], f[best_i], trace, m


def run_ga_with_restarts(
    spec: ProblemSpec,
    cfg: Optional[GAConfig] = None,
    weights: Optional[FitnessWeights] = None,
    restarts: int = 1,
    top_k: int = 1,
) -> List[Tuple[List[int], float, str, LayoutMetrics, float]]:
    """
    Run GA with multiple base seeds; merge results and return up to ``top_k``
    distinct solutions (dedupe by genome), lowest fitness first.

    Each entry: (genome, fitness, trace, metrics, balance_raw=0).
    """
    cfg = cfg or GAConfig()
    restarts = max(1, restarts)
    top_k = max(1, top_k)

    merged: List[Tuple[List[int], float, str, LayoutMetrics, float]] = []
    for r in range(restarts):
        c = replace(cfg, seed=cfg.seed + r)
        g, f, trace, m = run_ga(spec, c, weights)
        merged.append((g, f, trace, m, 0))
        print("restarts", r, "fitness", f)

    merged.sort(key=lambda x: x[1])
    seen: set[Tuple[int, ...]] = set()
    out: List[Tuple[List[int], float, str, LayoutMetrics, float]] = []
    for item in merged:
        fp = genome_fingerprint(item[0])
        if fp in seen:
            continue
        seen.add(fp)
        out.append(item)
        if len(out) >= top_k:
            break
    return out


# ------------------------------------------------------------------------- #
# Loading                                                                    #
# ------------------------------------------------------------------------- #

def load_arch_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_problem_json(path: str) -> ProblemSpec:
    with open(path, "r", encoding="utf-8") as f:
        data: Dict[str, Any] = json.load(f)
    kernel = data["kernel"]
    problem = [int(x) for x in data["problem"]]
    num_banks = int(data["num_banks"])
    dil = data.get("dilation", [1, 1])
    st = data.get("stride", [1, 1])
    if kernel == "conv2d":
        if len(problem) != 7:
            raise ValueError("conv2d expects 7 problem dimensions")
    elif kernel == "gemm":
        if len(problem) != 5:
            raise ValueError("gemm expects 5 problem dimensions")
    else:
        raise ValueError("kernel must be conv2d or gemm")
    arch_json = data.get("arch")
    return ProblemSpec(
        kernel=kernel,
        problem=problem,
        num_banks=num_banks,
        dilation=(int(dil[0]), int(dil[1])),
        stride=(int(st[0]), int(st[1])),
        depthwise=bool(data.get("depthwise", False)),
        operands_are_activations=bool(data.get("operands_are_activations", False)),
        num_row=None if data.get("num_row") is None else int(data["num_row"]),
        num_col=None if data.get("num_col") is None else int(data["num_col"]),
        data_width=None if data.get("data_width") is None else int(data["data_width"]),
        use_row_proxy=bool(data.get("use_row_proxy", False)),
        arch_json_path=None if arch_json is None else str(arch_json),
    )


def load_problem_mlir(path: str) -> ProblemSpec:
    """Build ``ProblemSpec`` from a single-layer Linalg MLIR file (see ``mlir_parser``).
    ``num_banks`` in the MLIR files is ignored for capacity (A3); capacity comes from dram.json."""
    parsed = parse_mlir_layer_file(path)
    return ProblemSpec(
        kernel=parsed.kernel,
        problem=list(parsed.problem),
        num_banks=parsed.num_banks,
        dilation=parsed.dilation,
        stride=parsed.stride,
        depthwise=parsed.depthwise,
        operands_are_activations=parsed.operands_are_activations,
        arch_json_path=None,
    )


def substrate_of(framework_name: str) -> str:
    """CLI ``--framework-map`` value -> dram.json substrate key."""
    f = framework_name.lower()
    if f in ("majority", "maj", "simdram", "sim-dram"):
        return "majority"
    if f == "magic":
        return "magic"
    raise ValueError(f"unknown substrate {framework_name!r}")


def apply_arch_from_file(spec: ProblemSpec, arch_path: str, frameworkName: str,
                         hw_overrides: Optional[Dict[str, object]] = None) -> ProblemSpec:
    """Attach the hardware of ``dram.json`` (substrate ``frameworkName``: magic | majority).
    ``spec.num_row`` (if set, e.g. 256 - scheduler reserve) overrides ``numRow``."""
    hw = cm.load_hardware(arch_path, substrate_of(frameworkName), spec.num_row, hw_overrides)
    return replace(
        spec,
        num_row=hw.num_row,
        num_col=hw.num_col,
        data_width=hw.data_width,
        mul_lat=hw.l_mul,
        add_lat=hw.l_add,
        mul_energy=hw.e_mul,
        add_energy=hw.e_add,
        num_banks=hw.max_pe,
        hw=hw,
    )


def with_num_row(spec: ProblemSpec, num_row: int) -> ProblemSpec:
    """Row budget for a scheduler (256 - reserved intermediate rows)."""
    assert spec.hw is not None
    return replace(spec, num_row=int(num_row), hw=spec.hw.with_rows(num_row))


def spec_to_arch_analytical(spec: ProblemSpec) -> Optional[ArchAnalytical]:
    """Legacy view of the hardware for the analytical print block."""
    if spec.hw is None:
        return None
    hw = spec.hw
    return ArchAnalytical(
        num_row=hw.num_row, num_col=hw.num_col, sys_bandwidth=int(hw.ch_bw),
        data_width=hw.data_width, row_act=0, mul_lat=hw.l_mul, add_lat=hw.l_add,
        mul_energy=hw.e_mul, add_energy=hw.e_add,
    )


def load_knobs_json(path: str) -> Dict[str, float]:
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return {k: float(v) for k, v in raw.items()}


# ------------------------------------------------------------------------- #
# F12: NSGA-II on (energy, latency)                                          #
# ------------------------------------------------------------------------- #

def _nondominated_sort(objs: List[Tuple[float, float]]) -> List[List[int]]:
    n = len(objs)
    S = [[] for _ in range(n)]
    cnt = [0] * n
    fronts: List[List[int]] = [[]]
    for p in range(n):
        for q in range(n):
            if p == q:
                continue
            a, b = objs[p], objs[q]
            if a[0] <= b[0] and a[1] <= b[1] and a != b:
                S[p].append(q)
            elif b[0] <= a[0] and b[1] <= a[1] and a != b:
                cnt[p] += 1
        if cnt[p] == 0:
            fronts[0].append(p)
    i = 0
    while fronts[i]:
        nxt = []
        for p in fronts[i]:
            for q in S[p]:
                cnt[q] -= 1
                if cnt[q] == 0:
                    nxt.append(q)
        i += 1
        fronts.append(nxt)
    return fronts[:-1]


def _crowding(front: List[int], objs: List[Tuple[float, float]]) -> Dict[int, float]:
    d = {i: 0.0 for i in front}
    for m in range(2):
        srt = sorted(front, key=lambda i: objs[i][m])
        lo, hi = objs[srt[0]][m], objs[srt[-1]][m]
        d[srt[0]] = d[srt[-1]] = math.inf
        if hi > lo:
            for k in range(1, len(srt) - 1):
                d[srt[k]] += (objs[srt[k + 1]][m] - objs[srt[k - 1]][m]) / (hi - lo)
    return d


def run_nsga2(spec: ProblemSpec, cfg: Optional[GAConfig] = None
              ) -> List[Tuple[List[int], float, float]]:
    """F12: NSGA-II (non-dominated sorting + crowding distance) on (energy, latency).
    Same encoding, mutation, factor moves and repair as ``run_ga``. Infeasible genomes are ranked
    behind every feasible one, by total violation. Returns the final non-dominated front as (genome, energy pJ, latency ns)."""
    cfg = cfg or GAConfig()
    rng = random.Random(cfg.seed)
    cache: Dict[Tuple[int, ...], Tuple[float, float]] = {}

    def obj(g):
        k = tuple(g)
        v = cache.get(k)
        if v is None:
            ev = evaluate_full(spec, g)
            if ev.feasible:
                v = (ev.breakdown.total, ev.breakdown.latency)
            else:  # constraint domination: any feasible beats any infeasible; less violation wins
                pen = PENALTY_FIT * (1.0 + ev.viol.total)
                v = (pen, pen)
            cache[k] = v
        return v

    dummy = Fitness(spec)
    pop = _initial_population(spec, cfg, rng, dummy)
    for gen in range(cfg.generations):
        objs = [obj(g) for g in pop]
        fronts = _nondominated_sort(objs)
        rank, crowd = {}, {}
        for r, fr in enumerate(fronts):
            for i in fr:
                rank[i] = r
            crowd.update(_crowding(fr, objs))

        def better(i, j):
            return (rank[i], -crowd[i]) < (rank[j], -crowd[j])

        def select():
            i, j = rng.randrange(len(pop)), rng.randrange(len(pop))
            return pop[i][:] if better(i, j) else pop[j][:]

        mrate = _mutation_rate_for_generation(cfg, gen)
        kids: List[List[int]] = []
        while len(kids) < cfg.population:
            if cfg.uniform_crossover:
                c1, c2 = crossover_uniform_dim(spec, select(), select(), rng, cfg.crossover_rate)
            else:
                c1, c2 = crossover(select(), select(), rng, cfg.crossover_rate)
            for c in (c1, c2):
                mutate(spec, c, mrate, rng)
                if cfg.factor_move_rate and rng.random() < cfg.factor_move_rate:
                    factor_move(spec, c, rng)
                if cfg.repair:
                    repair(spec, c, rng)
                kids.append(c)
        union = pop + kids[: cfg.population]
        # dedupe so the front is not filled with copies
        seen, uniq = set(), []
        for g in union:
            k = tuple(g)
            if k not in seen:
                seen.add(k)
                uniq.append(g)
        uobjs = [obj(g) for g in uniq]
        nxt: List[List[int]] = []
        for fr in _nondominated_sort(uobjs):
            if len(nxt) + len(fr) <= cfg.population:
                nxt += [uniq[i] for i in fr]
            else:
                cd = _crowding(fr, uobjs)
                fr = sorted(fr, key=lambda i: -cd[i])
                nxt += [uniq[i] for i in fr[: cfg.population - len(nxt)]]
                break
        while len(nxt) < cfg.population:
            nxt.append(random_genome(spec, rng))
        pop = nxt
    objs = [obj(g) for g in pop]
    front = _nondominated_sort(objs)[0]
    out, seen = [], set()
    for i in sorted(front, key=lambda i: objs[i]):
        if objs[i][0] < PENALTY_FIT and tuple(pop[i]) not in seen:
            seen.add(tuple(pop[i]))
            out.append((pop[i], objs[i][0], objs[i][1]))
    return out
