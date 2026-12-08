#!/bin/bash
#SBATCH --job-name=pilot
#SBATCH --qos=rewetz-b
#SBATCH --cpus-per-task=8
#SBATCH --mem=24gb
#SBATCH --time=03:00:00
#SBATCH --output=results_rev1/logs/pilot.%A_%a.out
# P6a-9 pilot of the search baselines (tools/pilot_baselines.py). One array task runs every
# n-th job (n = array size) on 8 processes; finished archives are skipped.
# usage (from GA-Mapping/): sbatch --array=0-63 tools/submit_pilot.sh random_map,timeloop_mapper
ml python/3.10
n=$((SLURM_ARRAY_TASK_MAX + 1))
echo "[$(date +%T)] task ${SLURM_ARRAY_TASK_ID}/$n on $(hostname)" >&2
python3 -u tools/pilot_baselines.py run --methods "$1" --task ${SLURM_ARRAY_TASK_ID}/$n --procs 8
