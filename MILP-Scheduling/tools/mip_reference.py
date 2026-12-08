#!/usr/bin/env python3
"""Reference intermediate-memory values of our MIP and CONE for the MAPSIM table (P6d-4).

Two sources, each value tagged with where it came from:
  * the paper's Table 1 (Overleaf/main.tex, tab:memory_comparison): MIP and CONE
    for the 16/32-bit adders and multipliers on SIM-DRAM and MAGIC;
  * the "Single result" lines of the pre-rev1 MIP logs (MILP-Scheduling/logs/*.out,
    git-ignored, kept in the main checkout): minMem per netlist, only runs whose
    UnprocessedNodes is empty; the smallest value over those runs.
No value is re-computed here (the 16-bit re-runs are P8, D16a).

Usage: python mip_reference.py LOGDIR OUT.json
"""
from __future__ import annotations

import glob
import json
import os
import re
import sys

# Overleaf/main.tex tab:memory_comparison (rows: bits, op); SIMDRAM = MAJORITY-NOT
TABLE1 = {
    ("majority", "add", 16): {"cone": 12, "mip": 7},
    ("majority", "add", 32): {"cone": 14, "mip": 10},
    ("majority", "mul", 16): {"cone": 26, "mip": 16},
    ("majority", "mul", 32): {"cone": 30, "mip": 22},
    ("magic", "add", 16): {"cone": 28, "mip": 7},
    ("magic", "add", 32): {"cone": 42, "mip": 23},
    ("magic", "mul", 16): {"cone": 58, "mip": 16},
    ("magic", "mul", 32): {"cone": 86, "mip": 48},
}


def key_of(netlist: str):
    """('majority'|'magic', 'add'|'mul', bits) for our netlist file names."""
    m = re.fullmatch(r"(add|mul)(\d+)_MAJ-NOT", netlist)
    if m:
        return ("majority", m.group(1), int(m.group(2)))
    m = re.fullmatch(r"adder_(\d+)bit", netlist)
    if m:
        return ("magic", "add", int(m.group(1)))
    return None


def from_logs(logdir: str) -> dict:
    best: dict = {}
    for f in sorted(glob.glob(os.path.join(logdir, "*.out"))):
        with open(f, errors="replace") as fh:
            for line in fh:
                if not line.startswith("Single result"):
                    continue
                fn = re.search(r"'file_name': '([^']+)'", line)
                mm = re.search(r"'minMem': ([0-9.eE+-]+)", line)
                un = re.search(r"'UnprocessedNodes': (set\(\)|\{[^}]*\})", line)
                if not (fn and mm and un) or un.group(1) != "set()":
                    continue
                name = fn.group(1)[:-4] if fn.group(1).endswith(".txt") else fn.group(1)
                v = round(float(mm.group(1)))
                if name not in best or v < best[name]["mip"]:
                    best[name] = {"mip": v, "mip_src": f"MIP log {os.path.basename(f)}"}
    return best


def main(argv=None) -> int:
    argv = argv or sys.argv[1:]
    logdir, out = argv
    ref = from_logs(logdir)
    names = set(ref)
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
    for sub in ("MAGIC-NOR", "MAJORITY-NOT"):
        names |= {fn[:-4] for fn in os.listdir(os.path.join(data_dir, sub)) if fn.endswith(".txt")}
    for name in sorted(names):
        k = key_of(name)
        if k in TABLE1:
            ref.setdefault(name, {})
            ref[name].update({"mip": TABLE1[k]["mip"], "mip_src": "paper Table 1",
                              "cone": TABLE1[k]["cone"], "cone_src": "paper Table 1"})
    tmp = out + ".tmp"
    with open(tmp, "w") as f:
        json.dump(dict(sorted(ref.items())), f, indent=1)
    os.replace(tmp, out)
    print(f"{len(ref)} netlists with a reference value -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
