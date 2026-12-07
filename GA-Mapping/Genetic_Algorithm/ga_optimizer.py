"""
Genetic algorithm over divisor triples and (Conv2D) comb indices for SimDRAM fitness.

Composite objective: log1p(sequential_steps) + balance across (L2,L1,L0) + optional
spatial column term; optional dram.json limits (coarse vs full MILP).

Optional MILP PUM-style cost uses finalOutCostVar and finalInCostVar (bandwidth-normalized
I/O and row activation on input), optionally mul and red terms with knobs.json weights.
FitnessWeights.w_milp_pum blends this cost; milp_pum_primary minimizes it alone (legal trace
only). Default composite path still enforces num_banks vs spatial_banks.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .divisors import enumerate_triples
from .mlir_parser import parse_mlir_layer_file
from .layout_metrics import (
    FitnessWeights,
    LayoutMetrics,
    composite_fitness,
    get_spatial_hierarchy,
)
from .trace_simdram import (
    build_conv2d_trace,
    build_gemm_trace,
    parse_trace_to_layout_inputs,
)
from .milp_analytical import (
    ArchAnalytical,
    compute_conv2d_analytical,
    compute_gemm_analytical,
    pum_milp_objective,
)


@dataclass
class GAConfig:
    population: int = 64
    generations: int = 1000
    crossover_rate: float = 0.85
    # Mutation at last generation (annealing end); use mutation_rate_start for gen 0.
    mutation_rate: float = 0.12
    mutation_rate_start: float = 0.12
    tournament_k: int = 3
    elite: int = 2
    # Replace random non-elite slots with random genomes each generation (exploration).
    immigration_rate: float = 0.0
    seed: int = 0


@dataclass
class ProblemSpec:
    kernel: str  # "conv2d" | "gemm"
    problem: List[int]
    num_banks: int
    dilation: Tuple[int, int] = (1, 1)
    stride: Tuple[int, int] = (1, 1)
    num_row: Optional[int] = None
    num_col: Optional[int] = None
    data_width: Optional[int] = None
    mul_lat: Optional[int] = None
    add_lat: Optional[int] = None
    mul_energy: Optional[int] = None
    add_energy: Optional[int] = None
    row_act: Optional[int] = None
    sys_bandwidth: Optional[int] = None
    use_row_proxy: bool = False
    """If set, CLI may merge limits from this JSON (see ``load_problem_json`` ``arch`` key)."""
    arch_json_path: Optional[str] = None
    mapping_framework: str = "ALL"  # "ASIC", "HEUR", "PIMDL", "TIME", or "ALL"
    # precomputed
    triple_choices: List[List[Tuple[int, int, int]]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.triple_choices:
            self.triple_choices = [
                enumerate_triples(b) for b in self.problem
            ]
        for i, opts in enumerate(self.triple_choices):
            if not opts:
                raise ValueError(f"No valid triples for bound index {i} value {self.problem[i]}")


def genome_conv2d_length(n_dims: int) -> int:
    return n_dims + 4  # triple idx per dim + P,R,Q,S comb

def random_genome(spec: ProblemSpec, rng: random.Random) -> List[int]:
    g: List[int] = []
    for opts in spec.triple_choices:
        g.append(rng.randrange(len(opts)))
    if spec.kernel == "conv2d":
        for _ in range(4):
            g.append(rng.randrange(6))  #priority: why is this 6?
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


def spec_to_arch_analytical(spec: ProblemSpec) -> ArchAnalytical | None:
    """Build ArchAnalytical when dram-backed fields are present (after apply_arch_from_file)."""
    if (
        spec.num_row is None
        or spec.num_col is None
        or spec.data_width is None
        or spec.sys_bandwidth is None
        or spec.row_act is None
        or spec.mul_lat is None
        or spec.add_lat is None
        or spec.mul_energy is None
        or spec.add_energy is None
    ):
        return None
    return ArchAnalytical(
        num_row=int(spec.num_row),
        num_col=int(spec.num_col),
        sys_bandwidth=int(spec.sys_bandwidth),
        data_width=int(spec.data_width),
        row_act=int(spec.row_act),
        mul_lat=int(spec.mul_lat),
        add_lat=int(spec.add_lat),
        mul_energy=int(spec.mul_energy),
        add_energy=int(spec.add_energy),
    )


def evaluate_genome(
    spec: ProblemSpec,
    genome: Sequence[int],
    weights: Optional[FitnessWeights] = None
) -> Tuple[float, str, LayoutMetrics, float]:
    """
    Returns (fitness, trace, metrics, balance_penalty_raw).
    """
    triples, comb_prqs = decode_genome(spec, genome)
    if spec.kernel == "conv2d":
        assert comb_prqs is not None
        trace = build_conv2d_trace(
            spec.problem, spec.dilation, spec.stride, triples, comb_prqs
        )
    else:
        trace = build_gemm_trace(spec.problem, triples)

    _k, loops, ptags, dims, CoeffMap = parse_trace_to_layout_inputs(trace)
    m = get_spatial_hierarchy(ptags, dims)  #m is LayoutMetrics
    bal = 0
    w = weights or FitnessWeights()

    arch = spec_to_arch_analytical(spec) #arch is ArchAnalytical



    snap_milp = None
    if arch is not None:
        if spec.kernel == "conv2d":
            snap_milp = compute_conv2d_analytical(triples, arch, CoeffMap)   # priority: verify if these values are true or not compute_conv2d_analytical
        else:
            snap_milp = compute_gemm_analytical(triples, arch)

    assert arch is not None
    if not m.legal:
        return PENALTY_FIT, trace, m, bal
    if snap_milp is None or arch is None:
        return PENALTY_FIT, trace, m, bal

    total_num_in_col = snap_milp.tmpnum_in_col + snap_milp.tmpnum_fil_col + snap_milp.tmpnum_out_col
    # print('arch.data_width',arch.data_width)
    # print('total_num_in_col',total_num_in_col)
    # print()
    if(total_num_in_col*arch.data_width > snap_milp.crossbar_rows_total):
        return PENALTY_FIT, trace, m, bal

    fit = composite_fitness(
        m,
        spec.num_banks,
        spec.problem,
        triples,
        weights=w,
        num_col=spec.num_col,
        num_row=spec.num_row,
        use_row_proxy=spec.use_row_proxy,
    )

    if(fit > PENALTY_FIT):
        return PENALTY_FIT, trace, m, bal
    
    milp_cost = pum_milp_objective(
        snap_milp,
        arch.mul_energy,
        arch.add_energy,
        data_width=int(arch.data_width),
        col_mul_weight=w.col_mul_weight,
        col_add_weight=w.col_add_weight,
        out_trans_weight=w.out_trans_weight,
        in_loading_weight=w.in_loading_weight,
        w_row_util=w.w_row_util,
        w_col_util=w.w_col_util,
        io_only=w.milp_io_only,
        mapping_framework=spec.mapping_framework
    )
    fit += w.w_milp_pum * milp_cost

    return fit, trace, m, bal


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
    if rng.random() > rate or len(p1) < 2:
        return p1[:], p2[:]
    pt = rng.randrange(1, len(p1))
    c1 = p1[:pt] + p2[pt:]
    c2 = p2[:pt] + p1[pt:]
    return c1, c2

#In mutate function if penality>0 then use our row float meathod. 
def mutate(spec: ProblemSpec, genome: List[int], rate: float, rng: random.Random) -> None:
    triples, comb_prqs = decode_genome(spec, genome)
    if spec.kernel == "conv2d":
        assert comb_prqs is not None
        trace = build_conv2d_trace(
            spec.problem, spec.dilation, spec.stride, triples, comb_prqs
        )
    else:
        trace = build_gemm_trace(spec.problem, triples)

    _k, loops, ptags, dims, CoeffMap = parse_trace_to_layout_inputs(trace)
    m = get_spatial_hierarchy(ptags, dims)  #m is LayoutMetrics
    arch = spec_to_arch_analytical(spec) #arch is ArchAnalytical

    snap_milp = None
    if arch is not None:
        if spec.kernel == "conv2d":
            snap_milp = compute_conv2d_analytical(triples, arch, CoeffMap)   # priority: verify if these values are true or not compute_conv2d_analytical
        else:
            snap_milp = compute_gemm_analytical(triples, arch)

    # Reserved for future adaptive mutation; requires arch-backed snap.
    # if snap_milp is not None:
    #     cap = float(snap_milp.crossbar_cols_total)
    #     penalty = cap - snap_milp.crossbar_cols_used
    # if(penalty>0):
    #     print('snap_milp.crossbar_cols_used',snap_milp.crossbar_cols_used)
    #     print('m.spatial_cols',m.spatial_cols)
    #     print('m.sequential_steps * m.spatial_cols',m.sequential_steps * m.spatial_cols)
    #     # update genome by row float method.
    #     # return

    n = len(spec.problem)
    ngenes = len(genome)
    for i in range(ngenes):
        if rng.random() > rate:
            continue
        if i < n:
            genome[i] = rng.randrange(len(spec.triple_choices[i]))
        else:
            genome[i] = rng.randrange(6)


def run_ga(
    spec: ProblemSpec,
    cfg: Optional[GAConfig] = None,
    weights: Optional[FitnessWeights] = None,
) -> Tuple[List[int], float, str, LayoutMetrics]:
    """
    Returns (best_genome, best_fitness, best_trace, metrics).
    """
    cfg = cfg or GAConfig()
    rng = random.Random(cfg.seed)
    pop = [random_genome(spec, rng) for _ in range(cfg.population)]
    fit = [evaluate_genome(spec, g, weights)[0] for g in pop]


    for gen in range(cfg.generations):
        # if(gen % 50 == 0):
        #     print("gen", gen, "fitness", min(fit))
        mrate = _mutation_rate_for_generation(cfg, gen)
        ranked = sorted(range(len(pop)), key=lambda i: fit[i])
        new_pop: List[List[int]] = [pop[ranked[i]][:] for i in range(min(cfg.elite, len(pop)))]

        while len(new_pop) < cfg.population:
            p1 = tournament_select(pop, fit, cfg.tournament_k, rng)
            p2 = tournament_select(pop, fit, cfg.tournament_k, rng)
            c1, c2 = crossover(p1, p2, rng, cfg.crossover_rate)
            mutate(spec, c1, mrate, rng)
            mutate(spec, c2, mrate, rng)
            new_pop.append(c1)
            if len(new_pop) < cfg.population:
                new_pop.append(c2)
        elite_n = min(cfg.elite, len(new_pop))
        imm = min(
            int(cfg.immigration_rate * cfg.population),
            max(0, cfg.population - elite_n),
        )
        if imm > 0:
            pool = list(range(elite_n, cfg.population))
            rng.shuffle(pool)
            for idx in pool[:imm]:
                new_pop[idx] = random_genome(spec, rng)
        pop = new_pop[: cfg.population]
        fit = [evaluate_genome(spec, g, weights)[0] for g in pop]

    best_i = min(range(len(pop)), key=lambda i: fit[i])
    f, trace, m, _bal = evaluate_genome(spec, pop[best_i], weights)
    return pop[best_i], f, trace, m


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

    Each entry: (genome, fitness, trace, metrics, balance_raw).
    """
    cfg = cfg or GAConfig()
    restarts = max(1, restarts)
    top_k = max(1, top_k)

    merged: List[Tuple[List[int], float, str, LayoutMetrics, float]] = []
    for r in range(restarts):
        c = GAConfig(
            population=cfg.population,
            generations=cfg.generations,
            crossover_rate=cfg.crossover_rate,
            mutation_rate=cfg.mutation_rate,
            mutation_rate_start=cfg.mutation_rate_start,
            tournament_k=cfg.tournament_k,
            elite=cfg.elite,
            immigration_rate=cfg.immigration_rate,
            seed=cfg.seed + r,
        )
        g, f, trace, m = run_ga(spec, c, weights)
        _f, _tr, _m2, bal = evaluate_genome(spec, g, weights)
        merged.append((g, f, trace, m, bal))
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
    dilation = (int(dil[0]), int(dil[1]))
    stride = (int(st[0]), int(st[1]))
    use_row_proxy = bool(data.get("use_row_proxy", False))
    num_row = data.get("num_row")
    num_col = data.get("num_col")
    data_width = data.get("data_width")
    if num_row is not None:
        num_row = int(num_row)
    if num_col is not None:
        num_col = int(num_col)
    if data_width is not None:
        data_width = int(data_width)

    if kernel == "conv2d":
        if len(problem) != 7:
            raise ValueError("conv2d expects 7 problem dimensions")
    elif kernel == "gemm":
        if len(problem) != 5:
            raise ValueError("gemm expects 5 problem dimensions")
    else:
        raise ValueError("kernel must be conv2d or gemm")
    arch_json = data.get("arch")
    if arch_json is not None:
        arch_json = str(arch_json)
    return ProblemSpec(
        kernel=kernel,
        problem=problem,
        num_banks=num_banks,
        dilation=dilation,
        stride=stride,
        num_row=num_row,
        num_col=num_col,
        data_width=data_width,
        use_row_proxy=use_row_proxy,
        arch_json_path=arch_json,
    )


def load_problem_mlir(path: str) -> ProblemSpec:
    """Build ``ProblemSpec`` from a single-layer Linalg MLIR file (see ``mlir_parser``)."""
    parsed = parse_mlir_layer_file(path)
    return ProblemSpec(
        kernel=parsed.kernel,
        problem=list(parsed.problem),
        num_banks=parsed.num_banks,
        dilation=parsed.dilation,
        stride=parsed.stride,
        arch_json_path=None,
    )


def apply_arch_from_file(spec: ProblemSpec, arch_path: str, frameworkName: str) -> ProblemSpec:
    """Fill num_row, num_col, data_width, and MILP timing fields from dram.json."""
    arch = load_arch_json(arch_path)
    nr = spec.num_row if spec.num_row is not None else int(arch["numRow"])
    nc = spec.num_col if spec.num_col is not None else int(arch["numCol"])
    dw = spec.data_width if spec.data_width is not None else int(arch.get("dataWidth", 16))
    sb = spec.sys_bandwidth if spec.sys_bandwidth is not None else int(
        arch.get("SysBandWidth", arch.get("PEBandWidth", 256))
    )
    ra = spec.row_act if spec.row_act is not None else int(arch.get("rowAct", 0))
    ml = spec.mul_lat if spec.mul_lat is not None else int(arch.get("mulLat", 0))
    al = spec.add_lat if spec.add_lat is not None else int(arch.get("addLat", 0))
    if frameworkName.lower() == 'majority':
        me = spec.mul_energy if spec.mul_energy is not None else int(arch.get("mulEnergy_maj", 0))
        ae = spec.add_energy if spec.add_energy is not None else int(arch.get("addEnergy_maj", 0))
    else:
        me = spec.mul_energy if spec.mul_energy is not None else int(arch.get("mulEnergy_magic", 0))
        ae = spec.add_energy if spec.add_energy is not None else int(arch.get("addEnergy_magic", 0))
    return ProblemSpec(
        kernel=spec.kernel,
        problem=spec.problem[:],
        num_banks=spec.num_banks,
        dilation=spec.dilation,
        stride=spec.stride,
        num_row=nr,
        num_col=nc,
        data_width=dw,
        mul_lat=ml,
        add_lat=al,
        mul_energy=me,
        add_energy=ae,
        row_act=ra,
        sys_bandwidth=sb,
        use_row_proxy=spec.use_row_proxy,
        arch_json_path=spec.arch_json_path,
        triple_choices=spec.triple_choices,
    )


def load_knobs_json(path: str) -> Dict[str, float]:
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)
    return {k: float(v) for k, v in raw.items()}
