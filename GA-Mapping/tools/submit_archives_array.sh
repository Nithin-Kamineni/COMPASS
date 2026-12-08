#!/bin/bash
#SBATCH --job-name=archives
#SBATCH --qos=rewetz-b
#SBATCH --cpus-per-task=6
#SBATCH --mem=8gb
#SBATCH --time=01:00:00
#SBATCH --array=0-237
#SBATCH --output=results_rev1/logs/archarr.%A_%a.out
# One array task per (unique shape, substrate) job (119 shapes x 2 = 238; F8 shares a shape's
# archive between all layers that have it). Inside a task the 13 budgets x restarts GA runs use
# 6 processes. usage (from GA-Mapping/): sbatch tools/submit_archives_array.sh <outdir> [--models a,b]
ml python/3.10
out="$1"; shift
python3 -u tools/fit_report.py archive --shard ${SLURM_ARRAY_TASK_ID}/238 --procs 6 --out "$out" "$@"
