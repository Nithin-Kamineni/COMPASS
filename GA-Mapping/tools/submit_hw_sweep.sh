#!/bin/bash
# P7 hardware sweep: for each non-default configuration, our GA archives (114 tasks: 57 unique
# shapes of ResNet-50 + EfficientNet-B0 x 2 substrates, 6 processes each) -> CIMWise + PIM-DL
# (40 tasks, 8 processes; CIMWise's budget = our evaluations on that configuration, D22) ->
# report (cell.json). The default configuration reuses existing results: report only.
# usage (from GA-Mapping/): python3 tools/hw_sweep.py make && bash tools/submit_hw_sweep.sh [cfg ...]
set -e
mkdir -p results_rev1/logs
cfgs=("$@")
if [ ${#cfgs[@]} -eq 0 ]; then
  for ch in 4 8 16; do for r in 256 512; do for b in on off; do cfgs+=("ch${ch}_r${r}_buf${b}"); done; done; done
fi
for c in "${cfgs[@]}"; do
  if [ "$c" = "ch8_r256_bufon" ]; then
    arch="$PWD/data_config/dram.json"
    sbatch --parsable --job-name="sw_rep_$c" --cpus-per-task=2 --mem=16gb --time=03:00:00 \
      --export=ALL,ESO_ARCH="$arch" tools/hw_sweep_task.sh report "$c" 2
    continue
  fi
  arch="$PWD/results_rev1/sweep/$c/dram.json"
  [ -f "$arch" ] || { echo "missing $arch (run: python3 tools/hw_sweep.py make)"; exit 1; }
  j1=$(sbatch --parsable --job-name="sw_ours_$c" --array=0-113 --cpus-per-task=6 --mem=8gb --time=01:30:00 \
       --export=ALL,ESO_ARCH="$arch" tools/hw_sweep_task.sh ours "$c" 6)
  j2=$(sbatch --parsable --job-name="sw_base_$c" --array=0-39 --cpus-per-task=8 --mem=24gb --time=03:00:00 \
       --dependency=afterok:$j1 --export=ALL,ESO_ARCH="$arch" tools/hw_sweep_task.sh base "$c" 8)
  j3=$(sbatch --parsable --job-name="sw_rep_$c" --cpus-per-task=2 --mem=16gb --time=03:00:00 \
       --dependency=afterok:$j2 --export=ALL,ESO_ARCH="$arch" tools/hw_sweep_task.sh report "$c" 2)
  echo "$c: ours $j1, base $j2, report $j3"
done
