#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16gb
#SBATCH --partition=hpg-default
#SBATCH --time=4:00:00
#SBATCH --array=0-2        # 54 ResNet50 layers (indices 0-53)
                             # override at submission: sbatch --array=0-5 run_simulation_resnet.sh
#SBATCH --output=/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping/Genetic_Algorithm/Simulation/logs/%x.%A_%a.out

date; hostname; pwd

# ============================================================
# Configuration
# ============================================================
MODEL="resnet50"
BANKS="65536banks"
GENERATIONS=200
RESTARTS=3
POPULATION=64
SEED=0
FRAMEWORK="majority"
# ============================================================

PYTHON="/apps/python/3.10/bin/python3"
REPO="/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping"
SCRIPT="${REPO}/Genetic_Algorithm/Simulation/run_simulation.py"
LAYER_DIR="${REPO}/nn_models/${MODEL}/single_layers/${BANKS}"
RESULT_DIR="${REPO}/Genetic_Algorithm/Simulation/Result"

mkdir -p "${REPO}/Genetic_Algorithm/Simulation/logs"
mkdir -p "${RESULT_DIR}"

if [ ! -d "${LAYER_DIR}" ]; then
  echo "ERROR: Layer directory not found: ${LAYER_DIR}"
  exit 1
fi

# Build sorted array of all .mlir files
mapfile -t LAYER_FILES < <(find "${LAYER_DIR}" -maxdepth 1 -name "*.mlir" | sort)
TOTAL_LAYERS=${#LAYER_FILES[@]}

if [ "${TOTAL_LAYERS}" -eq 0 ]; then
  echo "ERROR: No .mlir files found in ${LAYER_DIR}"
  exit 1
fi

LAYER_IDX=${SLURM_ARRAY_TASK_ID}

if [ "${LAYER_IDX}" -ge "${TOTAL_LAYERS}" ]; then
  echo "Task ${LAYER_IDX}: index >= total layers (${TOTAL_LAYERS}) — skipping."
  exit 0
fi

MLIR="${LAYER_FILES[$LAYER_IDX]}"
GROUP_IDX=$((LAYER_IDX + 1))   # 1-based → Group1.txt through Group54.txt
LAYER_NAME=$(basename "${MLIR}" .mlir)

echo "Model       : ${MODEL} (${BANKS})"
echo "Total layers: ${TOTAL_LAYERS}"
echo "Layer       : [${LAYER_IDX}/${TOTAL_LAYERS}] ${LAYER_NAME}"
echo "Group file  : Group${GROUP_IDX}.txt"
echo "GA          : pop=${POPULATION}, gen=${GENERATIONS}, restarts=${RESTARTS}"
echo ""

"${PYTHON}" "${SCRIPT}" \
  --mlir        "${MLIR}" \
  --group-idx   "${GROUP_IDX}" \
  --model       "${MODEL}" \
  --framework   "${FRAMEWORK}" \
  --population  "${POPULATION}" \
  --generations "${GENERATIONS}" \
  --restarts    "${RESTARTS}" \
  --seed        "${SEED}" \
  --result-dir  "${RESULT_DIR}"

echo ""
echo "Layer ${LAYER_IDX} complete."
echo ""
echo "After all array tasks finish, merge results with:"
echo "  ${PYTHON} ${REPO}/Genetic_Algorithm/Simulation/merge_analytics.py"
