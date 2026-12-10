#!/usr/bin/env python3
"""Command line of the rev1 MIP scheduler (P8b). Replaces main.py for new runs
(main.py + OptimisationIterations.py are the pre-rev1 code, kept to reproduce
the stored logs, D-0).

Examples
  # paper configuration (k = 100, half fixed, look-ahead m = 5), CPLEX, 4 threads
  python schedule.py --netlist add16_MAJ-NOT --out RUN.json
  # monolithic MIP (one window over every gate)
  python schedule.py --netlist add16_MAJ-NOT --mode monolithic --window-time 172800 --out RUN.json
  # k, frac, m from the netlist structure (R2.5 rule)
  python schedule.py --netlist adder_16bit --auto --out RUN.json
Re-running the same command resumes from RUN.json (DD-4).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import signal
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import netlist as nl  # noqa: E402
import scheduler  # noqa: E402
from solvers import default_log  # noqa: E402

MODES = {
    # Table 2 rows
    "monolithic": {"frac": 1.0, "m": 1},
    "partitioned": {"frac": 1.0, "m": 1},
    "overlapped": {"frac": 0.5, "m": 1},
    "lookahead": {"frac": 0.5, "m": 5},
}


def _on_term(signum, frame):
    # Slurm time limit / scancel: leave via SystemExit so the solver child is
    # killed in its finally block; the checkpoint already holds the progress
    default_log(f"signal {signum}: stopping; re-run the same command to resume")
    sys.exit(143)


def main(argv=None) -> int:
    signal.signal(signal.SIGTERM, _on_term)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--netlist", required=True, help="e.g. add16_MAJ-NOT, adder_16bit, or a path")
    ap.add_argument("--mode", choices=sorted(MODES), default="lookahead")
    ap.add_argument("--k", help='window size in time steps (default 100), or "adaptive"')
    ap.add_argument("--frac", type=float, help="fraction of k fixed per window")
    ap.add_argument("--m", help='gates per coarse look-ahead step, or "reach" (look-ahead reaches the end)')
    ap.add_argument("--k0", type=int, help="adaptive k: first window (default 100)")
    ap.add_argument("--k-min", type=int, help="adaptive k: lower limit (default 50)")
    ap.add_argument("--k-max-adaptive", type=int, help="adaptive k: upper limit (default 400)")
    ap.add_argument("--auto", action="store_true", help="k, frac, m from netlist_stats (R2.5 rule)")
    ap.add_argument("--k-max", type=int, default=200, help="cap of the --auto rule")
    ap.add_argument("--coarse-memory", choices=["counted", "ignored", "secondary"], default="counted")
    ap.add_argument("--solver", choices=["cplex", "cpsat"], default="cplex")
    ap.add_argument("--window-time", type=float, default=4 * 3600, help="seconds per window")
    ap.add_argument("--threads", type=int, default=int(os.environ.get("SLURM_CPUS_PER_TASK", 4)))
    ap.add_argument("--chunk", type=float, default=900.0, help="CPLEX incumbent checkpoint interval (s)")
    ap.add_argument("--no-asap-alap", action="store_true")
    ap.add_argument("--warm", choices=["greedy", "dfs", "carry", "best", "none"], default="greedy")
    ap.add_argument("--z-continuous", action="store_true", help="z in [0,1] (pre-rev1); default binary")
    ap.add_argument("--cplex-set", action="append", default=[], help='e.g. "set emphasis mip 2"')
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--seed-run", default=None, help="finished run JSON whose order is offered as a start in every window")
    ap.add_argument("--out", required=True, help="checkpoint / result JSON")
    a = ap.parse_args(argv)

    net = nl.load(a.netlist)
    mode = dict(MODES[a.mode])
    if a.mode == "monolithic":
        mode["k"] = len(net.gates)
    rule = None
    if a.auto:
        rule = scheduler.rule_parameters(net, a.k_max)
        mode.update(k=rule["k"], frac=rule["frac"], m=rule["m"])
    for key in ("k", "frac", "m"):
        if getattr(a, key) is not None:
            v = getattr(a, key)
            if key in ("k", "m") and isinstance(v, str) and v.endswith("%"):
                # relative setting: a share of the netlist's gate count (R2.5 ablation)
                pct = float(v[:-1]) / 100.0
                v = max(20, round(pct * len(net.gates))) if key == "k" else max(1, math.ceil(pct * len(net.gates)))
                mode[key + "_spec"] = getattr(a, key)
            elif key in ("k", "m") and v not in ("adaptive", "reach"):
                v = int(v)
            if (key, v) in (("k", "reach"), ("m", "adaptive")):
                raise SystemExit(f"--{key} {v} is not valid")
            mode[key] = v
    cfg = scheduler.default_config(
        k=mode.get("k", 100), frac=mode["frac"], m=mode["m"], coarse_memory=a.coarse_memory,
        solver=a.solver, window_time=a.window_time, threads=a.threads, asap_alap=not a.no_asap_alap,
        warm=None if a.warm == "none" else a.warm, z_binary=not a.z_continuous,
        cplex_settings=a.cplex_set, seed=a.seed, chunk=a.chunk,
        k0=a.k0, k_min=a.k_min, k_max=a.k_max_adaptive)
    if a.warm == "none":
        cfg["warm"] = "none"
    cfg["mode"] = a.mode
    if a.seed_run:
        cfg["seed_run"] = os.path.abspath(a.seed_run)
    for key in ("k_spec", "m_spec"):
        if key in mode:
            cfg[key] = mode[key]
    if rule:
        cfg["rule"] = rule
    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    workdir = os.path.splitext(out)[0] + "_work"
    default_log(f"netlist {net.summary()}")
    default_log(f"config {json.dumps(cfg, sort_keys=True)}")
    state = scheduler.run(net, cfg, out, workdir, log=default_log)
    print(json.dumps({"netlist": net.name, "peak": state.get("peak"), "verified": state.get("verified"),
                      "seconds": state.get("seconds"), "windows": len(state["windows"])}), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
