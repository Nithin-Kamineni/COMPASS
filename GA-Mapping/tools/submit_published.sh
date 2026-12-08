#!/bin/bash
#SBATCH --job-name=pubbase
#SBATCH --qos=rewetz-b
#SBATCH --cpus-per-task=8
#SBATCH --mem=24gb
#SBATCH --time=08:00:00
#SBATCH --output=results_rev1/logs/published.%A_%a.out
# P6b pilot of the search baselines as published (tools/published_baselines.py, D27). One array
# task runs every n-th job (n = array size) on 8 processes; finished results are skipped.
# usage (from GA-Mapping/): sbatch --array=0-71 tools/submit_published.sh gamma,ares,medea [--models resnet50,efficientnet_b0 --seeds 0]
ml python/3.10
n=$((SLURM_ARRAY_TASK_MAX + 1))
echo "[$(date +%T)] task ${SLURM_ARRAY_TASK_ID}/$n on $(hostname)" >&2
python3 -u tools/published_baselines.py run --methods "$1" --task ${SLURM_ARRAY_TASK_ID}/$n --procs 8 "${@:2}"
