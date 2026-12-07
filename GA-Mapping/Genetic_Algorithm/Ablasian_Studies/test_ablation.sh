#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16gb
#SBATCH --partition=hpg-default
#SBATCH --time=4:00:00
#SBATCH --array=0-53        # one task per layer (resnet50 has 54 layers, indices 0-53)
                             # override at submission: sbatch --array=4-50 test_ablation.sh
#SBATCH --output=/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping/Genetic_Algorithm/Ablasian_Studies/logs/%x.%A_%a.out

date; hostname; pwd

# ============================================================
# Configuration — edit these before submitting
# ============================================================
MODEL="resnet50"
BANKS="65536banks"

# Layer index range (0-based, inclusive).
# These filter which SLURM array tasks actually run a layer.
# Alternatively, override the --array directive at submission time:
#   sbatch --array=4-50 test_ablation.sh
START_INDEX=1    # first layer index to process
END_INDEX=-1     # last layer index (-1 = run up to the last available layer)

ALPHA_STEPS=21   # 21 → alpha in {0.00, 0.05, 0.10, ..., 1.00}
POPULATION=64
GENERATIONS=100
RESTARTS=3
FRAMEWORK="ESO"
# ============================================================

PYTHON="/apps/python/3.10/bin/python3"
REPO="/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping"
SCRIPT="${REPO}/Genetic_Algorithm/Ablasian_Studies/ablation_study.py"
LAYER_DIR="${REPO}/nn_models/${MODEL}/single_layers/${BANKS}"
OUT_DIR="${REPO}/Genetic_Algorithm/Ablasian_Studies/results_images"

mkdir -p "${REPO}/Genetic_Algorithm/Ablasian_Studies/logs"

if [ ! -d "${LAYER_DIR}" ]; then
  echo "ERROR: Layer directory not found: ${LAYER_DIR}"
  exit 1
fi

# Build a sorted array of all .mlir files in the layer directory
mapfile -t LAYER_FILES < <(find "${LAYER_DIR}" -maxdepth 1 -name "*.mlir" | sort)
TOTAL_LAYERS=${#LAYER_FILES[@]}

if [ "${TOTAL_LAYERS}" -eq 0 ]; then
  echo "ERROR: No .mlir files found in ${LAYER_DIR}"
  exit 1
fi

# Resolve END_INDEX: -1 means run through the last layer
if [ "${END_INDEX}" -eq -1 ] || [ "${END_INDEX}" -ge "${TOTAL_LAYERS}" ]; then
  END_INDEX=$((TOTAL_LAYERS - 1))
fi

echo "Model      : ${MODEL} (${BANKS})"
echo "Found      : ${TOTAL_LAYERS} layers"
echo "Range      : indices ${START_INDEX} to ${END_INDEX}"
echo "Alpha steps: ${ALPHA_STEPS}"
echo "GA         : pop=${POPULATION}, gen=${GENERATIONS}, restarts=${RESTARTS}"
echo ""

# Each SLURM array task handles one layer.
# Map task ID → layer file index.
LAYER_IDX=${SLURM_ARRAY_TASK_ID}

# Skip tasks outside the requested START_INDEX..END_INDEX window
if [ "${LAYER_IDX}" -lt "${START_INDEX}" ] || [ "${LAYER_IDX}" -gt "${END_INDEX}" ]; then
  echo "Task ${LAYER_IDX}: outside range [${START_INDEX}, ${END_INDEX}] — skipping."
  exit 0
fi

# Skip if index exceeds available layers
if [ "${LAYER_IDX}" -ge "${TOTAL_LAYERS}" ]; then
  echo "Task ${LAYER_IDX}: index >= total layers (${TOTAL_LAYERS}) — skipping."
  exit 0
fi

MLIR="${LAYER_FILES[$LAYER_IDX]}"
LAYER_NAME=$(basename "${MLIR}" .mlir)

echo "Layer [${LAYER_IDX}/${END_INDEX}]: ${LAYER_NAME}"
echo ""

"${PYTHON}" "${SCRIPT}" \
  --mlir        "${MLIR}" \
  --framework   "${FRAMEWORK}" \
  --alpha-steps "${ALPHA_STEPS}" \
  --population  "${POPULATION}" \
  --generations "${GENERATIONS}" \
  --restarts    "${RESTARTS}" \
  --out-dir     "${OUT_DIR}"

echo ""
echo "Layer ${LAYER_IDX} complete."
