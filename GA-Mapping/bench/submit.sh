#!/bin/bash
#SBATCH --job-name=gabench
#SBATCH --qos=rewetz-b
#SBATCH --cpus-per-task=64
#SBATCH --mem=32gb
#SBATCH --time=02:00:00
#SBATCH --output=bench/logs/gabench.%j.out
# usage (from GA-Mapping/): sbatch bench/submit.sh <variants> <outdir>
ml python/3.10
python3 bench/ga_bench.py run --variants "$1" --procs 64 --out "$2"
