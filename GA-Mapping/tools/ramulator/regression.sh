#!/bin/bash
# C5-3 regression: OptiPIM's own shipped configs on the C5 build (every overlay switch at its default
# = upstream behaviour) must reproduce the pristine build's numbers on the C5-0 smoke trace
# (C5-0 pristine build: HBM-PIM 7.23 M cycles; SIMDRAM with sim_timesteps=2000: 97,147,247 cycles).
set -euo pipefail
ts(){ echo "[$(date +%T)] $*" >&2; }
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
SIM=$HERE/sim; BIN=$SIM/build/ramulator2
TR=${C5_SMOKE_TRACE:-$HERE/regression_smoke.trace}   # hand-written 3x3 conv, 64->64, 56x56 (C5-0)
W=$(mktemp -d); cp "$TR" "$W/smoke_conv.trace"; cd "$W"
ts hbmpim; "$BIN" -f "$SIM/hbmpim_config.yaml" --param Frontend.path=smoke_conv.trace | grep memory_system_cycles
ts simdram; "$BIN" -f "$SIM/simdram_config.yaml" --param Frontend.path=smoke_conv.trace \
  --param Frontend.PimCodeGen.sim_timesteps=2000 | grep -E "SimTimeSteps|memory_system_cycles"
ts done
