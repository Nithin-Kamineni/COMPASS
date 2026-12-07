#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16gb
#SBATCH --partition=hpg-default
#SBATCH --time=4:00:00
#SBATCH --output=/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping/Genetic_Algorithm/Ablasian_Studies/logs/%x.%A.out
#
# Runs ONLY the RANDOM baseline (skips HEUR/ASIC/PIM-DL and the combined
# comparison plot, and does not require COMPASS's aggregate CSV to exist).
# Use this to iterate on RANDOM_RESTARTS/RANDOM_GENERATIONS in isolation
# when RANDOM is struggling to find legal genomes for some layers, without
# re-running the (already-working, slower) HEUR/ASIC/PIM-DL sweep each time.
# Can be submitted with `sbatch` or run directly with
# `bash run_random_only.sh` (the #SBATCH lines are no-ops then).
#
# A restart index only survives into Other_Frameworks/RANDOM/summary.csv if
# EVERY layer found a legal genome at that index, so if summary.csv ends up
# empty/short, bump RANDOM_GENERATIONS FIRST, not RANDOM_RESTARTS: measured
# directly on resnet50, going from 3->10->30 generations took some layers'
# per-restart legality rate from ~25%->40%->80%. RANDOM_RESTARTS only adds
# more independent trials at whatever rate RANDOM_GENERATIONS gives you — it
# doesn't raise that rate. And the math is unforgiving either way: with 54
# layers, even an 80%-per-layer rate means only 0.8^54 (~1 in a million) of
# restart indices are legal in ALL layers simultaneously, so most layers
# need to be near ~99% before summary.csv reliably gets more than a couple
# of rows. (Leave SKIP_EXISTING=false when you change either knob, so every
# layer is regenerated rather than reusing the old, smaller results.)

date; hostname; pwd

# ============================================================
# Configuration — edit before running
# ============================================================
MODEL="efficientnet_b0"   # "resnet50" or "efficientnet_b0"
BANKS="65536banks"
FRAMEWORK="ESO"
POPULATION=64
RANDOM_RESTARTS=50
RANDOM_GENERATIONS=8   # the more impactful knob — see note above before raising RANDOM_RESTARTS instead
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
echo "GA (random)     : pop=${POPULATION}, restarts=${RANDOM_RESTARTS}, generations=${RANDOM_GENERATIONS}, seed=${SEED}"
echo "Output          : ${OUT_DIR}/RANDOM"
echo "Progress        : tail -f the SLURM log, or watch -n5 cat ${OUT_DIR}/RANDOM/progress.txt"
echo ""

ARGS=(
  --model              "${MODEL}"
  --banks              "${BANKS}"
  --framework          "${FRAMEWORK}"
  --population         "${POPULATION}"
  --random-restarts    "${RANDOM_RESTARTS}"
  --random-generations "${RANDOM_GENERATIONS}"
  --seed               "${SEED}"
  --out-dir            "${OUT_DIR}"
  --random-only
)

if [ "${SKIP_EXISTING}" = true ]; then
  ARGS+=(--skip-existing)
fi

"${PYTHON}" "${SCRIPT}" "${ARGS[@]}"

echo ""
echo "RANDOM-only run complete."
