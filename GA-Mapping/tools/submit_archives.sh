#!/bin/bash
#SBATCH --job-name=archives
#SBATCH --qos=rewetz-b
#SBATCH --cpus-per-task=8
#SBATCH --mem=16gb
#SBATCH --time=04:00:00
#SBATCH --array=0-7
#SBATCH --output=results_rev1/logs/archives.%A_%a.out
# usage (from GA-Mapping/): sbatch tools/submit_archives.sh <outdir>
ml python/3.10
python3 tools/fit_report.py archive --shard ${SLURM_ARRAY_TASK_ID}/8 --procs 8 --out "$1"
