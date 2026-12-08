#!/bin/bash
# P7 factorial (tools/factorial.py): per scheduler, the imported baselines re-scored with its
# reserved rows (default hardware only), our GA archives (238 tasks: 119 shapes x 2 substrates,
# 6 processes; skipped for ESO at the default hardware, which reuses archives_p3b_ga1024), then
# the baselines (100 tasks, 8 processes; budget = our evaluations under that scheduler, D22).
# Hardware: export ESO_ARCH=<dram.json of the picked configuration> before running (unset = default).
# usage (from GA-Mapping/): bash tools/submit_factorial.sh [ESO CONE MAPSIM]
set -e
mkdir -p results_rev1/logs
scheds=("$@"); [ ${#scheds[@]} -eq 0 ] && scheds=(ESO CONE MAPSIM)
arch="${ESO_ARCH:-$PWD/data_config/dram.json}"
hw=default; [ "$arch" != "$PWD/data_config/dram.json" ] && hw=$(basename "$(dirname "$arch")")
for s in "${scheds[@]}"; do
  dep=""
  if [ "$hw" = default ]; then
    sbatch --parsable --qos=rewetz-b --job-name="fx_imp_$s" --cpus-per-task=2 --mem=16gb --time=03:00:00 \
      --output=results_rev1/logs/factorial.%x.%j.out --export=ALL,ESO_ARCH="$arch" \
      --wrap "ml python/3.10; python3 -u tools/rescore_imports.py import --set scheduler='\"$s\"' --out-dir results_rev1/factorial/$hw/$s/imports" >/dev/null
  fi
  if ! { [ "$s" = ESO ] && [ "$hw" = default ]; }; then
    j1=$(sbatch --parsable --qos=rewetz-b --job-name="fx_ours_$s" --array=0-237 --cpus-per-task=6 --mem=8gb --time=02:00:00 \
         --output=results_rev1/logs/factorial.%x.%A_%a.out --export=ALL,ESO_ARCH="$arch" \
         --wrap "ml python/3.10; python3 -u tools/factorial.py ours --sched $s --task \${SLURM_ARRAY_TASK_ID}/238 --procs 6")
    dep="--dependency=afterok:$j1"
  fi
  j2=$(sbatch --parsable --qos=rewetz-b --job-name="fx_base_$s" --array=0-99 --cpus-per-task=8 --mem=24gb --time=08:00:00 $dep \
       --output=results_rev1/logs/factorial.%x.%A_%a.out --export=ALL,ESO_ARCH="$arch" \
       --wrap "ml python/3.10; python3 -u tools/factorial.py base --sched $s --task \${SLURM_ARRAY_TASK_ID}/100 --procs 8")
  echo "$hw $s: ours ${j1:-reused}, base $j2"
  j1=""
done
