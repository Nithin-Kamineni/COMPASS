#!/bin/bash
#SBATCH --job-name=mapsim-build
#SBATCH --qos=rewetz-b
#SBATCH --account=rewetz
#SBATCH --cpus-per-task=16
#SBATCH --mem=32gb
#SBATCH --time=02:00:00
#SBATCH --output=/blue/rewetz/vkamineni/Projects/ESO_S/Baselines/logs/mapsim-build-%j.out
# P6d-1: build MAPSIM (TCAD'26, MIT; github.com/Flians/MAPSIM) as a separate
# tool. The clone lives outside git control at ESO/Baselines/MAPSIM; only this
# script and the patches in Baselines/mapsim/ are ours.
set -euo pipefail
log() { echo "[$(date '+%F %T')] $*" >&2; }
MAPSIM_DIR=${MAPSIM_DIR:-/blue/rewetz/vkamineni/Projects/ESO/Baselines/MAPSIM}
PATCH_DIR=$(cd "$(dirname "$0")" 2>/dev/null && pwd)/mapsim
[ -f "$PATCH_DIR/hash.hpp" ] || PATCH_DIR=/blue/rewetz/vkamineni/Projects/ESO_S/Baselines/mapsim
# gcc/12.2.0, not 14.2.0: mockturtle's pinned commit does not compile with gcc 14
# (events.hpp misses <algorithm>; choice_view assigns a const member).
module load cmake/3.30.5 gcc/12.2.0 boost/1.77
# src/CMakeLists.txt does not add Boost's include dir to the MAPSIM target
export CPATH="$HPC_BOOST_INC${CPATH:+:$CPATH}"
which cmake gcc g++; g++ --version | head -1
cd "$MAPSIM_DIR"
log "commit $(git rev-parse HEAD)"
cp "$PATCH_DIR/hash.hpp" lib/mockturtle/lib/bill/bill/utils/hash.hpp   # README patch
for p in "$PATCH_DIR"/*.patch; do [ -e "$p" ] || continue
  if git apply --check "$p" 2>/dev/null; then git apply "$p"; log "applied $(basename "$p")"
  elif git apply --reverse --check "$p" 2>/dev/null; then log "$(basename "$p") already applied"
  else log "ERROR: $(basename "$p") neither applies nor is applied (clone edited by hand?)"; exit 1; fi
done
export MAKEFLAGS="-j${SLURM_CPUS_PER_TASK:-8}"
# igraph installs into lib64/ here, but MAPSIM's CMakeLists only hints lib/
export CMAKE_PREFIX_PATH="$MAPSIM_DIR/lib/igraph/build/install${CMAKE_PREFIX_PATH:+:$CMAKE_PREFIX_PATH}"
[ -x build/src/MAPSIM ] || rm -rf build   # a failed configure leaves a stale CMakeCache
# pre-configure without mockturtle's examples (not needed); build.sh then re-uses the cache
mkdir -p build && (cd build && cmake -DCMAKE_BUILD_TYPE=Release -DMOCKTURTLE_EXAMPLES=OFF ..) || true
log "build.sh start"
bash build.sh
test -x build/src/MAPSIM
log "build OK; running the repo's own example (adder 256, l-level)"
mkdir -p "$MAPSIM_DIR/selftest" && cd "$MAPSIM_DIR/selftest"
ln -sfn ../OPP OPP
echo "adder 256" > benchmarks.txt
timeout 1800 ../build/src/MAPSIM l-level > selftest.log 2>&1 || log "MAPSIM exit $?"
tail -30 selftest.log; cat result.csv
log BUILD_AND_TEST_DONE
