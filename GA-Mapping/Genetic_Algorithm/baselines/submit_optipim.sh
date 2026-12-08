#!/bin/bash
# Submit OptiPIM over all layers as one sbatch array (one shard per task).
#   LEVEL=subarray NUM_PUS=1048576 SHARDS=64 bash submit_optipim.sh
#   LEVEL=bank     NUM_PUS=256     SHARDS=64 bash submit_optipim.sh
# NUM_PUS: PIM units one layer may use (D2 chip: 8 ch x 32 banks = 256 banks,
# x 4096 subarrays = 1,048,576 subarrays). Gurobi threads are capped at the
# task's CPUs. Smoke first: SHARDS=1 LIMIT=1. FALLBACK=1: layers without a solution try
# optipim_run.FALLBACK (finished, solved logs are kept).
set -euo pipefail
LEVEL=${LEVEL:?bank or subarray}; NUM_PUS=${NUM_PUS:?}; SHARDS=${SHARDS:-64}; LIMIT=${LIMIT:-0}
GA=${GA:-$(cd "$(dirname "$0")/../.." && pwd)}
OUT=${OUT:-$GA/Results_rev1/optipim}
mkdir -p "$OUT/logs"
sbatch --job-name=optipim-${MODE:-optipim}-$LEVEL --qos=rewetz-b --account=rewetz \
  --array=0-$((SHARDS-1)) --cpus-per-task=${CPUS:-4} --mem=16gb --time=${TIME:-12:00:00} \
  --output="$OUT/logs/%x-%A_%a.out" --wrap "
module load gurobi/11.0.1
cd $GA
python3 -m Genetic_Algorithm.baselines.optipim_run --level $LEVEL --num-pus $NUM_PUS \
  --mode ${MODE:-optipim} ${FALLBACK:+--fallback} --shard \$SLURM_ARRAY_TASK_ID/$SHARDS --limit $LIMIT --out $OUT"
