#!/bin/bash
#SBATCH --qos=rewetz-b
#SBATCH --output=results_rev1/logs/hw_sweep.%x.%A_%a.out
# One step of the P7 hardware sweep (tools/hw_sweep.py) for one configuration.
# usage (from GA-Mapping/, ESO_ARCH exported by tools/submit_hw_sweep.sh):
#   sbatch [--array=0-N] tools/hw_sweep_task.sh <ours|base|report> <cfg> <procs>
ml python/3.10
step=$1; cfg=$2; procs=$3
if [ -n "$SLURM_ARRAY_TASK_ID" ]; then task="${SLURM_ARRAY_TASK_ID}/$((SLURM_ARRAY_TASK_MAX + 1))"; else task="0/1"; fi
echo "[$(date +%T)] $step $cfg task $task on $(hostname), ESO_ARCH=$ESO_ARCH" >&2
python3 -u tools/hw_sweep.py "$step" --cfg "$cfg" --task "$task" --procs "$procs"
echo "[$(date +%T)] done" >&2
