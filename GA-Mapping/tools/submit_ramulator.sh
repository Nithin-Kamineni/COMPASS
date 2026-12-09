#!/bin/bash
# Session C5 Ramulator check: one array task per shard of the pool (tools/ramulator_check.py).
#   bash tools/submit_ramulator.sh results_rev1/ramulator/pool.json 40
set -euo pipefail
POOL=${1:?pool.json}; N=${2:-40}
cd "$(dirname "$0")/.."
mkdir -p logs/ramulator
sbatch --qos=${C5_QOS:-rewetz} -A rewetz -c 1 --mem=12G -t 03:00:00 -J c5ram --array=0-$((N - 1)) \
  -o logs/ramulator/%A_%a.out --wrap "ml python/3.10 gcc/12.2.0; export TMPDIR=\${SLURM_TMPDIR:-/tmp}; \
  echo \"[\$(date +%T)] start shard \$SLURM_ARRAY_TASK_ID/$N\" >&2; \
  python3 -u tools/ramulator_check.py --pool $POOL --shard \$SLURM_ARRAY_TASK_ID/$N; \
  echo \"[\$(date +%T)] done\" >&2"
