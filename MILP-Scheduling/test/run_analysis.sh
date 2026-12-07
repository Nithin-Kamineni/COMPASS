#!/bin/bash
# run_analysis.sh
# Runs adder_stats.py against the MAJORITY-NOT netlist directory.
# Usage: ./run_analysis.sh [netlist_dir]

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NETLIST_DIR="${1:-/blue/rewetz/vkamineni/Projects/ESO/MILP-Scheduling/data/MAJORITY-NOT}"

python3 "$SCRIPT_DIR/adder_stats.py" "$NETLIST_DIR"
