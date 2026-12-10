#!/bin/bash
# 20-min multistart seed per hard ISCAS circuit (tasks 1..3 = c499, c1908, c2670) -> Results_rev1/mip/runs/YM_<c>.json
#SBATCH --job-name=Y_multistart
#SBATCH --account=rewetz
#SBATCH --qos=rewetz-b
#SBATCH --cpus-per-task=1
#SBATCH --mem=8gb
#SBATCH --time=00:40:00
#SBATCH --output=logs_rev1/%x.%A_%a.out
set -euo pipefail
cd /blue/rewetz/vkamineni/Projects/ESO_D/MILP-Scheduling
C=(c499 c1908 c2670); N=${C[$((SLURM_ARRAY_TASK_ID-1))]}
echo "[$(date '+%F %T')] $N on $(hostname)" >&2
.venv/bin/python -u tools/y_multistart.py $N --minutes 20 --out Results_rev1/mip/runs/YM_$N.json
