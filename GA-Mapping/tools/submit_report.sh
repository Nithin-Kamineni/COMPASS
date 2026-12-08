#!/bin/bash
#SBATCH --job-name=fitreport
#SBATCH --qos=rewetz-b
#SBATCH --cpus-per-task=2
#SBATCH --mem=16gb
#SBATCH --time=04:00:00
#SBATCH --output=results_rev1/logs/fitreport.%j.out
# usage (from GA-Mapping/): sbatch tools/submit_report.sh <archives> <out-prefix> [--set k=v ...]
# writes <out-prefix>.md and <out-prefix>.json; knobs from data_config/experiment.json + --set
ml python/3.10
arc="$1"; out="$2"; shift 2
python3 -u tools/fit_report.py report --archives "$arc" --json "$out.json" "$@" > "$out.md.tmp" && mv "$out.md.tmp" "$out.md"
