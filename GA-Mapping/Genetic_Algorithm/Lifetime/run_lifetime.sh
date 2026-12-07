#!/usr/bin/env bash
set -euo pipefail

# ----------------------------------------------------------------------------
# Edit these to override the Python script's defaults without touching the
# .py file. Leave as-is to use the defaults baked into lifetime_writes.py.
# ----------------------------------------------------------------------------
JSON_PATH="/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping/Genetic_Algorithm/Mapping_Results_MAGIC/ALL/Main_GA_Analytical_Performance.json"
# WRITES_PER_MUL=2592
# WRITES_PER_RED=162
# WRITES_PER_MUL=600
# WRITES_PER_RED=75
WRITES_PER_MUL=156
WRITES_PER_RED=39
TOTAL_ROWS=67108864
# ----------------------------------------------------------------------------

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

python3 "$SCRIPT_DIR/lifetime_writes.py" \
    --json-path "$JSON_PATH" \
    --writes-per-mul "$WRITES_PER_MUL" \
    --writes-per-red "$WRITES_PER_RED" \
    --total-rows "$TOTAL_ROWS"
