#!/bin/bash
#SBATCH --job-name=optipim-build
#SBATCH --qos=rewetz-b
#SBATCH --account=rewetz
#SBATCH --cpus-per-task=32
#SBATCH --mem=120gb
#SBATCH --time=08:00:00
#SBATCH --output=/blue/rewetz/vkamineni/Projects/ESO_B/Baselines/logs/optipim-build-%j.out
# Route A of P5: build OptiPIM (GPL-3.0, kept as a separate tool, never copied
# into our package) with its pinned LLVM/MLIR commit, then run its own test.
# The clone lives outside git control at ESO/Baselines/OptiPIM (git-ignored).
set -euo pipefail
OPTIPIM_DIR=${OPTIPIM_DIR:-/blue/rewetz/vkamineni/Projects/ESO/Baselines/OptiPIM}
LLVM_SHA=39048b69b85e530b9b8a4226d9043a0bd340fe8a   # pinned in OptiPIM's Makefile
cd "$OPTIPIM_DIR"
module load cmake/3.30.5 python/3.11 gurobi/11.0.1   # 12.0.2 module ships no C/C++ headers or libgurobi_c++.a; the paper used Gurobi 11.0.3
echo "GUROBI_HOME=${GUROBI_HOME:-unset}"; which cmake python3 gcc g++; g++ --version | head -1

# Python env (their requirements + ninja, which HiPerGator has no module for)
if [ ! -x optipim_env/bin/python ]; then
  python3 -m venv optipim_env
  optipim_env/bin/pip install -q -r requirements.txt ninja
fi
export PATH="$OPTIPIM_DIR/optipim_env/bin:$PATH"
which ninja

# LLVM at the pinned commit (shallow fetch of that one commit)
if [ ! -d llvm-project/.git ]; then
  mkdir -p llvm-project && cd llvm-project
  git init -q && git remote add origin https://github.com/llvm/llvm-project.git
  git fetch -q --depth 1 origin "$LLVM_SHA" && git checkout -q FETCH_HEAD
  cd ..
fi
# -o: system gcc instead of clang/lld (OptiPIM's own CMake forces /usr/bin/g++)
bash build_llvm.sh -o -t "$SLURM_CPUS_PER_TASK"
test -f llvm-project/build/lib/cmake/mlir/MLIRConfig.cmake

export MAKEFLAGS="-j$SLURM_CPUS_PER_TASK"
[ -x build/bin/pim-opt ] || rm -rf build   # a failed configure leaves a CMakeCache that blocks re-configuring
bash build_optipim.sh
test -x build/bin/pim-opt
ls -la simulator/build/ramulator2 || echo "WARN: simulator not built"

# Their sample test
mkdir -p Debug Result
bash test.sh
ls -la Result
echo BUILD_AND_TEST_OK
