#!/bin/bash
#
# Re-plot the COMPASS-vs-baselines comparison from the already-computed CSV
# (pareto_comparison_<model>.csv) — purely a replot, no GA, runs in seconds,
# so no SLURM resource block is needed. Run with: bash plot_comparison.sh

# ============================================================
# Configuration — edit before running
# ============================================================
MODEL="efficientnet_b0"   # "resnet50" or "efficientnet_b0"
XLIM_RIGHT=2e12            # truncate the energy axis here
YLIM_TOP=3e7               # truncate the latency axis here
PIMDL_MAX_ENERGY=1e12      # drop PIM-DL points above this energy, plotting only (ignored if HIDE_PIMDL=true)
HIDE_PIMDL=true            # set true to remove PIM-DL entirely from the graph
# ============================================================

PYTHON="/apps/python/3.10/bin/python3"
REPO="/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping"
SCRIPT="${REPO}/Genetic_Algorithm/Ablasian_Studies/plot_clean_comparison.py"

ARGS=(
  --model "${MODEL}"
  --xlim-right "${XLIM_RIGHT}"
  --ylim-top "${YLIM_TOP}"
  --pimdl-max-energy "${PIMDL_MAX_ENERGY}"
)

if [ "${HIDE_PIMDL}" = true ]; then
  ARGS+=(--hide-pimdl)
fi

"${PYTHON}" "${SCRIPT}" "${ARGS[@]}"
