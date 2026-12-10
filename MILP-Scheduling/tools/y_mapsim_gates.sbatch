#!/bin/bash
# MAPSIM on our gate graphs (NOT = real operation): 64 adders, mul8/mul16 MAJ, 5 ISCAS-85; 8 shards.
#   cd MILP-Scheduling && sbatch --array=0-7 tools/y_mapsim_gates.sbatch
#SBATCH --job-name=Y_mapsim_gates
#SBATCH --account=rewetz
#SBATCH --qos=rewetz
#SBATCH --cpus-per-task=4
#SBATCH --mem=16gb
#SBATCH --time=02:00:00
#SBATCH --output=logs_rev1/%x.%A_%a.out
set -euo pipefail
log() { echo "[$(date '+%F %T')] $*" >&2; }
cd /blue/rewetz/vkamineni/Projects/ESO_D/MILP-Scheduling
module load python/3.11
T=${SLURM_ARRAY_TASK_ID:-0}
log "shard $T/8 on $(hostname), git $(git rev-parse --short HEAD)"
python -u tools/y_mapsim_gates.py --out Results_rev1/mapsim_gates/raw.shard${T}of8.csv --shard $T/8 \
  data/MAGIC-NOR/*.txt data/MAJORITY-NOT/*.txt Results_rev1/mip/iscas/netlists/MAGIC-NOR/*.txt
log done
