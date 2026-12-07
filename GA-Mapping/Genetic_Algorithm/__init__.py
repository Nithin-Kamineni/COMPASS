"""Genetic algorithm search for SimDRAM layout traces (comparison vs MILP)."""

from .ga_optimizer import (
    GAConfig,
    ProblemSpec,
    apply_arch_from_file,
    load_arch_json,
    load_knobs_json,
    load_problem_json,
    load_problem_mlir,
    run_ga,
    run_ga_with_restarts,
)
from .layout_metrics import FitnessWeights, composite_fitness
from .milp_analytical import (
    ArchAnalytical,
    MilpAnalyticalSnapshot,
    arch_from_dram_dict,
    arch_from_file,
    compute_conv2d_analytical,
    compute_gemm_analytical,
    format_analytical_block,
    pum_milp_objective,
)

__all__ = [
    "GAConfig",
    "ProblemSpec",
    "FitnessWeights",
    "apply_arch_from_file",
    "load_arch_json",
    "load_knobs_json",
    "load_problem_json",
    "load_problem_mlir",
    "run_ga",
    "run_ga_with_restarts",
    "composite_fitness",
    "ArchAnalytical",
    "MilpAnalyticalSnapshot",
    "arch_from_dram_dict",
    "arch_from_file",
    "compute_conv2d_analytical",
    "compute_gemm_analytical",
    "format_analytical_block",
    "pum_milp_objective",
]
