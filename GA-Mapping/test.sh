#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=3
#SBATCH --mem=32gb
#SBATCH --partition=hpg-default
#SBATCH --time=36:00:00
#SBATCH --array=0-0
#SBATCH --output=logs-maj/%x.%A_%a.out

date;hostname;pwd

module load singularity

CPEX_BIN="/blue/rewetz/vkamineni/cplex_local/cplex/bin/x86-64_linux/cplex"

if [ ! -x "${CPEX_BIN}" ]; then
  echo "ERROR: CPLEX binary not found at ${CPEX_BIN}"
  exit 1
fi
echo "Using CPLEX binary: ${CPEX_BIN}"

REPO="/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping"

# # MODELS=("alexnet",
#     "bert",
#     "resnet50",
#     "resnet152",
#     "vgg16",
#     "mobilenet_v2",
#     "efficientnet_b0",
#     "unet")

# 17
# MODELS=("resnet152" "resnet152" "resnet152" "resnet152" "resnet152" "resnet152" "resnet50" "resnet50" "vgg16" "unet" "mobilenet_v2" "mobilenet_v2" "efficientnet_b0" "efficientnet_b0"    "bert"    "bert"    "bert" "alexnet")
# INDICES=("0 25"      "25 50"     "50 75"      "75 100"    "100 130"    "130 -1"   "0 28"     "28 -1"  "-1 -1" "-1 -1"    "0 25"        "25 -1"         "0 27"             "27 -1"         "0 25"    "25 50"   "50 -1" "-1 -1")

MODELS=("efficientnet_b0")
INDICES=("-1 -1")

MODEL="${MODELS[$SLURM_ARRAY_TASK_ID]}"
read START_INDEX END_INDEX <<< "${INDICES[$SLURM_ARRAY_TASK_ID]}"
DIRECTORY="nn_models/${MODEL}/single_layers/65536banks"
echo "Running model: ${MODEL} (${DIRECTORY}) [${START_INDEX}-${END_INDEX}]"

singularity exec \
  --bind /blue/rewetz/vkamineni/cplex_local:/cplex \
  --bind "${REPO}:${REPO}" \
  --env CPEX_BIN="${CPEX_BIN}" \
  /blue/rewetz/vkamineni/containers/milpimage4.sif \
  bash -lc "cd '${REPO}' && python3 -m Genetic_Algorithm \
  --directory ${DIRECTORY} --print-analytical \
  --start-index ${START_INDEX} --end-index ${END_INDEX} --framework-map magic --mapping-framework ASIC"

  #  --framework ESO
  # --mapping-framework ALL,ASIC,HEUR,PIMDL