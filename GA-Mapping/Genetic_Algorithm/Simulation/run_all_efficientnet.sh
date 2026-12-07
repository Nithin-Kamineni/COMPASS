#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16gb
#SBATCH --partition=hpg-default
#SBATCH --time=4:00:00
#SBATCH --output=/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping/Genetic_Algorithm/Simulation/logs/%x.%j.out

date; hostname; pwd

# ============================================================
# Configuration — single job, loops over all efficientnet_b0 layers in-process
# ============================================================
MODEL="efficientnet_b0"
BANKS="65536banks"
GENERATIONS=200
RESTARTS=3
POPULATION=64
SEED=0
FRAMEWORK="majority"
# ============================================================

PYTHON="/apps/python/3.10/bin/python3"
REPO="/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping"
SCRIPT="${REPO}/Genetic_Algorithm/Simulation/run_all_layers.py"

mkdir -p "${REPO}/Genetic_Algorithm/Simulation/logs"

"${PYTHON}" "${SCRIPT}" \
  --model       "${MODEL}" \
  --banks       "${BANKS}" \
  --framework   "${FRAMEWORK}" \
  --population  "${POPULATION}" \
  --generations "${GENERATIONS}" \
  --restarts    "${RESTARTS}" \
  --seed        "${SEED}"

echo ""
echo "All ${MODEL} layers complete."
