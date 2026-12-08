# Session C4 summary (P7/P8, 2026-12-08)

Scope set by the user (plan DC4-1..5): sweep first, one factor at a time; no factorial for now
(every baseline uses our MIP's 16 reserved rows); no MIP re-runs; endurance argued in the text
(load balancing), not computed; only runs that give insight.

## Hardware sweep (`results_rev1/sweep/sweep.md`, tool `tools/hw_sweep.py`)

ResNet-50 + EfficientNet-B0, seed 0; ours (GA re-run per configuration) vs the best of TriCIM and
PIM-DL (the lowest-energy baselines at the default). Gain = best baseline energy / ours,
geomean over 2 models x 2 substrates.

| Configuration (one factor changed) | 8 GiB gain | 2 GiB gain |
|---|---|---|
| **Default: 8 channels, 256 rows, input buffer on (kept, user decision)** | 1.21 | 1.21 |
| 4 channels (no published HBM/PIM device, dram.sources.md H2) | 1.21 | 1.21 |
| 16 channels (HBM3) | 1.21 | 1.21 |
| 512 rows per PE | 1.23 | 1.24 |
| Input buffer off | 1.39 | 1.41 |

Channels change only bandwidth, so only latency moves (latency ratios in `sweep.md`); energy gains
are identical. Use the table as the sensitivity table (R2.1).

## GA ablation, R2.6 (`results_rev1/ga_ablation.md`)

Population 512 / 1024 / 2048 (k = 3) and tournament k = 2 / 3 / 5 (population 1024), 32 bench
layers x 2 substrates: median gap 0.00% everywhere, mean 0.02-0.07%, 99-100% of runs within 1%
of the best known. The default (1024, k = 3) has the smallest worst run (+2.89%, others +7.95%).
The GA is insensitive to both settings in this range.

## Pipelining check, D14 (`results_rev1/pipelining_check.md`)

Giving the per-layer baselines our reload overlap (next layer's weights written into banks the
current layer does not use, D19) hides 0-32% of their latency; energy unchanged. Example ResNet-50
MAGIC 8 GiB: GAMMA 1.36 -> 1.01x our latency, Timeloop 1.40 -> 1.05x, CIMWise 1.62 -> 1.10x;
ARES (0.72x) and MEDEA (0.96x) cannot overlap (their layers use the whole chip).

## Imported baselines with our MIP's reserved rows (DC4-3/DC4-4, `results_rev1/baselines_vs_ours.md`)

OptiPIM, ASIC/CoSA, HEUR re-imported with 16 of 256 rows reserved per subarray (before: 256 data
rows). Ratios move by at most ~0.06 (e.g. OptiPIM ResNet-50 MAGIC energy 1.76 -> 1.81x ours);
no conclusion changes.

## Available, not run (user decision)

`tools/factorial.py` + `tools/submit_factorial.sh`: mapper x scheduler (ESO / CONE / MAPSIM reserved
rows; MAPSIM = 67 SIM-DRAM, 83 MAGIC from c6288, `experiment.json`).
