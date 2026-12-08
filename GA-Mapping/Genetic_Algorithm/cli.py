"""
CLI for GA layout search.

Run from repository root (``OptiPIM-repo``)::

  python -m Comparision_Studies.Genetic_Algorithm --mlir nn_models/alexnet/single_layers/65536banks/layerinfo.alexnet.l0.conv0.linalg.mlir

Architecture defaults to ``data/dram.json`` under the repo root. Use ``--arch`` to override.
Use ``--w-balance 0.35``, ``--restarts 5 --top-k 3`` for richer search.
"""
from __future__ import annotations

import argparse
import os
import sys
from dataclasses import replace

# python -m Comparision_Studies.Genetic_Algorithm --mlir nn_models/alexnet/single_layers/65536banks/layerinfo.alexnet.l0.conv0.linalg.mlir --print-analytical --milp-pum-primary --milp-io-only

# Rows each logic scheduler reserves (ESO / SIMPLEX / CONE / STAR / LOGIC) live in
# data_config/experiment.json ("reserved_rows"); the row budget is numRowPhysical (dram.json)
# minus that number (config.row_budget). Moved there unchanged in P3b.
FRAMEWORK_ORDER = ["ESO", "SIMPLEX", "CONE", "STAR", "LOGIC"]

# Mapping framework sweep configuration.
# Each entry in MAPPING_FRAMEWORK_LST is a valid --mapping-framework value.
# MAPPING_FRAMEWORK_TO_PIM maps each mapping framework to the PIM framework
# (ESO / CONE / ...) whose num_row offset is applied when building the sweep job.
MAPPING_FRAMEWORK_LST = ["ASIC", "ALL", "HEUR", "PIMDL", "TIME"]
MAPPING_FRAMEWORK_TO_PIM = {
    "ALL":   "ESO",   # ALL uses the ESO row budget
    "ASIC":  "CONE",  # remaining three use CONE row budget
    "HEUR":  "CONE",
    "PIMDL": "CONE",
    "TIME":  "ESO",
}

# MAPPING_FRAMEWORK_TO_PIM = {
#     "ALL":   "ESO",   # ALL uses the ESO row budget
#     "ASIC":  "ESO",  # remaining three use CONE row budget
#     "HEUR":  "ESO",
#     "PIMDL": "ESO",
# }

# sub_str_lst = ["008","038","044","035","047","050"]
# sub_str_lst = ["005","039"]
sub_str_lst = []

def main(argv: list[str] | None = None) -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.abspath(os.path.join("data_config"))
    default_knobs = os.path.join(repo_root, "knobs.json")
    default_arch =  os.path.join(repo_root, "dram.json")
    default_results_log = os.path.join(here, "GA_AnalyticalPerformanceResults.txt")
    default_json_out = os.path.join(here, "Main_GA_Analytical_Performance.json")

    p = argparse.ArgumentParser(description="SimDRAM GA layout search")
    p.add_argument(
        "--mlir",
        default="",
        help="Single-layer Linalg MLIR (e.g. nn_models/.../layerinfo.*.linalg.mlir with one conv2d or matmul)",
    )
    p.add_argument(
        "--start-index",
        type=int,
        default=None,
        help="Start index for slicing the list of .mlir files (if --directory is specified)",
    )
    p.add_argument(
        "--end-index",
        type=int,
        default=None,
        help="End index for slicing the list of .mlir files (if --directory is specified)",
    )
    p.add_argument(
        "--directory",
        default="",
        help="If set, run GA for every .mlir file in this directory (sorted). Takes precedence over --mlir.",
    )
    p.add_argument(
        "--knobs",
        default=default_knobs,
        help="knobs.json path (optional legacy; composite fitness does not require it)",
    )
    p.add_argument(
        "--arch",
        default="",
        help="Override architecture JSON (default when empty: repo data/dram.json unless --no-arch)",
    )
    p.add_argument(
        "--no-arch",
        action="store_true",
        help="Do not load dram.json even if problem specifies arch",
    )
    p.add_argument(
        "--results-dir",
        default="",
        help="rev1: write one JSON per layer (+ cost breakdown, settings, git hash) under "
        "<results-dir>/<substrate>/<mapper>__<scheduler>/<model>/; merge with tools/merge_results.py. "
        "Empty: legacy single-JSON upsert into Mapping_Results_*/ (slow, rewrites the file per layer).",
    )
    p.add_argument("--factor-move", type=float, default=0.0, help="F2: P(extra factor-move mutation) per child")
    p.add_argument("--repair", action=argparse.BooleanOptionalAction, default=True, help="F3: constraint-directed repair after mutation")
    p.add_argument("--seeded-init", action=argparse.BooleanOptionalAction, default=True, help="F4: feasibility-seeded initial population")
    p.add_argument("--local-search", type=int, default=0, help="F5: local-search eval budget on the best, per generation")
    p.add_argument("--stall-generations", type=int, default=0, help="F9: stop after k generations without improvement")
    p.add_argument("--graded-penalty", action=argparse.BooleanOptionalAction, default=True, help="F10: penalty grows with constraint violation")
    p.add_argument("--uniform-crossover", action="store_true", help="F11: per-dimension uniform crossover")
    p.add_argument("--input-buffer", choices=("default", "on", "off"), default="default",
                   help="D6 bank/tile input buffer (default: dram.json inputBuffer)")
    p.add_argument("--experiment", default="", help="experiment knobs (default data_config/experiment.json)")
    p.add_argument("--passes", choices=("default", "on", "off"), default="default",
                   help="P3b weight-stationary passes (default: experiment.json)")
    p.add_argument("--max-passes", type=int, default=None, help="P3b max T per layer (default: experiment.json)")
    p.add_argument("--capacity-gib", type=float, default=None,
                   help="chip capacity for the per-layer PE cap (default: first capacity_GiB of experiment.json)")
    from .ga_optimizer import GAConfig as _GA0   # defaults live in GAConfig (no second copy here)
    p.add_argument("--population", type=int, default=_GA0().population)
    p.add_argument("--generations", type=int, default=_GA0().generations)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--crossover", type=float, default=0.85)
    p.add_argument(
        "--restarts",
        type=int,
        default=_GA0().restarts,
        help="Independent GA runs with seeds seed, seed+1, ...",
    )
    p.add_argument(
        "--mutation",
        type=float,
        default=0.05,
        help="Mutation rate at last generation (annealing end if --mutation-start differs)",
    )
    p.add_argument(
        "--mutation-start",
        type=float,
        default=0.3,
        help="Mutation rate at generation 0 (F6: linear anneal to --mutation)",
    )
    p.add_argument(
        "--mapping-framework",
        type=str,
        default="",
        help=(
            "Comma-separated mapping frameworks to sweep over "
            "(ASIC, HEUR, PIMDL, ALL). "
            "Default (empty): run all four. "
            "Example: --mapping-framework ASIC,HEUR"
        ),
    )
    p.add_argument(
        "--immigration",
        type=float,
        default=0.1,
        help="Fraction of population replaced by random genomes each generation (non-elite slots)",
    )
    p.add_argument(
        "--tournament-k",
        type=int,
        default=3,
        help="k-tournament selection size (larger = more greedy)",
    )
    p.add_argument(
        "--elite",
        type=int,
        default=_GA0().elite,
        help="Elite genomes copied each generation",
    )
    p.add_argument(
        "--w-row-util",
        type=float,
        default=1e5,
        help="Weight on crossbar row utilization gap in MILP PUM penalty",
    )
    p.add_argument(
        "--w-col-util",
        type=float,
        default=1e3,
        help="Scale for column utilization gap (times num banks) in MILP PUM penalty",
    )
    p.add_argument(
        "--w-seq",
        type=float,
        default=0.0,
        help="Weight on log1p(sequential_steps)",
    )
    p.add_argument(
        "--w-balance",
        type=float,
        default=0.0,
        help="Weight on L2/L1/L0 spread penalty (reduces degenerate all-L0=1)",
    )
    p.add_argument(
        "--w-spatial",
        type=float,
        default=0.0,
        help="Weight on log1p(spatial_cols)",
    )
    p.add_argument(
        "--w-col-excess",
        type=float,
        default=0.15,
        help="Weight on log1p(max(0, spatial_cols - numCol)) when arch loaded",
    )
    p.add_argument(
        "--w-row-excess",
        type=float,
        default=0.05,
        help="Weight on row footprint proxy when --row-proxy is set",
    )
    p.add_argument(
        "--top-k",
        type=int,
        default=1,
        help="Return up to K distinct best solutions across restarts",
    )
    p.add_argument(
        "--row-proxy",
        action="store_true",
        help="Apply coarse row footprint penalty (see layout_metrics composite_fitness)",
    )
    p.add_argument("--out", default="", help="Write best trace to this file")
    p.add_argument(
        "--out-prefix",
        default="",
        help="Write top-k traces to out-prefix_1.txt, out-prefix_2.txt, ...",
    )
    p.add_argument(
        "--print-analytical",
        action="store_true",
        help="Print MILP-style analytical block (PUM) from divisor triples; needs dram.json",
    )
    p.add_argument(
        "--w-milp-pum",
        type=float,
        default=1.0,
        help="Add scaled MILP PUM objective (finalOut or finalIn cost vars; optional mul or red); needs dram.json",
    )
    p.add_argument(
        "--milp-pum-primary",
        action="store_true",
        help="Use only MILP PUM weighted cost as fitness (SimDRAM composite ignored)",
    )
    p.add_argument(
        "--milp-io-only",
        action="store_true",
        help="MILP terms: only bandwidth or row-act I/O costs (match Conv2D obj when mul or red are off)",
    )
    p.add_argument(
        "--results-log",
        default=default_results_log,
        help="Append MILP-style analytical blocks to this file (append mode; creates if missing)",
    )
    p.add_argument(
        "--no-results-log",
        action="store_true",
        help="Do not append analytical results to the results log file",
    )
    p.add_argument(
        "--framework-map",
        choices=("magic", "majority"),
        default="magic",
        help="Which framework→offset table to use for numRow=256-offset (default: magic)",
    )
    p.add_argument(
        "--framework",
        default="",
        help="Run only this framework (ESO,SIMPLEX,CONE,STAR,LOGIC,SIMPLE). "
        "Default: run all six when arch is loaded.",
    )
    args = p.parse_args(argv)
    if args.no_arch:
        p.error("--no-arch is not supported since rev1: the cost model needs dram.json")

    # ------------------------------------------------------------------ #
    # Resolve PIM frameworks to sweep (ESO / SIMPLEX / CONE / …)         #
    # ------------------------------------------------------------------ #
    fw_choice = args.framework.strip().upper().split(',')
    if fw_choice and fw_choice[0] != '':
        frameworks_to_run = []
        for fw in fw_choice:
            if fw not in FRAMEWORK_ORDER:
                p.error(
                    f"--framework must be one of {FRAMEWORK_ORDER}, got {fw!r}"
                )
            frameworks_to_run.append(fw)
    else:
        frameworks_to_run = list(FRAMEWORK_ORDER)

    # ------------------------------------------------------------------ #
    # Resolve mapping frameworks to sweep (ASIC / ALL / HEUR / PIMDL)    #
    # --mapping-framework accepts a comma-separated list; empty = all.    #
    # ------------------------------------------------------------------ #
    raw_mfw = args.mapping_framework.strip().upper()
    if raw_mfw:
        mapping_frameworks_to_run = []
        for mfw in raw_mfw.split(','):
            mfw = mfw.strip()
            if mfw not in MAPPING_FRAMEWORK_LST:
                p.error(
                    f"--mapping-framework values must be in {MAPPING_FRAMEWORK_LST}, got {mfw!r}"
                )
            mapping_frameworks_to_run.append(mfw)
    else:
        mapping_frameworks_to_run = list(MAPPING_FRAMEWORK_LST)

    from . import config as _config
    exp = _config.load_experiment(
        args.experiment or None,
        {"passes": None if args.passes == "default" else args.passes == "on",
         "max_T": args.max_passes,
         "capacity_GiB": None if args.capacity_gib is None else [args.capacity_gib]},
    )

    def fw_rows(fw):
        return _config.row_budget(exp, args.framework_map, fw)

    from .ga_optimizer import (
        with_passes,
        GAConfig,
        evaluate_full,
        with_num_row,
        ProblemSpec,
        apply_arch_from_file,
        decode_genome,
        load_arch_json,
        load_knobs_json,
        load_problem_mlir,
        run_ga_with_restarts,
        spec_to_arch_analytical,
    )
    from .layout_metrics import FitnessWeights
    from .milp_analytical import (
        arch_from_dram_dict,
        format_analytical_block,
        snapshot_from_counts,
    )
    import json as _json
    import subprocess as _sp
    import time as _time
    try:
        _git_hash = _sp.run(["git", "rev-parse", "HEAD"], cwd=here, capture_output=True,
                            text=True).stdout.strip()
    except Exception:
        _git_hash = ""
    from .trace_simdram import parse_trace_to_layout_inputs
    from .jsonfile_saving import upsert_ga_result_json

    def infer_model_name_from_mlir_path(path: str) -> str:
        norm = path.replace("\\", "/")
        parts = [p for p in norm.split("/") if p]
        for i, p in enumerate(parts):
            if p == "nn_models" and i + 1 < len(parts):
                return parts[i + 1]
        return "unknown"

    mlir_path_lst: list[str] = []
    directory = args.directory.strip()
    print(directory)
    if directory:
        if not os.path.isdir(directory):
            p.error(f"--directory is not a directory: {directory}")
        from .mlir_parser import layer_sort_key
        mlir_path_lst = sorted(
            (os.path.join(directory, f) for f in os.listdir(directory) if f.endswith(".mlir")),
            key=layer_sort_key,
        )

        if args.start_index is not None and args.end_index is not None:
            start_index = args.start_index
            end_index = args.end_index
            if start_index == -1:
                start_index = 0
            if end_index == -1 or end_index > len(mlir_path_lst):
                end_index = len(mlir_path_lst)

            if start_index < 0 or end_index > len(mlir_path_lst) or start_index >= end_index:
                p.error(f"Invalid start/end indices: {start_index} to {end_index} for {len(mlir_path_lst)} files")
            mlir_path_lst = mlir_path_lst[start_index:end_index]

        if len(sub_str_lst) > 0:
            mlir_path_lst_copy = mlir_path_lst[:]
            mlir_path_lst = []
            for mlir_path in mlir_path_lst_copy:
                for sub_str in sub_str_lst:
                    if sub_str in mlir_path:
                        mlir_path_lst.append(mlir_path)
                        break

        if len(mlir_path_lst) == 0:
            print("ERROR: no .mlir files found in directory:", directory, file=sys.stderr)
            return 1
    else:
        mlir_path = args.mlir.strip()
        if not mlir_path:
            p.error("one of --directory or --mlir is required")
        mlir_path_lst = [mlir_path]

    arch_path = args.arch.strip()
    knobs_path = args.knobs
    knobs = {}
    if os.path.isfile(knobs_path):
        knobs = load_knobs_json(knobs_path)
    weights = FitnessWeights(
        w_seq=args.w_seq,
        w_balance=args.w_balance,
        w_spatial_cols=args.w_spatial,
        w_col_excess=args.w_col_excess,
        w_row_excess=args.w_row_excess,
        w_milp_pum=args.w_milp_pum,
        milp_pum_primary=args.milp_pum_primary,
        milp_io_only=args.milp_io_only,
        col_mul_weight=float(knobs.get("colMulWeight", 1.0)),
        col_add_weight=float(knobs.get("colAddWeight", 1.0)),
        out_trans_weight=float(knobs.get("outTransWeight", 1.0)),
        in_loading_weight=float(knobs.get("inLoadingWeight", 1.0)),
        w_row_util=float(args.w_row_util),
        w_col_util=float(args.w_col_util),
    )
    mutation_start = (
        args.mutation
        if args.mutation_start is None
        else float(args.mutation_start)
    )
    cfg = GAConfig(
        population=args.population,
        generations=args.generations,
        seed=args.seed,
        crossover_rate=args.crossover,
        mutation_rate=args.mutation,
        mutation_rate_start=mutation_start,
        tournament_k=max(1, args.tournament_k),
        elite=max(0, args.elite),
        immigration_rate=max(0.0, min(1.0, args.immigration)),
        factor_move_rate=args.factor_move,
        repair=args.repair,
        seeded_init=args.seeded_init,
        local_search_evals=args.local_search,
        stall_generations=args.stall_generations,
        graded_penalty=args.graded_penalty,
        uniform_crossover=args.uniform_crossover,
    )
    hw_overrides = None
    if args.input_buffer != "default":
        hw_overrides = {"input_buffer": args.input_buffer == "on"}

    results_log_path = args.results_log.strip() or default_results_log
    warned_skip_log = False

    total_files = len(mlir_path_lst)
    success_count = 0
    failure_count = 0
    failures: list[tuple[str, str]] = []

    print("Total number of files:", total_files)

    # ---------------------------------------------------------------------- #
    # Helper: run one sweep-job list (either PIM-framework or mapping-fw)     #
    # and accumulate success/failure counts.                                  #
    # Returns (success_delta, failure_delta, new_failures).                   #
    # ---------------------------------------------------------------------- #
    def _run_sweep(
        sweep_jobs,           # list of (label, spec_run, json_out_path, extra_tags)
        mlir_path: str,
        arch_analytical,
        multi_label: bool,
    ):
        s_count = 0
        f_count = 0
        f_list: list[tuple[str, str]] = []

        for label, spec_run, json_out_path, extra_tags in sweep_jobs:
            if label is not None:
                print(
                    f"=== {extra_tags.get('sweep_type','sweep')}={label}  "
                    f"numRow={spec_run.num_row}  map={args.framework_map}  "
                    f"mapping_framework={spec_run.mapping_framework}  "
                    f"json={json_out_path} ==="
                )

            _t0 = _time.time()
            results = run_ga_with_restarts(
                spec_run, cfg, weights, restarts=args.restarts, top_k=args.top_k
            )
            _wall = _time.time() - _t0

            tag = f"{mlir_path} [{label}]" if label else mlir_path

            if not results:
                f_count += 1
                f_list.append((tag, "no_results"))
                continue

            final_fit = results[0][1]
            if final_fit >= 1e18:
                f_count += 1
                f_list.append((tag, f"final_fit={final_fit}>=1e18"))
                continue

            s_count += 1

            log_fp = None
            if not args.no_results_log:
                if spec_to_arch_analytical(spec_run) is None:
                    if not warned_skip_log:
                        print(
                            "WARNING: skipping analytical results log (no dram fields on spec; omit --no-arch or pass --arch)",
                            file=sys.stderr,
                        )
                else:
                    log_fp = open(results_log_path, "a", encoding="utf-8")
            try:
                for idx, (_g, fit, trace, m, bal) in enumerate(results, start=1):
                    print(f"--- solution {idx}/{len(results)} ---")
                    print("Fitness:", fit, " balance_penalty:", bal)
                    print(
                        "Layout: legal=%s spatial_banks=%s sequential_steps=%s spatial_cols=%s"
                        % (m.legal, m.spatial_banks, m.sequential_steps, m.spatial_cols)
                    )
                    if spec_run.num_col is not None:
                        print(
                            "Arch limits: num_col=%s num_row=%s (coarse vs MILP)"
                            % (spec_run.num_col, spec_run.num_row)
                        )
                    print("--- trace ---")
                    print(trace, end="")
                    arch_snap = spec_run.hw
                    if arch_snap is not None:
                        _ev = evaluate_full(spec_run, _g)
                        snap = snapshot_from_counts(_ev.counts, arch_snap)

                        if idx == 1:
                            _kp, loops, ptags, dims, coeff_map2 = (
                                parse_trace_to_layout_inputs(trace)
                            )
                            model_name = infer_model_name_from_mlir_path(mlir_path)
                            layer_entry = {
                                "layersname": os.path.basename(mlir_path),
                                "mlir_path": mlir_path,
                                "kernel": spec_run.kernel,
                                "fitness": float(fit),
                                "seed": int(args.seed),
                                "generations": int(args.generations),
                                "Problem": [int(x) for x in spec_run.problem],
                                "DilationStride": [
                                    int(spec_run.dilation[0]),
                                    int(spec_run.dilation[1]),
                                    int(spec_run.stride[0]),
                                    int(spec_run.stride[1]),
                                ]
                                if spec_run.kernel == "conv2d"
                                else [1, 1, 1, 1],
                                "Loop": [str(x) for x in loops],
                                "Bound": [int(x) for x in dims],
                                "Tag": [str(x) for x in ptags],
                                "Coeff": {
                                    str(k): int(v) for k, v in coeff_map2.items()
                                },
                                "numBanks": int(snap.num_banks),
                                "crossbarRows-total": int(snap.crossbar_rows_total),
                                "crossbarColumns-total": int(
                                    snap.crossbar_cols_total
                                ),
                                "crossbarColumns-used": float(
                                    snap.crossbar_cols_used
                                ),
                                "Mul Operations": int(snap.mul_operations),
                                "Red Operations": int(snap.red_operations),
                                "Output Transmissions": float(
                                    snap.output_transmissions
                                ),
                                "Input Loadings": float(snap.input_loadings),
                                "tmpnumInCol": int(snap.tmpnum_in_col),
                                "tmpnumFilCol": int(snap.tmpnum_fil_col),
                                "tmpnumOutCol": int(snap.tmpnum_out_col),
                                "tmpnumAllCol": int(snap.tmpnum_in_col) + int(snap.tmpnum_fil_col) + int(snap.tmpnum_out_col),
                                "finalOutCostVar": float(snap.final_out_cost_var),
                                "finalInCostVar": float(snap.final_in_cost_var),
                                "genome": [int(x) for x in _g],
                                "depthwise": bool(spec_run.depthwise),
                                "operands_are_activations": bool(spec_run.operands_are_activations),
                                "substrate": arch_snap.substrate,
                                "num_row": int(arch_snap.num_row),
                                "cost": _ev.breakdown.as_dict(),
                                "counts": {k: v for k, v in _ev.counts.__dict__.items()},
                                "ga": {k: v for k, v in cfg.__dict__.items()},
                                "restarts": int(args.restarts),
                                "wall_seconds": float(_wall),
                                "git": _git_hash,
                                "provenance": _config.provenance(exp, spec_run.hw),
                            }
                            # Tag with sweep metadata
                            if extra_tags.get("fw_iter") is not None:
                                layer_entry["framework"] = extra_tags["fw_iter"]
                                layer_entry["framework_map"] = args.framework_map
                            if extra_tags.get("mfw_iter") is not None:
                                layer_entry["mapping_framework"] = extra_tags["mfw_iter"]
                                layer_entry["pim_framework"] = extra_tags.get("pim_framework", "")
                                layer_entry["framework_map"] = args.framework_map
                            if args.results_dir:
                                _dir = os.path.join(
                                    args.results_dir, arch_snap.substrate,
                                    f"{extra_tags.get('mfw_iter') or 'ALL'}__{extra_tags.get('pim_framework') or extra_tags.get('fw_iter') or 'ESO'}",
                                    model_name if args.input_buffer == "default"
                                    else f"{model_name}__buffer-{args.input_buffer}",
                                )
                                os.makedirs(_dir, exist_ok=True)
                                _out = os.path.join(
                                    _dir, f"{os.path.splitext(os.path.basename(mlir_path))[0]}.seed{args.seed}.json"
                                )
                                with open(_out + ".tmp", "w", encoding="utf-8") as _fh:
                                    _json.dump({"model": model_name, **layer_entry}, _fh, indent=1)
                                os.replace(_out + ".tmp", _out)
                            else:
                                upsert_ga_result_json(
                                    json_out_path, model_name, layer_entry
                                )
                        if args.print_analytical:
                            print("--- analytical (MILP PUM-style) ---")
                            print(
                                format_analytical_block(
                                    snap,
                                    input_label=mlir_path,
                                    kernel=spec_run.kernel,
                                    problem=spec_run.problem,
                                    dilation=spec_run.dilation,
                                    stride=spec_run.stride,
                                )
                            )
                            print(
                                "numColPE=%s numOutPE=%s numChannels=%s finalOutCost=%s finalInCost=%s"
                                % (
                                    snap.num_col_pe,
                                    snap.num_out_pe,
                                    snap.num_channels,
                                    snap.final_out_cost_var,
                                    snap.final_in_cost_var,
                                )
                            )
                        if log_fp is not None:
                            fw_note = f" label={label}" if label else ""
                            log_fp.write(
                                "GA solution %s/%s  fitness=%s  seed=%s  generations=%s  input=%s%s\n"
                                % (
                                    idx,
                                    len(results),
                                    fit,
                                    args.seed,
                                    args.generations,
                                    mlir_path,
                                    fw_note,
                                )
                            )
                            log_fp.write(
                                format_analytical_block(
                                    snap,
                                    input_label=mlir_path,
                                    kernel=spec_run.kernel,
                                    problem=spec_run.problem,
                                    dilation=spec_run.dilation,
                                    stride=spec_run.stride,
                                )
                            )
            finally:
                if log_fp is not None:
                    log_fp.close()

            if args.out and results:
                out_path = args.out
                if len(mlir_path_lst) > 1:
                    base = os.path.splitext(os.path.basename(mlir_path))[0]
                    root, ext = os.path.splitext(out_path)
                    out_path = f"{root}.{base}{ext or '.txt'}"
                if multi_label and label:
                    root, ext = os.path.splitext(out_path)
                    out_path = f"{root}.{label}{ext or '.txt'}"
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(results[0][2])
                print("Write best trace to", out_path, file=sys.stderr)

            if args.out_prefix and results:
                prefix = args.out_prefix
                if len(mlir_path_lst) > 1:
                    base = os.path.splitext(os.path.basename(mlir_path))[0]
                    prefix = f"{prefix}.{base}"
                if multi_label and label:
                    prefix = f"{prefix}.{label}"
                for idx, (_g, _f, trace, _m, _b) in enumerate(results, start=1):
                    path = f"{prefix}_{idx}.txt"
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(trace)
                    print("Wrote", path, file=sys.stderr)

        return s_count, f_count, f_list

    # ---------------------------------------------------------------------- #
    # Main per-file loop                                                      #
    # ---------------------------------------------------------------------- #
    for file_idx, mlir_path in enumerate(mlir_path_lst, start=1):
        if total_files > 1:
            print(f"=== input {file_idx}/{total_files}: {mlir_path} ===")

        try:
            spec = load_problem_mlir(mlir_path)
            spec = replace(spec, use_row_proxy=args.row_proxy)

            if not args.no_arch:
                if arch_path:
                    if not os.path.isfile(arch_path):
                        print("ERROR: --arch file not found:", arch_path, file=sys.stderr)
                        return 1
                    spec = apply_arch_from_file(spec, arch_path, args.framework_map, hw_overrides)
                elif spec.arch_json_path:
                    candidate = spec.arch_json_path
                    if not os.path.isabs(candidate):
                        candidate = os.path.join(
                            os.path.dirname(os.path.abspath(mlir_path)), candidate
                        )
                    if os.path.isfile(candidate):
                        spec = apply_arch_from_file(spec, candidate, args.framework_map, hw_overrides)
                    elif os.path.isfile(os.path.join(repo_root, spec.arch_json_path)):
                        spec = apply_arch_from_file(
                            spec, os.path.join(repo_root, spec.arch_json_path), args.framework_map, hw_overrides
                        )
                elif os.path.isfile(default_arch):
                    spec = apply_arch_from_file(spec, default_arch, args.framework_map, hw_overrides)
                # P3b knobs: chip capacity (per-layer PE cap) and passes
                if spec.hw is None:
                    print("ERROR: no hardware loaded (dram.json not found)", file=sys.stderr)
                    return 1
                _hw = _config.hw_for_capacity(spec.hw, exp["capacity_GiB"][0], arch_path or default_arch)
                spec = replace(spec, hw=_hw, num_banks=_hw.max_pe)
                if exp["passes"]:
                    spec = with_passes(spec, True, _config.max_T(exp))

            arch_analytical = None
            if args.print_analytical:
                arch_path_used = ""
                if arch_path and os.path.isfile(arch_path):
                    arch_path_used = arch_path
                elif spec.arch_json_path:
                    cand = spec.arch_json_path
                    if not os.path.isabs(cand):
                        cand = os.path.join(
                            os.path.dirname(os.path.abspath(mlir_path)), cand
                        )
                    if os.path.isfile(cand):
                        arch_path_used = cand
                    elif os.path.isfile(os.path.join(repo_root, spec.arch_json_path)):
                        arch_path_used = os.path.join(repo_root, spec.arch_json_path)
                if not arch_path_used and os.path.isfile(default_arch):
                    arch_path_used = default_arch
                if not arch_path_used:
                    print(
                        "ERROR: --print-analytical needs a dram JSON (use --arch or default data/dram.json)",
                        file=sys.stderr,
                    )
                    return 1
                arch_analytical = spec_to_arch_analytical(spec)

            # -------------------------------------------------------------- #
            # Build sweep-job lists                                           #
            # -------------------------------------------------------------- #
            map_style = args.framework_map  # "magic" | "majority"

            # --- (A) PIM-framework sweep (ESO / SIMPLEX / CONE / …) ------- #
            if args.no_arch:
                if fw_choice:
                    print(
                        "WARNING: --framework requires loaded arch; running once without row override.",
                        file=sys.stderr,
                    )
                fw_sweep_jobs = [(None, spec, default_json_out, {})]
            elif spec_to_arch_analytical(spec) is None:
                fw_sweep_jobs = [(None, spec, default_json_out, {})]
            else:
                results_dir = "Results_MAJORITY" if map_style == "majority" else "Results_MAGIC"
                fw_sweep_jobs = [
                    (
                        fw,
                        with_num_row(
                            spec, fw_rows(fw)
                        ),
                        os.path.join(
                            here, results_dir, fw,
                            "Main_GA_Analytical_Performance.json",
                        ),
                        {"sweep_type": "framework", "fw_iter": fw},
                    )
                    for fw in frameworks_to_run
                ]

            # --- (B) Mapping-framework sweep (ASIC / ALL / HEUR / PIMDL) -- #
            # Each mapping framework maps to a PIM framework for num_row, and
            # spec.mapping_framework is set accordingly.
            if args.no_arch or spec_to_arch_analytical(spec) is None:
                # No arch → single fallback job, mapping framework from first
                # entry in the list (or leave as-is if list is empty).
                fallback_mfw = mapping_frameworks_to_run[0] if mapping_frameworks_to_run else "ALL"
                fallback_spec = replace(spec)
                fallback_spec.mapping_framework = fallback_mfw
                mfw_sweep_jobs = [(None, fallback_spec, default_json_out, {})]
            else:
                mapping_results_dir = (
                    "Mapping_Results_SIMDRAM"
                    if map_style == "majority"
                    else "Mapping_Results_MAGIC"
                )
                mfw_sweep_jobs = []
                for mfw in mapping_frameworks_to_run:
                    pim_fw = MAPPING_FRAMEWORK_TO_PIM[mfw]   # ESO or CONE
                    num_row_for_mfw = fw_rows(pim_fw)
                    spec_mfw = with_num_row(spec, num_row_for_mfw)
                    if mfw != "ALL" and spec_mfw.passes:   # legacy re-weighted objectives: no passes
                        spec_mfw = with_passes(spec_mfw, False)
                    spec_mfw.mapping_framework = mfw          # assign mapping framework
                    mfw_sweep_jobs.append((
                        mfw,
                        spec_mfw,
                        os.path.join(
                            here, mapping_results_dir, mfw,
                            "Main_GA_Analytical_Performance.json",
                        ),
                        {
                            "sweep_type": "mapping_framework",
                            "mfw_iter": mfw,
                            "pim_framework": pim_fw,
                        },
                    ))

            # -------------------------------------------------------------- #
            # Execute both sweeps                                              #
            # -------------------------------------------------------------- #
            # (A) PIM-framework sweep
            # print(f"\n{'='*60}")
            # print(f"  Running PIM-framework sweep ({len(fw_sweep_jobs)} jobs)")
            # print(f"{'='*60}")
            # s, f, fl = _run_sweep(
            #     fw_sweep_jobs, mlir_path, arch_analytical,
            #     multi_label=len(fw_sweep_jobs) > 1,
            # )
            # success_count += s
            # failure_count += f
            # failures.extend(fl)

            # (B) Mapping-framework sweep
            print(f"\n{'='*60}")
            print(f"  Running mapping-framework sweep ({len(mfw_sweep_jobs)} jobs)")
            print(f"{'='*60}")
            s, f, fl = _run_sweep(
                mfw_sweep_jobs, mlir_path, arch_analytical,
                multi_label=len(mfw_sweep_jobs) > 1,
            )
            success_count += s
            failure_count += f
            failures.extend(fl)

        except Exception as e:
            failure_count += 1
            failures.append((mlir_path, f"exception={type(e).__name__}: {e}"))
            continue

    print(
        "Processed %s files: success=%s failure=%s"
        % (total_files, success_count, failure_count)
    )
    if failures:
        for path, reason in failures:
            print(f"FAIL: {path}  reason={reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())