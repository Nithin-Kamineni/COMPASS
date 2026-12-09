#!/bin/bash
# Build OptiPIM's Ramulator 2 + PIM extension with the C5 overlay (session C5, P7b).
# Pristine source: OptiPIM repo commit 9be8f9a (Baselines/OptiPIM, not tracked here). The overlay
# files under overlay/src replace or add files; every change is marked "[C5 PimWeave]" and is off
# by default, so OptiPIM's own configs behave as upstream. Output: tools/ramulator/sim/build/ramulator2
#   sbatch -q rewetz-b -A rewetz -c 8 --mem=16G -t 00:45:00 -o build.log tools/ramulator/build.sh
set -euo pipefail
ts(){ echo "[$(date +%T)] $*" >&2; }
ml gcc/12.2.0 cmake/3.30.5 2>/dev/null || true
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
[ -n "${SLURM_SUBMIT_DIR:-}" ] && [ -f "$SLURM_SUBMIT_DIR/tools/ramulator/build.sh" ] && HERE=$SLURM_SUBMIT_DIR/tools/ramulator
SRC=${OPTIPIM_SIM:-/blue/rewetz/vkamineni/Projects/ESO/Baselines/OptiPIM/simulator}
DST=$HERE/sim
ts "copy $SRC -> $DST"
mkdir -p "$DST"
rsync -a --delete --exclude build --exclude libramulator.so --exclude ramulator2 "$SRC/" "$DST/"
rsync -a "$HERE/overlay/src/" "$DST/src/"   # license files stay in overlay/ (NOTICE.md)
git -C "$SRC/.." rev-parse --short HEAD > "$DST/OPTIPIM_COMMIT" 2>/dev/null || echo unknown > "$DST/OPTIPIM_COMMIT"
mkdir -p "$DST/build"; cd "$DST/build"
ts cmake; cmake .. -DCMAKE_BUILD_TYPE=Release > ../cmake.log 2>&1
ts make; make -j"${SLURM_CPUS_PER_TASK:-8}" > ../make.log 2>&1 || { tail -40 ../make.log >&2; exit 1; }
ts "built $(ls -la ramulator2 2>/dev/null || ls -la ../ramulator2)"
