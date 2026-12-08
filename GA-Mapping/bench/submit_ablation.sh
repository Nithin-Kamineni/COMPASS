#!/bin/bash
#SBATCH --job-name=ga_abl
#SBATCH --qos=rewetz-b
#SBATCH --cpus-per-task=8
#SBATCH --mem=16gb
#SBATCH --time=02:00:00
#SBATCH --array=0-31
#SBATCH --output=bench/logs/ga_abl.%A_%a.out
# R2.6 GA ablation (P7, session C4): population {64..1024} x tournament k {2,3,5,8}, 200
# generations, production operators (F3 F4 F6 F10 P), the bench's 32 layers x 2 substrates x 10 seeds.
# usage (from GA-Mapping/): sbatch bench/submit_ablation.sh <variants> <outdir>
ml python/3.10
echo "[$(date +%T)] shard ${SLURM_ARRAY_TASK_ID}/32 on $(hostname)" >&2
python3 -u bench/ga_bench.py run --variants "$1" --procs 8 --shard ${SLURM_ARRAY_TASK_ID}/32 --out "$2"
echo "[$(date +%T)] done" >&2
