#!/bin/bash
# Session Y (6.2): after the Fig. 10 / Table A1 arrays, rebuild the data tables and the preview figures.
#   sbatch --dependency=afterany:<mip array>:<iscas array> tools/y_sched_report.sbatch
#SBATCH --job-name=Y_sched_report
#SBATCH --account=rewetz
#SBATCH --qos=rewetz
#SBATCH --cpus-per-task=2
#SBATCH --mem=16gb
#SBATCH --time=01:00:00
#SBATCH --output=logs_rev1/%x.%j.out
set -euo pipefail
log() { echo "[$(date '+%F %T')] $*" >&2; }
HERE=/blue/rewetz/vkamineni/Projects/ESO_D/MILP-Scheduling; cd "$HERE"
PREV=/blue/rewetz/vkamineni/Projects/ESO/docs/phaseY_figure_preview
log "fig9 data"; .venv/bin/python -u tools/y_fig9_data.py
log "fig10 / table A1 / table 8 data (checker on every schedule)"; .venv/bin/python -u tools/y_sched_tables.py
log "figures"; module load python/3.11
(cd "$PREV/mock_src" && python -u real_sched.py)
# Fig. 10 is frozen (user 2026-12-09): copy Fig. 9 only
for f in fig09_sched_A; do
  cp "$PREV/mock_src/out/$f.png" "$PREV/img/$f.png.tmp" && mv "$PREV/img/$f.png.tmp" "$PREV/img/$f.png"
done
log "done"
