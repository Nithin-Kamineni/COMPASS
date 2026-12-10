#!/bin/bash
# One P8b scheduler run per array task: line N (1-based = task id) of the runs file.
#   cd MILP-Scheduling && sbatch --array=1-K tools/mip_runs.sbatch RUNS_FILE   (logs_rev1/ is relative to the submit dir)
# A line is: NAME<TAB>legacy|new<TAB>arguments. Re-submitting resumes "new" runs
# from their checkpoint JSON (DD-4); every log line is time stamped.
#SBATCH --account=rewetz
#SBATCH --qos=rewetz
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24gb
#SBATCH --time=30:00:00
#SBATCH --signal=B:TERM@300
#SBATCH --output=logs_rev1/%x.%A_%a.out
set -euo pipefail
HERE=/blue/rewetz/vkamineni/Projects/ESO_D/MILP-Scheduling
RUNS=${1:?runs file}
LINE=$(sed -n "${SLURM_ARRAY_TASK_ID}p" "$RUNS")
NAME=$(cut -f1 <<<"$LINE"); KIND=$(cut -f2 <<<"$LINE"); ARGS=$(cut -f3 <<<"$LINE")
echo "[$(date '+%F %T')] task ${SLURM_ARRAY_TASK_ID} ${NAME} ${KIND} ${ARGS} on $(hostname), ${SLURM_CPUS_PER_TASK} cpus, git $(git -C $HERE rev-parse --short HEAD)" >&2
cd "$HERE"
mkdir -p ${OUTDIR:-Results_rev1/mip/runs}
if [ "$KIND" = legacy ]; then
  module load singularity
  exec singularity exec --bind /blue/rewetz/vkamineni/cplex_local:/cplex \
    /blue/rewetz/vkamineni/containers/milpimage4.sif \
    python3 -u tools/legacy_run.py $ARGS --out ${OUTDIR:-Results_rev1/mip/runs}/${NAME}.json
else
  exec .venv/bin/python -u code/schedule.py $ARGS --threads ${SLURM_CPUS_PER_TASK} --out ${OUTDIR:-Results_rev1/mip/runs}/${NAME}.json
fi
