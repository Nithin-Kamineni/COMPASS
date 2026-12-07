#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16gb
#SBATCH --partition=hpg-default
#SBATCH --time=8:00:00
#SBATCH --output=/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping/Genetic_Algorithm/Ablasian_Studies/logs/%x.%A.out
#
# Single sequential job (no SLURM array) that runs the GA Pareto sweep for
# every layer of a model and sums latency/energy per alpha into one
# whole-model Pareto front. Can be submitted with `sbatch` or run directly
# with `bash run_aggregate_pareto.sh` (the #SBATCH lines are no-ops then).

date; hostname; pwd

# ============================================================
# Configuration — edit before running
# ============================================================
MODEL="efficientnet_b0"   # "resnet50" or "efficientnet_b0"
BANKS="65536banks"
ALPHA_STEPS=11
POPULATION=64
GENERATIONS=100
RESTARTS=3
SEED=0
FRAMEWORK="ESO"
SKIP_EXISTING=false   # set true to resume: reuse per-layer CSVs already on disk
# ============================================================

export PYTHONUNBUFFERED=1   # flush prints immediately so logs/progress are visible while the job runs

PYTHON="/apps/python/3.10/bin/python3"
REPO="/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping"
SCRIPT="${REPO}/Genetic_Algorithm/Ablasian_Studies/aggregate_pareto.py"
OUT_DIR="${REPO}/Genetic_Algorithm/Ablasian_Studies/results_images/aggregate/${MODEL}"

mkdir -p "${REPO}/Genetic_Algorithm/Ablasian_Studies/logs"

echo "Model        : ${MODEL} (${BANKS})"
echo "Alpha steps  : ${ALPHA_STEPS}"
echo "GA           : pop=${POPULATION}, gen=${GENERATIONS}, restarts=${RESTARTS}, seed=${SEED}"
echo "Output       : ${OUT_DIR}"
echo "Progress     : tail -f the SLURM log, or watch -n5 cat ${OUT_DIR}/progress.txt"
echo ""

ARGS=(
  --model        "${MODEL}"
  --banks        "${BANKS}"
  --framework    "${FRAMEWORK}"
  --alpha-steps  "${ALPHA_STEPS}"
  --population   "${POPULATION}"
  --generations  "${GENERATIONS}"
  --restarts     "${RESTARTS}"
  --seed         "${SEED}"
  --out-dir      "${OUT_DIR}"
)

if [ "${SKIP_EXISTING}" = true ]; then
  ARGS+=(--skip-existing)
fi

"${PYTHON}" "${SCRIPT}" "${ARGS[@]}"

echo ""
echo "Aggregate Pareto sweep complete."
