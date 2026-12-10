#!/bin/bash
# Y-O1 (Table A1): task 1..3 = exact search (15 min) on c499, c1908, c2670; task 4 = MAPSIM on all 5 circuits.
#   cd MILP-Scheduling && sbatch --array=1-4 tools/y_iscas.sbatch
#SBATCH --job-name=Y_iscas
#SBATCH --account=rewetz
#SBATCH --qos=rewetz-b
#SBATCH --cpus-per-task=4
#SBATCH --mem=32gb
#SBATCH --time=01:00:00
#SBATCH --output=logs_rev1/%x.%A_%a.out
set -euo pipefail
log() { echo "[$(date '+%F %T')] $*" >&2; }
HERE=/blue/rewetz/vkamineni/Projects/ESO_D/MILP-Scheduling; cd "$HERE"
LIMIT=${LIMIT:-900}; OUT=${OUT:-Results_rev1/mip/iscas}
mkdir -p "$OUT"
C=(c499 c1908 c2670)
T=${SLURM_ARRAY_TASK_ID:-4}
log "task $T on $(hostname), git $(git rev-parse --short HEAD)"
if [ "$T" -le 3 ]; then
  N=${C[$((T-1))]}
  .venv/bin/python -u tools/iscas_exact.py "$N" --time-limit "$LIMIT" --out "$OUT/exact_${N}.json"
else
  module load python/3.11
  BIN=/blue/rewetz/vkamineni/Projects/ESO/Baselines/MAPSIM/build/src/MAPSIM
  # run_mapsim.py takes the substrate from the folder name (session C4 did the same for c6288)
  mkdir -p "$OUT/netlists/MAGIC-NOR"; NL=""
  for c in c432 c499 c1908 c2670 c6288; do python -u tools/y_drop_undefined_outputs.py data/MAGIC-NOR_iscas85/$c.txt "$OUT/netlists/MAGIC-NOR/$c.txt"; NL="$NL $OUT/netlists/MAGIC-NOR/$c.txt"; done
  python -u tools/run_mapsim.py --bin "$BIN" --out "$OUT/mapsim_raw.csv" --vdir "$OUT/verilog" \
    --logdir "$OUT/mapsim_logs" --jobs "${SLURM_CPUS_PER_TASK:-1}" --kinds single $NL
fi
log "done"
