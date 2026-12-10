#!/usr/bin/env python3
"""Run the pre-rev1 scheduler code (code/OptimisationIterations.py, unchanged)
on one netlist and record the result with the independent checker (P8b, D-0).

  --K K        the code's window parameter (main.py: min(200, 2*(|V|-|I|+1)));
               K >= 2*(gates+1) makes the first window cover every gate (monolithic)
  --hours H    CPLEX time limit per solve (main.py: 3600 * timeconstant)
Writes OUT.json: minMem as the old code reports it, the processed order, the
checker's recomputed peak, the per-run duration.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "code"))

import netlist as nl  # noqa: E402
from checker import verify_schedule  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--netlist", required=True)
    ap.add_argument("--K", type=int, default=None)
    ap.add_argument("--hours", type=float, default=2.0)
    ap.add_argument("--target-M", type=int, default=-1)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    from OptimisationIterations import OptimisationIterations
    net = nl.load(a.netlist)
    # the old parser's view of the netlist (edges with repeats, nodes from edges)
    from parsers import load_and_parse
    folder = os.path.dirname(net.path)
    g = [x for x in load_and_parse(folder) if x["file_name"] == os.path.basename(net.path)][0]
    nodes, edges, ins, outs = g["nodes"], g["edges"], g["input_nodes"], g["output_nodes"]
    K = a.K if a.K is not None else min(200, (len(nodes) - len(ins) + 1) * 2)
    print(f"[{time.strftime('%F %T')}] legacy {net.name}: nodes={len(nodes)} edges={len(edges)} "
          f"K={K} timeLimit={3600 * a.hours:.0f}s targetM={a.target_M}", flush=True)
    t0 = time.time()
    order, minMem, steps = OptimisationIterations(edges, ins, outs, nodes, K, target_M=a.target_M,
                                                  debug=False, timeLimit=3600 * a.hours)
    dur = time.time() - t0
    seq = [n for n in order if n in net.gates]
    v = verify_schedule(net, seq)
    res = {"netlist": net.name, "code": "pre-rev1 OptimisationIterations.py", "K": K,
           "time_limit_s": 3600 * a.hours, "target_M": a.target_M, "minMem_reported": minMem,
           "checker_peak": v["peak"], "checker_ok": v["ok"], "checker_errors": v["errors"][:5],
           "gates_scheduled": len(seq), "gates": len(net.gates), "seconds": round(dur, 2),
           "order": seq, "old_parser_nodes": len(nodes), "old_parser_edges": len(edges)}
    tmp = a.out + ".tmp"
    with open(tmp, "w") as f:
        json.dump(res, f, indent=1)
    os.replace(tmp, a.out)
    print(f"[{time.strftime('%F %T')}] done: minMem={minMem} checker peak={v['peak']} ok={v['ok']} "
          f"{dur:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
