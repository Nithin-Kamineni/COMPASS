#!/usr/bin/env python3
"""
Merge per-layer Group*_analytics.json files into a single Simulation_Performance.json.

Run this once after all SLURM array tasks complete:

  /apps/python/3.10/bin/python3 merge_analytics.py

To add a second model later, run the SLURM array for that model (producing new
Group*_analytics.json files) and run this script again — it appends to the
existing Simulation_Performance.json without touching prior model entries.

Usage:
  python merge_analytics.py
      --result-dir  Result/                        [default]
      --out-json    Result/Simulation_Performance.json  [default]
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# Script lives at GA-Mapping/Genetic_Algorithm/Simulation/ → go up 2 levels
_MAPPING_APPROCH = os.path.abspath(os.path.join(_SCRIPT_DIR, "..", ".."))
if _MAPPING_APPROCH not in sys.path:
    sys.path.insert(0, _MAPPING_APPROCH)

from Genetic_Algorithm.jsonfile_saving import upsert_ga_result_json  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Merge Group*_analytics.json files into Simulation_Performance.json."
    )
    parser.add_argument(
        "--result-dir", default=None,
        help="Directory containing Group*_analytics.json files (default: Result/ next to script)"
    )
    parser.add_argument(
        "--out-json", default=None,
        help="Output JSON path (default: Result/Simulation_Performance.json)"
    )
    args = parser.parse_args()

    result_dir = args.result_dir or os.path.join(_SCRIPT_DIR, "Result")
    out_json = args.out_json or os.path.join(result_dir, "Simulation_Performance.json")

    pattern = os.path.join(result_dir, "Group*_analytics.json")
    paths = sorted(glob.glob(pattern))

    if not paths:
        print(f"No files found matching: {pattern}")
        sys.exit(1)

    print(f"Found {len(paths)} analytics file(s) in {result_dir}")
    print(f"Output JSON     : {out_json}")
    print()

    merged = 0
    for path in paths:
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            model_name = data["model_name"]
            entry = data["entry"]
            upsert_ga_result_json(out_json, model_name, entry)
            print(f"  Merged: {os.path.basename(path)} → {entry['layersname']}")
            merged += 1
        except Exception as e:
            print(f"  SKIP {os.path.basename(path)}: {e}")

    print(f"\nMerged {merged} entries into {out_json}")
    print("Done.")


if __name__ == "__main__":
    main()
