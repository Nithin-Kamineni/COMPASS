#!/bin/bash
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=24
#SBATCH --mem=16gb
#SBATCH --partition=hpg-default
#SBATCH --time=36:00:00
#SBATCH --array=0-1
#SBATCH --output=logs/%x.%A_%a.out

date;hostname;pwd

module load singularity

CPEX_BIN="/blue/rewetz/vkamineni/cplex_local/cplex/bin/x86-64_linux/cplex"

if [ ! -x "${CPEX_BIN}" ]; then
  echo "ERROR: CPLEX binary not found at ${CPEX_BIN}"
  exit 1
fi
echo "Using CPLEX binary: ${CPEX_BIN}"

CPLEX_BIND_ROOT="$(dirname "$(dirname "$(dirname "${CPEX_BIN}")")")"   # -> /apps/cplex/12.9
SIF="/blue/rewetz/vkamineni/containers/RECC_MIP_v15.sif"
Execute_File="/home/vkamineni/Projects/RECC/code/test_1_Implementation.py"
# Execute_File="/home/vkamineni/Projects/RECC/code/excecution/ortools-test.py"
# Execute_File="/home/vkamineni/Projects/RECC/code/test2.py"

TIME_CONSTANT=4
# LOGIC="MAGIC"
LOGIC="MAJORITY"

# ADDERS_LST=("1" "2" "3" "4" "5" "6" "7" "8" "9" "10" "11" "12" "13" "14" "15" "16")
# ADDERS_LST=("32" "31" "30" "29" "28" "27" "26" "25" "24" "23" "22" "21" "20" "19" "18" "17")
ADDERS_LST=("32" "25")
ADDER="${ADDERS_LST[$SLURM_ARRAY_TASK_ID]}"

singularity exec \
  --bind /blue/rewetz/vkamineni/cplex_local:/cplex \
  --env CPEX_BIN="${CPEX_BIN}" \
  /blue/rewetz/vkamineni/containers/milpimage4.sif \
  python3 /blue/rewetz/vkamineni/Projects/ESO/MILP-Scheduling/code/main.py \
  --adder ${ADDER} --logic ${LOGIC} --targetM -1 --timeconstant ${TIME_CONSTANT}