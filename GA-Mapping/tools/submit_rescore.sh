#!/bin/bash
#SBATCH --job-name=rescore
#SBATCH --qos=rewetz-b
#SBATCH --cpus-per-task=32
#SBATCH --mem=64gb
#SBATCH --time=04:00:00
#SBATCH --output=results_rev1/logs/rescore.%j.out
# P6a-4 report: imported baselines vs ours per model (tools/rescore_imports.py report).
ml python/3.10
export ESO_ILP_TIME_LIMIT_S=${ESO_ILP_TIME_LIMIT_S:-120}
echo "[$(date +%T)] rescore report on $(hostname), ILP cap ${ESO_ILP_TIME_LIMIT_S} s" >&2
python3 -u tools/rescore_imports.py report --procs 32 "$@"
