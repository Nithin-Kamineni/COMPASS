# ESO / COMPASS

Code and paper for **COMPASS** (ACM TODAES 2026, under major revision).
Reviewer comments and a per-comment tracker: **[REVIEWER_COMMENTS.md](REVIEWER_COMMENTS.md)**.

```
ESO/
├── MILP-Scheduling/      Logic-level MIP scheduler for in-memory arithmetic (adders, multipliers, ISCAS/RevLib netlists)
├── GA-Mapping/           Algorithm-level GA mapper: DNN layers -> PIM subarrays (was Mapping-Approch/)
├── Overleaf/             The paper (own git repo: Nithin-Kamineni/ACM-TODAES-2026-COMPASS)
├── REVIEWER_COMMENTS.md  Editor letter + R1/R2/R3 comments, verbatim, with tracker
└── HipergatorCommands.txt  HiPerGator / Singularity / CPLEX notes
```

## 1. MILP-Scheduling

| Path | What |
|---|---|
| `code/main.py` | Entry point (`--adder N --logic MAGIC\|MAJORITY --targetM -1 --timeconstant T`) |
| `code/OptimisationIterations.py`, `parsers.py`, `config.py` | MIP model, netlist parser, defaults |
| `MILP9.py` | Older single-file MILP script (reads `data/`) |
| `data/` | Netlists: `MAGIC-NOR/` (adders 1–32 bit), `MAJORITY-NOT/` (adders, mul8/mul16), `MAGIC-NOR_iscas85/`, `MAGIC-NOR_revlib*/` |
| `test/` | `adder_stats.py` + `run_analysis.sh` (netlist statistics) |
| `test.sh` | SLURM array job: one adder width per task, CPLEX in Singularity |
| `logs/`, `cplex.log`, `tmp/` | Run output (git-ignored) |

Run from inside the folder (`main.py` reads `data/...` relative to the working directory, and logs go to `logs/`):

```bash
cd /blue/rewetz/vkamineni/Projects/ESO/MILP-Scheduling
# edit LOGIC / ADDERS_LST / --array in test.sh, then
sbatch test.sh
```

## 2. GA-Mapping

| Path | What |
|---|---|
| `Genetic_Algorithm/` | Python package (`python -m Genetic_Algorithm ...`): `cli.py`, `ga_optimizer.py`, `milp_analytical.py`, `mlir_parser.py`, ... |
| `Genetic_Algorithm/Ablasian_Studies/` | Ablation, scalability, Pareto, other-framework comparison scripts |
| `Genetic_Algorithm/Simulation/` | Per-model simulation runs + `Result/` |
| `Genetic_Algorithm/Lifetime/` | Write-lifetime analysis |
| `Genetic_Algorithm/Mapping_Results_*`, `Results_*` | Mapping results (MAGIC / SIMDRAM / MAJORITY) |
| `data_config/` | `dram.json` (architecture), `knobs.json` |
| `nn_models/` | Single-layer Linalg MLIR per model |
| `test.sh` | SLURM array job: one model (and layer range) per task |

```bash
cd /blue/rewetz/vkamineni/Projects/ESO/GA-Mapping
# edit MODELS / INDICES / --array in test.sh, then
sbatch test.sh            # output -> logs-maj/
```

## 3. Overleaf

`Overleaf/` is a separate git clone of the paper and is git-ignored by this repo. Commit and push paper changes from inside that folder:

```bash
cd Overleaf && git pull && ... && git push
```
