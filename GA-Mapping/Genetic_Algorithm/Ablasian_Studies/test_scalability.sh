#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16gb
#SBATCH --partition=hpg-default
#SBATCH --time=4:00:00
#SBATCH --output=/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping/Genetic_Algorithm/Ablasian_Studies/logs/%x.%A.out

date; hostname; pwd

# ============================================================
# Configuration — edit before submitting
# ============================================================
MODEL_DIR="llama3-14B-1024"
LAYER_FILE="llama3-14b-1024.l8.fc8.linalg.mlir"
NUM_BANKS=65536
OBJECTIVE="energy"   # "energy" or "latency"
POPULATION=64
GENERATIONS=200
RESTARTS=3
SEED=0
FRAMEWORK="ESO"
# ============================================================

PYTHON="/apps/python/3.10/bin/python3"
REPO="/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping"
SCRIPT="${REPO}/Genetic_Algorithm/Ablasian_Studies/ablasian_scalability.py"
MLIR="${REPO}/nn_models/${MODEL_DIR}/single_layers/${LAYER_FILE}"
OUT_DIR="${REPO}/Genetic_Algorithm/Ablasian_Studies/results_images"

mkdir -p "${REPO}/Genetic_Algorithm/Ablasian_Studies/logs"

if [ ! -f "${MLIR}" ]; then
  echo "ERROR: MLIR file not found: ${MLIR}"
  exit 1
fi

echo "Layer      : ${MLIR}"
echo "Objective  : ${OBJECTIVE}"
echo "num_banks  : ${NUM_BANKS}"
echo "GA         : pop=${POPULATION}, gen=${GENERATIONS}, restarts=${RESTARTS}, seed=${SEED}"
echo "Output     : ${OUT_DIR}"
echo ""

"${PYTHON}" "${SCRIPT}" \
  --mlir        "${MLIR}" \
  --num-banks   "${NUM_BANKS}" \
  --framework   "${FRAMEWORK}" \
  --objective   "${OBJECTIVE}" \
  --population  "${POPULATION}" \
  --generations "${GENERATIONS}" \
  --restarts    "${RESTARTS}" \
  --seed        "${SEED}" \
  --out-dir     "${OUT_DIR}"

echo ""
echo "Scalability study complete."
