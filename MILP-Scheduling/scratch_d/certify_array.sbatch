#!/bin/bash
#SBATCH --account=rewetz
#SBATCH --qos=rewetz
#SBATCH --cpus-per-task=1
#SBATCH --mem=32gb
#SBATCH --time=3:00:00
#SBATCH --output=logs_rev1/%x.%A_%a.out
cd /blue/rewetz/vkamineni/Projects/ESO_D/MILP-Scheduling
N=$(sed -n "${SLURM_ARRAY_TASK_ID}p" Results_rev1/mip/adders.txt)
mkdir -p Results_rev1/mip/certificates
exec .venv/bin/python -u tools/certify.py --netlists $N --time-limit 1800 --cone-time 300 --out Results_rev1/mip/certificates/certificates_${N}.json
