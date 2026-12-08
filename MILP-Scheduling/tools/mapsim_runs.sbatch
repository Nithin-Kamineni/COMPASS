#!/bin/bash
#SBATCH --job-name=mapsim-runs
#SBATCH --qos=rewetz-b
#SBATCH --account=rewetz
#SBATCH --cpus-per-task=16
#SBATCH --mem=48gb
#SBATCH --time=08:00:00
#SBATCH --output=/blue/rewetz/vkamineni/Projects/ESO_S/MILP-Scheduling/Results_rev1/mapsim/slurm-%A_%a.out
# P6d-3/4: MAPSIM on our netlists. One array task per shard:
#   sbatch --array=0-(N-1) tools/mapsim_runs.sbatch            (all netlists, N shards)
#   NETLISTS="data/MAGIC-NOR/adder_16bit.txt ..." sbatch tools/mapsim_runs.sbatch   (smoke)
# Each shard writes Results_rev1/mapsim/raw.shard<i>of<n>.csv; mapsim_table.py merges them.
set -euo pipefail
log() { echo "[$(date '+%F %T')] $*" >&2; }
cd /blue/rewetz/vkamineni/Projects/ESO_S/MILP-Scheduling
module load python/3.11
BIN=/blue/rewetz/vkamineni/Projects/ESO/Baselines/MAPSIM/build/src/MAPSIM
N=${SLURM_ARRAY_TASK_COUNT:-1}; I=${SLURM_ARRAY_TASK_ID:-0}
OUT=${OUT:-Results_rev1/mapsim/raw.shard${I}of${N}.csv}
NETLISTS=${NETLISTS:-"$(ls data/MAGIC-NOR/*.txt data/MAJORITY-NOT/*.txt)"}
LOGDIR=${LOGDIR:-/blue/rewetz/vkamineni/Projects/ESO/Baselines/mapsim_logs}
log "shard $I/$N bin $BIN ($(md5sum $BIN | cut -c1-12)) commit $(git rev-parse --short HEAD)"
python -u tools/run_mapsim.py --bin "$BIN" --out "$OUT" --vdir Results_rev1/mapsim/verilog \
  --logdir "$LOGDIR" --shard "$I/$N" --jobs "${SLURM_CPUS_PER_TASK:-1}" ${KINDS:+--kinds $KINDS} $NETLISTS
log "done -> $OUT"
