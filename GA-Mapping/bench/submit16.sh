#!/bin/bash
#SBATCH --job-name=gabench
#SBATCH --qos=rewetz-b
#SBATCH --cpus-per-task=8
#SBATCH --mem=8gb
#SBATCH --time=01:00:00
#SBATCH --array=0-15
#SBATCH --output=bench/logs/gabench.%A_%a.out
# usage (from GA-Mapping/): sbatch bench/submit.sh <variants> <outdir>
ml python/3.10
python3 -u bench/ga_bench.py run --variants "$1" --procs 8 --shard ${SLURM_ARRAY_TASK_ID}/16 --out "$2"
