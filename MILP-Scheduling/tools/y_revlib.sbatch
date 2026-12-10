#!/bin/bash
# Table A1 RevLib part: tasks 1..23 = 15-min exact search per circuit; task 24 = MAPSIM on our gate graph (NOT = real operation).
#   cd MILP-Scheduling && sbatch --array=1-24 tools/y_revlib.sbatch
#SBATCH --job-name=Y_revlib
#SBATCH --account=rewetz
#SBATCH --qos=rewetz
#SBATCH --cpus-per-task=4
#SBATCH --mem=16gb
#SBATCH --time=01:30:00
#SBATCH --output=logs_rev1/%x.%A_%a.out
set -euo pipefail
log() { echo "[$(date '+%F %T')] $*" >&2; }
cd /blue/rewetz/vkamineni/Projects/ESO_D/MILP-Scheduling
read -ra C < Results_rev1/mip/revlib_list.txt
T=${SLURM_ARRAY_TASK_ID:-24}
log "task $T on $(hostname), git $(git rev-parse --short HEAD)"
if [ "$T" -le "${#C[@]}" ]; then
  N=${C[$((T-1))]}
  .venv/bin/python -u tools/iscas_exact.py "$N" --time-limit 900 --out Results_rev1/mip/iscas/exact_${N}.json
else
  module load python/3.11
  python -u tools/y_mapsim_gates.py --out Results_rev1/mapsim_gates/revlib.csv --jobs 4 \
    --work Results_rev1/mapsim_gates/work Results_rev1/mip/revlib/netlists/MAGIC-NOR/*.txt
fi
log done
