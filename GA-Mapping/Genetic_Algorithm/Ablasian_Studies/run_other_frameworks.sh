#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16gb
#SBATCH --partition=hpg-default
#SBATCH --time=24:00:00
#SBATCH --output=/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping/Genetic_Algorithm/Ablasian_Studies/logs/%x.%A.out
#
# Single sequential job (no SLURM array) that benchmarks COMPASS against
# HEUR/ASIC/PIM-DL/RANDOM baselines and produces one combined Pareto plot.
# Requires COMPASS's own aggregate to already exist for this model (run
# run_aggregate_pareto.sh first if it doesn't). Can be submitted with
# `sbatch` or run directly with `bash run_other_frameworks.sh` (the
# #SBATCH lines are no-ops then).
#
# This is a substantially bigger job than the COMPASS-only sweep: 3 baseline
# frameworks x COMPASS's full alpha x layer sweep (1 restart each), plus
# RANDOM_RESTARTS x layers of short random-search runs. Raise --time above
# if it doesn't finish in 24h.

date; hostname; pwd

# ============================================================
# Configuration — edit before running
# ============================================================
MODEL="efficientnet_b0"   # "resnet50" or "efficientnet_b0" — must match an already-computed COMPASS aggregate
BANKS="65536banks"
FRAMEWORK="ESO"
POPULATION=64
GENERATIONS=25
ALPHA_STEPS=21           # must match the alpha-steps COMPASS's aggregate was computed with
RESTARTS=1               # GA restarts per alpha value for HEUR/ASIC/PIMDL (COMPASS keeps its own 3, already baked into its aggregate)
RANDOM_RESTARTS=25
RANDOM_GENERATIONS=3
SEED=0
SKIP_EXISTING=false      # set true to resume: reuse per-layer CSVs already on disk
# ============================================================

export PYTHONUNBUFFERED=1   # flush prints immediately so logs/progress are visible while the job runs

PYTHON="/apps/python/3.10/bin/python3"
REPO="/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping"
SCRIPT="${REPO}/Genetic_Algorithm/Ablasian_Studies/aggregate_other_frameworks.py"
OUT_DIR="${REPO}/Genetic_Algorithm/Ablasian_Studies/results_images/aggregate/${MODEL}/Other_Frameworks"

mkdir -p "${REPO}/Genetic_Algorithm/Ablasian_Studies/logs"

echo "Model           : ${MODEL} (${BANKS})"
echo "Alpha steps     : ${ALPHA_STEPS}"
echo "GA (baselines)  : pop=${POPULATION}, gen=${GENERATIONS}, restarts=${RESTARTS}, seed=${SEED}"
echo "GA (random)     : restarts=${RANDOM_RESTARTS}, generations=${RANDOM_GENERATIONS}"
echo "Output          : ${OUT_DIR}"
echo "Progress        : tail -f the SLURM log, or watch -n5 cat ${OUT_DIR}/<FRAMEWORK>/progress.txt"
echo ""

ARGS=(
  --model              "${MODEL}"
  --banks              "${BANKS}"
  --framework          "${FRAMEWORK}"
  --population         "${POPULATION}"
  --generations        "${GENERATIONS}"
  --alpha-steps        "${ALPHA_STEPS}"
  --restarts           "${RESTARTS}"
  --random-restarts    "${RANDOM_RESTARTS}"
  --random-generations "${RANDOM_GENERATIONS}"
  --seed               "${SEED}"
  --out-dir            "${OUT_DIR}"
)

if [ "${SKIP_EXISTING}" = true ]; then
  ARGS+=(--skip-existing)
fi

"${PYTHON}" "${SCRIPT}" "${ARGS[@]}"

echo ""
echo "Framework comparison complete."
