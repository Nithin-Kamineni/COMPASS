#!/bin/bash
#SBATCH --account=rewetz
#SBATCH --qos=rewetz
#SBATCH --cpus-per-task=1
#SBATCH --mem=48gb
#SBATCH --time=8:00:00
#SBATCH --output=logs_rev1/%x.%j.out
cd /blue/rewetz/vkamineni/Projects/ESO_D/MILP-Scheduling
exec .venv/bin/python -u tools/certify.py "$@"
