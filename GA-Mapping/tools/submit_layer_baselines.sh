#!/bin/bash
#SBATCH --job-name=c3base
#SBATCH --qos=rewetz-b
#SBATCH --cpus-per-task=8
#SBATCH --mem=24gb
#SBATCH --time=03:00:00
#SBATCH --output=results_rev1/logs/c3base.%A_%a.out
# Session C3 per-layer baselines as published (tools/layer_baselines.py). One array task runs every
# n-th unfinished job (n = array size) on 8 processes; finished results are skipped.
# usage (from GA-Mapping/): sbatch --array=0-39 tools/submit_layer_baselines.sh cimwise [--models resnet50,efficientnet_b0]
ml python/3.10
n=$((SLURM_ARRAY_TASK_MAX + 1))
echo "[$(date +%T)] task ${SLURM_ARRAY_TASK_ID}/$n on $(hostname)" >&2
python3 -u tools/layer_baselines.py run --method "$1" "${@:2}" --task ${SLURM_ARRAY_TASK_ID}/$n --procs 8
