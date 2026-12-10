#!/bin/bash
#SBATCH --job-name=Y_round2_pick
#SBATCH --account=rewetz
#SBATCH --qos=rewetz
#SBATCH --cpus-per-task=1
#SBATCH --mem=4gb
#SBATCH --time=00:20:00
#SBATCH --output=logs_rev1/%x.%j.out
set -euo pipefail
cd /blue/rewetz/vkamineni/Projects/ESO_D/MILP-Scheduling
.venv/bin/python -u tools/y_round2.py
