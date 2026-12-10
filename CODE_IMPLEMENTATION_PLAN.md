# COMPASS Revision — Code Implementation Plan (2–3 days)

> **Read the diagram and the table under "How to run".** That is all you need to run this. The rest of the file is the detailed task list each session follows.
> Background: [REVISION_CHANGES_PLAN.md](REVISION_CHANGES_PLAN.md) §6 and [REVIEWER_RESPONSE_PLAN.md](REVIEWER_RESPONSE_PLAN.md). The MIP scheduler stays as it is, apart from a small correctness check (P8).

## How to run (sessions, at most 3 at a time)

```
   DONE ─────────────────────────── NEXT (baselines, 2026-12-08) ─────────────────────────────── THEN ─────────── LATER
   ┌───────────────────────┐        ┌──────────────────────────────┐   ┌─────────────────────────────┐
   │ A, A2  GA + model     │──┐     │ C  "Baseline harness" P6a    │──►│ C2 "GA-family baselines"    │──┐
   │ B      baseline       │  ├────►│  re-score, MAGIC copy cost,  │   │  P6b GAMMA, ARES, MEDEA     │  │   ┌──────────────────┐   ┌──────────────┐
   │        sources        │──┘     │  harness, Random, Timeloop,  │   └─────────────────────────────┘  ├──►│ C4 "Runs" P7, P8 │──►│ Z  "Paper"   │
   └───────────────────────┘        │  12-layer PILOT  ◄── YOU look│   ┌─────────────────────────────┐  │   │  full runs,      │   │  P9→P10→P11  │
                                    └──────────────────────────────┘──►│ C3 "Other baselines"        │──┤   │  hardware sweep  │   └──────────────┘
                                                                       │  P6c CIMWise SA, TriCIM,    │  │   └────────┬─────────┘
                                                                       │  PIM-DL, HEUR gap           │  │            ▼
                                                                       └─────────────────────────────┘  │   YOU pick the hardware config
                                    ┌──────────────────────────────┐                                    │
                                    │ S  "Scheduler baseline" P6d  │────────────────────────────────────┘
                                    │  MAPSIM build + converter    │  (independent of the GA code: start now)
                                    └──────────────────────────────┘
```

| # | Session | Type this in a new Claude session (in `ESO/`) | Start | Your action | Status |
|---|---|---|---|---|---|
| 1 | **A — GA + model** (P1 → P2 → P3) | `Run session A of CODE_IMPLEMENTATION_PLAN.md` | **now** | read the P3 finding and Decision A-7 | ✅ |
| 1 | **B — Baseline sources** (P4 + P5) | `Run session B of CODE_IMPLEMENTATION_PLAN.md` | **now**, alongside A | none | ✅ |
| 1b | **A2 — Weight-stationary passes** (P3b, option B, D20) | the prompt in `prompts/session_A2_option_B.md` | **now** (A and B are ✅) | approve its plan before it codes | ✅ |
| 2 | **C — Baseline harness** (P6a: prerequisites, re-score, MAGIC copy cost D24, shared harness, Random, Timeloop, 12-layer pilot) | `Run session C of CODE_IMPLEMENTATION_PLAN.md` | **now** (A, A2, B are ✅; A2 merged 2026-12-08) | read the pilot gap table (P6a-9) | ✅ merged into `main` 2026-12-08 (re-score with operand-level copies running) |
| 2 | **S — Scheduler baseline** (P6d: MAPSIM) | `Run session S of CODE_IMPLEMENTATION_PLAN.md` | **now**, alongside C (touches only `MILP-Scheduling/` and `Baselines/MAPSIM/`) | none | ✅ (merged into `rev1` 2026-12-08, `7c19c9d`) |
| 2b | **C2 — GA-family baselines** (P6b: GAMMA, ARES, MEDEA) | `Run session C2 of CODE_IMPLEMENTATION_PLAN.md` | when P6a is ✅ (harness merged into `rev1`) | read its pilot rows | ✅ merged into `main` 2026-12-08; pilot (ResNet-50 + EfficientNet-B0, seed 0) in `GA-Mapping/results_rev1/published/gap.md`; gate D26: latency only (ARES everywhere, all methods on ResNet-50 at 2 GiB) |
| 2b | **C3 — Other baselines** (P6c: CIMWise SA, TriCIM allocator, PIM-DL, HEUR gap) | `Run session C3 of CODE_IMPLEMENTATION_PLAN.md` | when P6a is ✅, alongside C2 | read its pilot rows | ✅ merged into `main` 2026-12-08 (`033151b`); gate D26 cases accepted by you (latency only) |
| 2c | **C4 — Runs** (P7 → P8) | `Run session C4 of CODE_IMPLEMENTATION_PLAN.md` | when C2, C3 and S are ✅ | pick the hardware config from its sweep table | ✅ merged into `main` 2026-12-08: default hardware kept (your pick), factorial not run (DC4-4); results `GA-Mapping/results_rev1/SUMMARY.md` |
| 2c | **C5 — Ramulator 2 check** (P7b: our model vs. cycle-level simulation, energy / latency / EDP) | `Run session C5 of CODE_IMPLEMENTATION_PLAN.md` | **now** (C2 ✅; alongside C4) | look at the random-pool results (DC5-5) before the rest runs | ✅ merged into `main` 2026-12-08 (`5a7b643`); SIM-DRAM only (DC5-1); pool of 160 mappings: energy R² 0.997, median 0.4 %; latency R² 0.998, median 7.6 % (`GA-Mapping/results_rev1/ramulator/check.md`); new cost-model knobs `weight_load_banks`, `input_copy_time` (DC5-7) |
| 2d | **D — MIP scheduler** (P8b: R3.1, R2.5, R3.7; 16-bit adder first) | `Run session D of CODE_IMPLEMENTATION_PLAN.md` | **now** (touches only `MILP-Scheduling/`, alongside C4/C5) | answer DD-1 … DD-4; look at the 16-bit adder results before other netlists run | 🔄 running (2026-12-08): DD-1…4 answered; worktree `../ESO_D`, branch `rev1-D` |
| 2e | **Y — Results runs** (every result and ablation the paper still needs, ours and baselines) | `Run session Y of CODE_IMPLEMENTATION_PLAN.md` | after C4, C5 and D; **list planned 2026-12-08** (Phase Y: figures per section, runs Y-S/Y-M, style) | DY-1 (factorial) after the preview: https://claude.ai/artifact/P2quWwSDKFZw6ZMmueNF3H | ⬜ |
| 3 | **X — Release** (P9r: anonymized code artifact, R2.9) | `Run session X of CODE_IMPLEMENTATION_PLAN.md` | when Y is ✅ (results final), alongside Z | give the anonymous GitHub repo link (DX-1) | ⬜ |
| 3 | **Z — Paper** (P10 → P11) | `Run session Z of CODE_IMPLEMENTATION_PLAN.md` | when Y is ✅ | don't edit on overleaf.com while Z runs; review the text diff | ⬜ |
| — | **Resume** any session that stopped or ran out of context | the same line again | anytime | none | — |

The snapshot commit is **already done** (tag `pre-rev1`, branch `rev1`, 2026-12-07). **Since 2026-12-08 everything is merged into `main`** (rev1, rev1-A, -A2, -B, -C, -S; pushed to GitHub): new sessions (C2, C3, C4, C5, D, Y, Z) branch from `main` and merge back into `main` (read `rev1` as `main` in the rules below). Cluster jobs up to 600 CPU-h are pre-approved (D11), so sessions submit them without asking.

> **⚠ Re-score before any comparison (2026-12-07).** `rev1` now charges compute energy per column: SIM-DRAM 3.15 pJ and MAGIC 1.97 pJ per 16-bit add, multiply = 16 adds, `E_data` = 3.97 pJ/bit (accepted by the user; sources in `GA-Mapping/data_config/dram.sources.md` §9). Every result scored before merge `9e30647` used the old energies and is stale: session B's `GA-Mapping/Results_rev1/optipim*/` and `optipim_heur/` files (OptiPIM, ASIC, HEUR), and session A's `results_rev1/archives/` + `fit_report.md` (replaced by `archives_v2/` + `fit_report_v2.md`). Sessions B and C re-score all baseline mappings with the current `cost_model` before P6/P7 use them, and every result file records the git hash it was scored with.

### Rules every session follows (correctness is not traded for speed)
1. **Own worktree, branch and commits:** A and B run at the same time, so they must not share a checkout. Each session works in its own git worktree, `git worktree add ../ESO_<X> -b rev1-<X> rev1` (a hyphen, not a slash: git refuses `rev1/<X>` because branch `rev1` exists) (or re-enters it if it exists), commits after every ticked task, and merges into `rev1` only when its tests pass. Ticks and table entries go into **this file in the main checkout** (`/blue/rewetz/vkamineni/Projects/ESO/CODE_IMPLEMENTATION_PLAN.md`), so progress is visible to every session.
2. **Evidence for every change:** each GA or model change is measured with `bench/ga_bench.py` (or a unit test) and written into the phase's Before → After table. A change that makes results worse is reverted, not kept.
3. **Tests before runs:** unit tests for the cost model, reuse function, knapsack and baseline converters; a one-layer smoke job (numbers checked by hand) before any sbatch array.
4. **Reviewer coverage:** at the end, the session fills in the "Closed by" column of the coverage table below, naming the evidence (file, test or table) for each comment it addresses. Anything it could not close is listed as open, never silently dropped.
5. **Independent check:** before marking ✅, the session runs a code review of its own diff (a review subagent given the code, not the session's conclusions) and fixes the real findings.
6. **No silent method changes:** anything that changes what the paper claims (an objective, a constraint, an assumption) is written into "Decisions" or flagged in the session's summary.
7. **Heavy reading goes to subagents**, so the main session keeps its context for the implementation.
8. **Nothing heavy on the login node:** anything over a few CPU-minutes (benchmarks, GA runs, LLVM build) goes through `sbatch` or `srun` on `rewetz-b`.
10. **One run per kernel shape (user rule, 2026-12-08):** every per-layer run (our GA, a baseline, a re-score) is done once per exact shape (kernel, bounds, stride, dilation, depthwise, operand kind) × substrate × hardware × seed; every layer of every model with that shape reuses it. The cache key includes a fingerprint of the code and knobs the result depends on (code without comments/docstrings, settings, cost model, hardware, budget, seed), so a method change re-runs instead of reusing stale results (`baselines/published.py` `fingerprint`/`cached`). First runs go on a small model subset while methods may still change.
9. **Hardware must be realistic:** every hardware feature or parameter (capacity, geometry, channels, bandwidth, buffer, in-DRAM copy, write cost, pipelined reload) must exist in a real device or a published design (HBM2E/HBM-PIM, SIMDRAM, RowClone/LISA, ISAAC/PUMA ReRAM tiles). Each one is written into `GA-Mapping/data_config/dram.sources.md` with its citation and value. No invented features. Values stay inside the published ranges, including in the hardware sweep.

### What each session does
| Session | Phases and outputs |
|---|---|
| **A** | **P1:** cost-model bug fixes (input reuse, PE cap, float energies, depthwise/transposed conv), single `cost_model.py`, `bench/ga_bench.py`, Before numbers. **P2:** GA upgrades F1–F14 (including your factor-move mutation), each measured. **P3:** weights in memory (sum of subarrays, knapsack allocator, layer groups + pipelined reload for ours), input buffer, channel contention, BERT attention operands, 2 GiB vs. 8 GiB fit report |
| **B** | **P4:** arXiv papers into `Baseline-Papers/` plus the local prompt for the paywalled ones. **P5:** OptiPIM built on HiPerGator (Route A), or its ILP re-implemented in Python (Route B); its mappings exported and converted to our genome |
| **C** | **P6a:** merge `rev1-B`'s last commit, re-score OptiPIM/ASIC/HEUR through `method_archive` + allocator, MAGIC copy cost (D24), OptiPIM energy-objective check (D23), delete the re-weighted objectives, shared harness (`baselines/search_common.py`, `fit_report.py --method`), Random, Timeloop mapper, 12-layer pilot runner and the pilot gap table |
| **S** | **P6d:** MAPSIM (TCAD'26) built on HiPerGator, converter from our netlists to its Verilog, runs on every scheduler netlist, comparison table against our MIP and CONE |
| **C2** | **P6b:** GAMMA, ARES (relabels R1.5's `pimdl` citation), MEDEA, each in its own `baselines/<name>.py` on the harness; pilot rows |
| **C3** | **P6c:** CIMWise nested simulated annealing, TriCIM allocator (on our archives), PIM-DL (PACT'21), `heur.py` for the 107 layers without traces; pilot rows |
| **C4** | **P7:** factorial (mapper × scheduler × substrate × seeds), hardware sweep, GA population/k ablation, NSGA-II fronts, pipelining check, `Results_rev1/SUMMARY.md`. **P8:** ReRAM endurance, MIP checker, 16-bit Table 1 re-runs, k/m rule |
| **C5** | **P7b:** OptiPIM's Ramulator 2 PIM extension set to our hardware, converter from our genomes to its traces, weight-write commands, command-counter energy; sampled layer mappings of ours and the C2/C3 baselines; analytical vs. simulated latency, energy and EDP (refreshed Fig. 12) |
| **D** | **P8b:** MIP scheduler (R3.1 formulation + checker + proof, R2.5 k/m rule, R3.7 Table 2/3 + Fig. 11 re-runs), 16-bit adder first |
| **Y** | All remaining result and ablation runs for the paper (list from you), each with its figure/table script + PROVENANCE.md rows (P9) |
| **X** | **P9r:** release cleanup and the anonymized artifact (R2.9) |
| **Z** | (P9 moved: figure scripts → Y, release → X) **P10:** `main.tex` edits (REVISION_CHANGES_PLAN §3) + new name. **P11:** `rebuttal.tex` responses, latexdiff, build check |

---

## Decisions

### Decided (2026-12-07)
| # | Decision | Answer |
|---|---|---|
| D1 | Snapshot commit + tag `pre-rev1` | Yes |
| D2 | Hardware | **8 GiB default:** 8 channels × 32 banks × 4096 subarrays × 256×256 (1,048,576 subarrays, HBM2E-like). **Switch to 2 GiB** (1024 subarrays per bank) **if every model fits** (session A checks). Raw 16-bit weights are at most 0.30 GiB per model, so 2 GiB will probably fit unless layout replication is high. |
| D3 | Sharing the chip between layers | Each subarray belongs to one layer |
| D4 | Model doesn't fit | Split it into layer groups; weight reloads are paid in energy, with the same rule for every method |
| D4b | **Our method:** the next group's weights load into other subarrays while the current group computes (ping-pong / pipelined), so reloads are off the critical path. Baselines reload sequentially, as published | Yes (session A) |
| D5 | One-time weight-load energy | Reported separately |
| D6 | Extra memory level | One input buffer per bank/tile only |
| D7–D11 | Gurobi module; OptiPIM's repo for its baselines; you fetch paywalled PDFs; endurance report-only; ≤600 CPU-h | As recommended |
| P5 | OptiPIM | Whichever is easier: build theirs, or re-implement in Python |

### Decided (2026-12-07, continued) — no decisions are open
| # | Decision | Answer |
|---|---|---|
| D12 | BERT QKᵀ / A·V | Both operands charged as inputs every inference (all methods) |
| D13 | Pipelined reload group size | The allocator chooses the split |
| D14 | Pipelining for baselines | No (as published); C reports a "baselines with pipelining" column as a check |
| D15 | INT16 accuracy | Cite published results + the bit-exactness argument |
| D16 | Table 1 / Fig. 11 | Re-run the 16-bit configurations only; drop the 32-bit multiplication row |
| D17 | New name | **PIMWeave** ✅ approved 2026-12-07 (still do a quick Google Scholar check) |
| D19 | SIM-DRAM PE size | **256×256 for both**, as in the paper. A 256×256 PE is one DRAM **mat** (a tile of a subarray with its own local sense amplifiers). The realism condition is that all mats sharing a subarray row execute the same row command in **lockstep**. This holds when one layer computes at a time with the same row layout in every PE, which is our execution model. Consequence: a pipelined weight reload may only write into banks that are not computing, never into a mat of a subarray that is computing. Stated in the paper and enforced in P3 |
| D18 | Ramulator Fig. 12 | Keep it, with a sentence that it validates the compute + I/O terms |
| D20 | Weight copies / capacity (2026-12-07) | **Option B adopted:** weight-stationary passes, a searched pass count T per layer on N, P, Q (L3), whole-model knapsack. Reasoning, estimates and knobs: `docs/weight_passes_plan.html` (= artifact https://claude.ai/artifact/X8VXTMjCfNv4Byd7gbXUui); write-up material: `paper.md`. Implemented in Phase P3b (session A2). Every baseline gets the same pass loop and allocator |
| D21 | Allocator rule with passes (2026-12-08) | **Least model latency among the choices within 0.1% of the minimum energy** (`energy_tolerance` in `experiment.json`; 0 = strict). Reason: passes lower the energy of BERT's attention GEMMs slightly (stationary activation stored T times fewer, D12), so the strict minimum took T up to 128 there and bought 0.1% energy with 6.3× (MAGIC) / 5.6× (SIM-DRAM) option A's latency |

### Decided (2026-12-08) — baselines
| # | Decision | Answer |
|---|---|---|
| D22 | Search budget for search-based baselines | **Equal to ours:** the same number of distinct evaluations (`Fitness.evals`) as our GA used for the same (shape, substrate, PE budget), read from our archive file's `evals`. Published budgets (e.g. GAMMA's 10K samples) are not used |
| D23 | Objective of each baseline | **Energy whenever the method has a mechanism to optimize it** (its objective can be set to energy, or its own cost model includes energy). Only methods with no energy mechanism keep their published objective: ARES (latency-only fitness), CoSA/ASIC (utilization + traffic, no energy model), HEUR (a rule). OptiPIM: session C checks its code for an energy objective; if one exists it is re-run with it (bank level, ~3 CPU-h), else it stays latency. MEDEA returns its (energy, latency, PEs) Pareto set and the shared allocator picks from it, as for ours. **Rule (2026-12-08):** every baseline whose objective can be set uses the same objective as ours (today energy; an EDP row of ours needs EDP runs of these too); no table mixes objectives. Fixed-objective baselines: OptiPIM and ARES optimize **latency**, ASIC/CoSA utilization + traffic, HEUR none; every table has an Objective column |
| D24 | MAGIC copy cost between crossbars (B-3; only the imported bank-level baselines copy, our mappings never do) | **Replace the 0.0238 pJ/bit lower bound with the full tile-buffer copy path, derived only from published values:** source row → tile bus → eDRAM buffer write → eDRAM read → tile bus → destination cell write = 2 × 0.0152 (ISAAC bus 7 mW / 1.2 GHz / 384 bit) + 2 × 0.0674 (ISAAC eDRAM 20.7 mW / 1.2 GHz / 256 bit, `dram.sources.md` M7) + 0.0238 (SET, M4) ≈ **0.189 pJ/bit** (8× the lower bound). The sensing of the source row is not published and is left out. Latency: two bus crossings at 460.8 bit/ns per tile (W7) + 2.2 ns row write (W8). Session C first spends ≤ 30 min looking for a published per-bit ReRAM inter-crossbar copy energy; if one exists and is larger, it uses that instead. This is a user decision (2026-12-08: "use the value favorable to us"); it raises the cost of the baselines that spread columns over several crossbars |
| D25 | Baseline set (2026-12-08) | Mapping: OptiPIM, ASIC/CoSA, HEUR, PIM-DL (PACT'21), Random, Timeloop mapper, GAMMA, ARES, MEDEA, CIMWise. Allocator: TriCIM. Scheduler: MAPSIM (MASIM dropped: Windows-only, no license, superseded by MAPSIM). Sessions C, C2, C3, S, C4 split the work (see "How to run") |
| D27 | Baselines as published (2026-12-08, overrides D20's "every baseline gets the same pass loop and allocator") | **No allocator and no passes for baselines.** Each layer runs with the baseline's own mapping and loads its weights before the layer, every inference; model total = sum over layers. Converted bank-level columns pay inter-subarray copies counted per operation (rows 0-255 = subarray 0). Tool `GA-Mapping/tools/compare_baselines.py` → `results_rev1/baselines_vs_ours.md`. OptiPIM and ASIC now cover all 457 layers (depthwise as a one-input-channel conv; fallback storage/PU settings when OptiPIM's ILP gives up) |
| D26 | Pilot gate | Before any full array, every new baseline runs the 12 bench layers × both substrates × 5 seeds at the equal budget. The gap table (baseline ÷ ours, energy and latency after `method_archive` + allocator) goes into P6a-9. **If any baseline beats ours** on any layer or model, the session **stops and reports** the cases to you, with the reason (which term wins). It does not change our method or weaken the baseline |

### Session A: review (rule 5)
An independent review subagent read the diff `pre-rev1..rev1-A`, brute-forced the knapsack (3,000 cases) and the group DP (~7,400 cases) and found them exact. Fixed: the bench's baseline variants now spell out every operator flag (the measured numbers were produced before the defaults changed, so they stand); reload time and "reload MB" count only the bits on the host link (unique bits with the buffer), and copies written into arrays are reported separately; attention GEMMs no longer count as reloads; `merge_results.py` merges in execution order per seed; `--input-buffer on/off` runs no longer overwrite the default run; `--no-arch` now fails with a message. Kept on purpose: MAGIC copies pay the cited ReRAM write energy (0.0238 pJ/bit); a pipelined step whose two groups cannot use disjoint banks runs sequentially instead of being forbidden (VGG16 layers alone need > half the chip).

### Session A: modelling choices made in code (flagged under rule 6; 2026-12-07)
| # | Choice | Why / source | Affects |
|---|---|---|---|
| A-1 | `E_data` = 3.98 pJ/bit is the whole HBM2 access (activation + on-die movement + I/O), so no separate activation or array-write energy is added for DRAM | O'Connor MICRO'17 Sec. 1 (3.97), Table 3 | energy |
| A-2 | Input buffer (D6): a unique input bit pays `E_data − E_local` once (host → bank buffer), each copy pays `E_local` = 1.62 pJ/bit (bank-internal movement 1.51 + activation 0.111, O'Connor Table 3). Without replication this equals `E_data`. Outputs (all partial sums) go to the host at `E_data`; the host finishes cross-column/cross-PE reductions (unchanged from the paper) | D6 | energy, `inputBuffer` in dram.json |
| A-3 | Compute concurrency for latency: SIM-DRAM computes one 1 KB row (32 PEs) per bank at a time (SIMDRAM: one subarray per bank, no SALP) → 8 × 32 × 32 = 8192 PEs per wave; MAGIC crossbars all run concurrently (ISAAC/PUMA). Pre-rev1 assumed every PE in parallel | rule 9; the source search found no design with 4096 concurrent PEs per bank | latency only |
| A-4 | Channel bandwidth 409.6 bit/ns (HBM2E 51.2 GB/s per channel); I/O spread over `min(8, N_PE)` channels | Micron HBM2E brief; D2 "HBM2E-like" | latency only |
| A-5 | Transposed conv (U-Net, k = s = 2) is modelled in its exact polyphase form (a 1×1 conv with 4K outputs on the low-resolution input): same MACs and weights as the transposed conv, no MACs on inserted zeros. The plan's "conv over the zero-inserted input" would charge 4× the MACs | standard sub-pixel equivalence | U-Net (4 layers added) |
| A-6 | BERT layer list: the OptiPIM export had only the Q projection and the wrong A·V shape. K and V projections added; A·V = (12×128×128)·(12×128×64) | BERT-base | BERT energy, weights 85.5M |
| A-7 | **Not changed, needs your decision:** `E_mul`/`E_add` (3013.34/188.33 MAGIC, 3920.896/184.94 SIM-DRAM) and `L_mul`/`L_add` (48411/2187 ns) are kept. The SIM-DRAM energies = SIMDRAM Table 5 command counts × 1.4336 (unit/source of 1.4336 not found); MAGIC energies could not be reproduced (talati2016logic is paywalled); latencies are OptiPIM's preset (7n²+1 and 5n+1 commands × 27 cycles), which disagrees with SIMDRAM's counts (11n²−5n−1, 8n+1) used for the energies. Details: `GA-Mapping/data_config/dram.sources.md` §5–7 | | all energies |
| A-8 | F14 (loop-order genes for GEMM): not added. The loop order acts only through the input-reuse term f(P,R,Q,S); GEMM has no such term, so the genes would be inert. Depthwise layers use the conv path and already have their order genes | Appendix A | — |

### Session B: review (rule 5) and findings (2026-12-07)
An independent review subagent was given the code, not the session's conclusions. It found 1 bug and 8 minor issues, all fixed in `0887d06`. The bug: the bank → subarray column height used coefficients recomputed after the split. The minor issues: missing layers were dropped silently, resume ignored changed settings, timeout output was lost, "infeasible" was mislabelled, negative exponents were not parsed, the mode was not recorded, one docstring was wrong, and test order was wrong. Tests: `GA-Mapping/tests/test_import_optipim.py`, 15 pass (mutation-checked: a wrong comb order and a wrong intra formula each fail a test). Branch `rev1-B` is merged into `rev1` (latest `0460254`).

| # | Finding / choice (flagged under rule 6) | Where | Affects |
|---|---|---|---|
| B-1 | **Two different papers are called "PIM-DL" (resolved 2026-12-07).** OptiPIM's "PIMDL" baseline (its ref. [65]) is Zhou et al., PACT'21 (bib `pimdlGA`). You uploaded it, and `Baseline-Papers/PIM-DL-PACT21/GUIDE.md` is written. Its GA (3000 generations; swap mutation; position crossover; population size and rates not stated) only places layers onto memory blocks and optimizes execution time. Per-layer layouts come from two dynamic programs (§IV-A/B). So OptiPIM's per-operator GA with a 1-hour cap is OptiPIM's adaptation, and P6's PIM-DL must say which of the two it follows. `Baseline-Papers/PIM-DL/` holds the other paper, Li et al., ASPLOS'24 (an exhaustive search, no GA). Separately, `main.tex` L751 describes the ASPLOS'24 Algorithm 1 but cites `\cite{pimdl}`, which is ARES in `references.bib` (session Z) | PIM-DL-PACT21/, PIM-DL/, ARES/ GUIDE.md | P6 PIM-DL baseline, P10 citations |
| B-2 | **OptiPIM runs at bank level, as in its paper.** At subarray level its code fails or misbehaves: (a) 46 layers end without an optimum, 41 of them "infeasible" because of its own variable bounds (IIS = channel/bandwidth chain); (b) it hard-codes 16 PUs per channel, so it spreads each layer over about 1M subarrays. Bank-level mappings are converted by the rule in `Baseline-Papers/OptiPIM/GUIDE.md` ("Bank → subarray"). Subarray-level results are kept as a check | `Results_rev1/optipim/SUMMARY.md` | P6 OptiPIM column |
| B-3 | **Data movement between subarrays for the computation (bank-level conversion, rule 2; revised 2026-12-07 at your request).** A converted column taller than one subarray holds its most-used values in the compute subarray. Every use of any other value is a LISA row copy at its hop distance: [LISA] Table 1, 0.09/0.12/0.17 µJ and 148.5/196.5/260.5 ns per 8 KB row for 1/7/15 hops, now `substrates.majority.LISA_copy` in `dram.json`, `dram.sources.md` §8. Result on SIM-DRAM: copies are **59% of OptiPIM-bank's total energy** (per spread layer median 47%, range 18–78%), 59% for ASIC-bank and 90% for HEUR, and 11% / 18% / 47% of latency. The earlier "median 20%" counted each overflow row once; that count is kept only as `e_intra_once_lower_bound` and is 4.2× smaller. MAGIC has no published copy model: only the 0.0238 pJ/bit cell write is charged, as a lower bound (2% of energy), and its latency is not reported. Worked example: ResNet-50 conv12, in `Baseline-Papers/OptiPIM/GUIDE.md` and a unit test | dram.json, `Results_rev1/optipim/SUMMARY.md` | OptiPIM, ASIC, HEUR scores |
| B-4 | **OptiPIM settings** are as published (its `test.sh`) except `--storage-method 2`, which keeps outputs in the column too (SIMDRAM's rule and ours). OptiPIM keeps its own Gurobi 400 s limit; a run without a proven optimum is recorded as `no_optimal`. Built with Gurobi 11.0.1 (the 12.0.2 module has no C++ API; the paper used 11.0.3) | `optipim_run.py` | — |
| B-5 | **HEUR = OptiPIM's shipped heuristic traces** (`baseline_mappings/heuristic_{1,2}`), matched to our layers by shape: 350 of 457 layers. There are no traces for MobileNet-V2, EfficientNet-B0 or the U-Net transposed convolutions, so session C3's `heur.py` rule (P6c-4) covers those. These traces keep whole reductions in one column (v up to 1,230 subarrays) | `Results_rev1/optipim_heur/` | P6 HEUR |
| B-6 | **No PIM-DL results exist in OptiPIM's repo** (it has no `Fig_10` scripts). D8's "pre-searched PIM-DL results" is therefore empty, and P6 implements PIM-DL itself from `PIM-DL-PACT21/GUIDE.md` (B-1) | — | P6 |
| B-7 | **New citation for D19 (mats, lockstep), replacing SIMDRAM** (SIMDRAM has no mats and no subarray-level parallelism). Use O'Connor et al. MICRO'17 §2.2 (`o2017fine`): subarrays are built of 512×512 mats, and one activate drives the local wordline in every mat. Use Chatterjee et al. HPCA'17 §III (`chatterjee2017architecting`): "32 mats … called a subarray, is activated in unison". Use Vogelsang MICRO'10 §II, which gives mat edges of **256–512 cells**, so 256×256 lies within the range but at its low end; state it as our choice. Use MIMDRAM HPCA'24 §1 for the processing-using-DRAM context. Lockstep holds in **commodity** DRAM (FGDRAM, Subchannels and MIMDRAM add hardware to break it). Quotes were checked against the PDFs; a suggested sentence is in `Baseline-Papers/DRAM-Mats/CITATIONS.md`. Session D adds bib entries for Vogelsang and MIMDRAM | DRAM-Mats/ | P10 text for D19 |
| B-8 | OptiPIM cannot read depthwise convolutions (33 MobileNet-V2/EfficientNet-B0 layers): recorded as `unsupported`. The ASIC (COSA) mode at bank level has 103 layers with no feasible solution under COSA's split of the column into thirds | SUMMARY.md | P6 |

**D17 name check (2026-12-07).** Crossref titles, arXiv full text and GitHub repositories were searched for each candidate:

| Name | Crossref | arXiv | GitHub | Meaning |
|---|---|---|---|---|
| **PIMWeave** (chosen) | 0 | 0 | 0 | weaves logic-level scheduling and layout mapping together through the row budget |
| PIMLoom | 0 | 0 | 0 | same idea |
| ArraySmith | 0 | 0 | 0 | crafts subarray layouts |
| RowWeave | 0 | 0 | 2 repos | — |
| RowCraft | 0 | 0 | 14 repos | — |
| CAMPS / PRIMS / MILAN | taken | taken | — | rejected |

DBLP and Google Scholar block automated queries from the cluster, so do a 1-minute Google Scholar search for "PIMWeave" before it goes into the paper.

**About the Ramulator figure.** You're right: no reviewer asked about it. I flagged it only because its script and data aren't in the repo, and because P3 changes the cost model (input buffer, channel contention, reloads). After P3, Fig. 12 validates an older version of the model. Keeping it with one honest scoping sentence (D18a) is enough. Re-validating is optional. It would help against R2.1 ("idealistic model"), and it is cheap only if OptiPIM's simulator builds.

---

## Coverage: do these code phases answer the reviewer plans?

| Comment | Answered by | Code? | Gap / note | Closed by (evidence, filled in by sessions) |
|---|---|---|---|---|
| R1.1 name | P9/P10 | no | needs D17 | B (sources): `Baseline-Papers/COMPASS-R12/GUIDE.md` (what the other COMPASS does; the collision is name only). Rename: Z |
| R1.2, R1.6, R2.8 related work | P4 papers → P10 text | no | — | B (sources): "How it relates to our paper" in COMPASS-R12, MIREDO, Fast-OverlaPIM, PIMSYN GUIDEs; CoSA, OptiPIM, PIM-DL (B-1) GUIDEs. Text: Z (P10) |
| R1.3 GA not new | **P2** (factor-move, repair, measured table) | ✅ | — | A: P2 table (bench/ga_bench.py, 9,600+2,560 runs): constraint-directed factor-move repair (F3) cuts the worst run from +19.5% to +3.5%; free factor-move mutation (F2) helps only without repair. Open: paper text (D) A2: population sweep (1024 × 200, 2 restarts: 320/320 bench pairs at the best known; exhaustive check of 6 GEMM layers: GA finds the global optimum 12/12); niching knob F15 measured. |
| R1.4 rolling horizon | P10 text | no | — | |
| R1.5 citation | P10 | no | — | |
| R2.1 idealistic architecture | **P3** (channels, contention, placement) + P7 sensitivity | ✅ | — | A (partial): HBM2E geometry, cited parameters (`data_config/dram.sources.md`), channel-bounded I/O, realistic PE concurrency (Decision A-3), capacity enforced, D19 bank-disjoint reload. Sensitivity sweep: C (P7) A2: cited in-bank copy-write time for weight reloads (`dram.sources.md` §10); weight-stationary passes use only existing row commands (lockstep D19). C5: Ramulator 2 check on SIM-DRAM (`results_rev1/ramulator/check.md`): back-pressure, channel traffic, activation limits and address mapping simulated at published values, each < 1 % latency on the 160-mapping pool; analytical model got the input-copy time and the spread weight-load knobs (DC5-7). |
| R2.2 data-flow | P3 (pipelined reload, groups) + P10 text; P8 output reuse optional | ✅ | — | A (partial): weights resident + layer groups + pipelined reload (`allocator.py`, fit report). Output reuse between layers (P8): open A2: weight-stationary passes (L3 over N, P, Q; D20) give a temporal dataflow inside a layer: weights stay, inputs and outputs stream per pass (`GA-Mapping/results_rev1/p3b_tables.md`). |
| R2.3 MLIR flow | P10 text + figure | no | — | |
| R2.4 one memory level | **P3** input buffer + host level | ✅ | — | A: input buffer level (D6) in `cost_model._move_energy`, on by default; test `test_buffer_charges_unique_bits_on_host_link` |
| R2.5 k, m tuning | P8 minimal (rule + existing logs) | partial | MIP de-prioritized by you. The response will use the rule plus existing runs, not a full grid | |
| R2.6 population / k ablation | **P7** | ✅ | — | Open (C, P7). `bench/ga_bench.py` can run it (add variants) |
| R2.7 ISA / banks | P3 config + P10 table | ✅ | — | B (sources): `SIMDRAM/GUIDE.md` "Facts our revision needs" (bbop ISA Table 1, µOp format, control unit, op counts, bank/subarray organization, one bbop at a time) |
| R2.9 open source | P9 release cleanup | small | needs D5 (from REVISION plan): anonymous artifact | |
| R3.1 MIP | P10 equations + P8 verifier | small | — | |
| R3.2 capacity | **P1/P3** (enforced, 8 or 2 GiB) | ✅ | — | A: per-layer cap + whole-model knapsack (`allocator.py`, `tests/test_allocator.py`); fit report `results_rev1/fit_report.md`. Result: 8 GiB kept (2 GiB fails) A2 (P3b): with passes all 8 models fit at 8 GiB and at 2 GiB, every model within 0.1% of its per-layer energy optimum; the 5 that reloaded save 13–30% energy and 5.6–21.7 GB of ReRAM writes per inference (`p3b_tables.md`). |
| R3.3 energy model | **P1** cost model, **P3** weights-in-memory, **P6** shared scoring | ✅ | — | A (partial): one cost model (`cost_model.py`), E_data 3.98 everywhere, breakdown in every result JSON; baselines scored by it: C (P6) |
| R3.4 factorial | **P6 + P7** | ✅ | — | B (partial): OptiPIM, ASIC and HEUR mappings for every layer, scored by `cost_model` (`Results_rev1/optipim*`); factorial: C S (partial): scheduler baseline MAPSIM on all 66 netlists, `MILP-Scheduling/Results_rev1/mapsim.md`; its row needs enter the factorial in C4 |
| R3.5 operator coverage | **P1** depthwise/transposed, P3 attention (D12), P10 coverage table | ✅ | accuracy via D15 | A: depthwise (33 layers), transposed conv (4 U-Net layers), attention operands (D12), BERT K/V; tests `test_parsed_depthwise_and_transposed_layers`, `test_attention_operand_charged_per_inference`. Accuracy (D15): Z |
| R3.6 reproducibility | **P2** (stop rule, settings logged) + P7 (5 seeds) | ✅ | — | A (partial): seeds and all GA settings written into every result JSON (`ga`, `git`, `wall_seconds`); 10-seed spread in the P2 table; F9 stall rule available (`--stall-generations`). 5-seed runs: C |
| R3.7 Fig. 11 | P8 (D16) + P9 re-plot | partial | needs D16 | |
| R3.8 Pareto | **P2** NSGA-II + **P7** equal budget + all baselines | ✅ | — | A (partial): `run_nsga2` (F12). Fronts at equal budget: C (P7) A2: T trades crossbars and latency at equal energy; allocator objectives energy-then-latency (0.1% tolerance, D21), latency-then-energy, EDP, energy under a latency limit (`allocator.select`, brute-force tests). |

Not in the earlier plan and added now: weights-in-memory with the summed constraint (P3), pipelined reload (P3), BERT attention operands (D12), and the 8 GiB/2 GiB fit check (P3).

---

## Phase P1 — Snapshot, bug fixes, benchmark (session A) ✅

- [x] Snapshot commit `d64ccae`, tag `pre-rev1`, branch `rev1` (done 2026-12-07). Session A: worktree `../ESO_A`, branch `rev1-A`.
- [x] A1: fix input reuse to match Appendix A (divide by `gcd(cP·s, cR·d)`, pass stride/dilation). Unit test with s=d=1 innermost: P0+R0−1. (`milp_analytical.py:107-110`)
  - Done in `cost_model.tau` (`rev1-A`). Tests: appendix case, formula, upper bound vs. brute force, stride/dilation, all other counts unchanged vs. `pre-rev1` (`tests/test_cost_model.py`). Note: the appendix count is exact when one step divides the other, otherwise an upper bound (e.g. steps 2 and 3, P0=4, R0=3: formula 12, exact 11).
- [x] A4: float energies (`ga_optimizer.py:481-485`). A5: the 3.98 in `knobs.json` is the **per-bit transfer energy** `E_data` (confirmed 2026-12-07: HBM2 I/O ≈ 3.9 pJ/bit; cite an HBM2 energy source, e.g. O'Connor et al., "Fine-Grained DRAM", MICRO 2017, which is `o2017fine`, already in our references.bib; check that the number appears there). **Keep the value.** Move it into `dram.json` as `E_data_pJ_per_bit: 3.98` with its source in `dram.sources.md`, and use that one value in fitness, evaluation and every baseline. The bug is that some evaluation paths (e.g. `ablation_study.py`) default to 1.0 instead of 3.98, so they score a different energy than the GA optimizes.
  - Done: `io.E_data_pJ_per_bit = 3.98` in `dram.json`; [O'Connor MICRO'17 Sec. 1 prints 3.97 pJ/bit for the whole HBM2 access (activation + on-die movement + I/O)](GA-Mapping/data_config/dram.sources.md). `ablation_study.py` and `run_simulation.py` now score with `cost_model`.
- [x] A6: depthwise conv (`groups`; EfficientNet's 162M "params" fall to about 5M) and transposed conv (U-Net) in `mlir_parser.py` and the generators.
  - Done by `nn_models/rev1_fix_layers.py` (torch is not installed, so the layer files are rewritten instead of regenerated). Depthwise: 33 layers as `linalg.depthwise_conv_2d_nchw_chw`. U-Net: the 4 missing `ConvTranspose2d(k=2,s=2)` layers added in exact polyphase form. BERT: K and V projections added (were missing), A·V shape fixed. Parameter counts now: MobileNetV2 3.47M, EfficientNet-B0 4.61M, U-Net 7.76M, BERT 85.5M (encoder).
- [x] A7: delete the dead code in `mutate()` (L265-294).
- [x] `cost_model.py` is the only place energy and latency are computed, with a breakdown `e_in, e_out, e_intra, e_mul, e_red, e_filt_once`. Wire it into `pum_milp_objective(ALL)`, `ablation_study`, `run_simulation`, and the cli JSON.
- [x] Profile the cli: the benchmark script runs a layer in ~1.4 s but the cli takes ~45 s. Suspect: `upsert_ga_result_json` rewrites a 54k-line JSON after every layer. Write one result file per layer/shard instead, and merge at the end.
  - Measured (cProfile, pre-rev1, one layer, one mapper): 3.1 s GA, of which the dead code in `mutate()` was 46%; JSON upsert 0.35 s on a small file and grows with the file. ~45 s/layer = 5 mappers × (GA + rewrite of a 54k-line JSON). Now: `--results-dir` writes one JSON per layer (`tools/merge_results.py` merges); GA 0.2–0.3 s per layer-run.
- [x] Per-layer cap `N_PE ≤ chip subarrays` for every mapper (the whole-model sum comes in P3).
- [ ] `bench/ga_bench.py`: 32 fixed layers × 10 seeds × both substrates. Reports median/worst vs. best-known, best-of-5, % within 1%, evaluations, seconds. (Prototype: `/blue/rewetz/vkamineni/.claude_scratch/mutcmp/mut_compare4.py`)

| Metric (32 layers × 10 seeds) | Before (current code) | After P1 fixes |
|---|---|---|
| Median run vs. best-known | +6.0% (prototype, old model) | +1.83% (mean +5.77%) |
| Worst run | +55.6% | +45.3% |
| Best of 5 seeds | +2.7% | +3.18% |
| Runs within 1% | 40% | 47% |
| Seconds per layer-run | 1.4 s (script) / ~45 s (cli) | 0.46 s (bench) / ~0.5 s per mapper (cli) |

"After P1" = the pre-rev1 GA operators (variant A) on the fixed model, 32 layers × 2 substrates × 10 seeds = 640 runs, best-known = best of all 9,600 bench runs (incl. 500-generation reference). Before and After use different cost models, so they are not directly comparable. Data: `GA-Mapping/bench/out_p2/`, `python3 bench/ga_bench.py report bench/out_p2`.
- [x] `bench/ga_bench.py` done (both substrates, sbatch array `bench/submit.sh`).

## Phase P2 — GA improvements, measured one at a time (session A) ✅

Keep a change only if it helps (or is needed for correctness). Prototype numbers are from 2026-12-07 (old cost model).

| # | Change | Prototype result | After (real code) | Kept? |
|---|---|---|---|---|
| F1 | Immigration 0.8 → 0.1 | median +6.0 → +3.2% | C: mean +2.75%, worst +19.5%, best-of-5 +0.14%, 62% within 1%, 0.29 s | yes |
| F2 | **Factor-move mutation** (your idea: divide one or two levels, multiply another, e.g. (4,6,2)→(2,2,12)), as an *extra* operator at 30% | +3.2 → +2.8% | +F2: mean +2.52%, worst +12.8%; on top of F3+F4+F6+F10: no gain (mean +0.08 vs +0.07%) | no (flag `--factor-move`) |
| F3 | Repair: factor moves aimed at the violated constraint (rows → move L0 out; columns → L1; subarrays → L2) | not tested | +F3: mean **+0.08%**, worst **+3.5%**, 96% within 1%, 1.1 s | yes |
| F4 | Feasibility-seeded initial population | +3.2 → +1.8% | +F4: mean +1.53%, worst +19.5%, 76% within 1% | yes |
| F5 | Local search on the best individual (single + pairwise factor moves, ≤400 evaluations) | worst +36 → +15% | +F5: mean +3.12%, worst +13.9%; on top of the kept set: no gain | no (flag `--local-search`) |
| F6 | Annealed mutation 0.3 → 0.05 | +3.2 → +2.5% | +F6: mean +2.09%, worst +13.5% | yes |
| F7 | Fitness cache | speed | calls vs. distinct evaluations: elites and duplicates no longer re-evaluated (always on) | yes |
| F8 | Reuse results across layers of the same shape (430 → 115 unique) | 3.7× fewer runs | 457 layers → 119 unique shapes; used by `tools/fit_report.py` (one archive per shape) | yes |
| F9 | Stall stopping rule (`--stall-generations 15`) | speed, R3.6 | +F9: mean +3.57%, worst +41.8%, 0.17 s; on top of the kept set: mean +0.17%, 0.39 s | no (flag `--stall-generations`; speed option) |
| F10 | Graded penalty instead of a flat 1e18 | not tested | +F10: mean +2.02%, worst +13.1% | yes |
| F11 | Per-dimension uniform crossover | not tested | +F11: mean +2.12%, worst +22.1%; on top of the kept set: no gain | no (flag `--uniform-crossover`) |
| F12 | NSGA-II mode (energy, latency) | R3.8 | `run_nsga2` (constraint-dominated NSGA-II on energy, latency) | yes (for P7 fronts) |
| F13 | Return a per-layer **archive** of non-dominated (energy, subarrays) mappings | needed by P3 | `Fitness(archive=True)`: non-dominated (energy, energy+weight load, PEs) | yes (P3) |
| F14 | Loop-order genes for GEMM and depthwise | correctness | not added: loop order acts only through f(P,R,Q,S); GEMM has none (Decision A-8) | no |
| **All** | Combined defaults | median +1.6%, worst +10.6%, best-of-5 +0.03% | **F1+F3+F4+F6+F10: mean +0.07%, median 0.00%, worst +3.53%, best-of-5 +0.00%, 97% within 1%, 9.1k evals, 0.81 s** (500-generation reference R: mean +1.34%, worst +11.4%, 2.3 s) | default |

Measured with `bench/ga_bench.py` on the fixed model (640 runs per row; each F on top of C = F1; "kept set" = F1+F3+F4+F6+F10). The single remaining gap above 1.5% is one layer (EfficientNet `031`, 1×1 expand 112→672 at 14×14): every seed of the default GA stops at +2.9% (MAGIC) / +3.5% (SIM-DRAM). The defaults are in `GAConfig` and the cli. Constraint-directed factor moves (F3, the repair) carry most of the gain; the free factor-move mutation (F2) helps only without repair.

## Phase P3 — Weights-in-memory model (session A) ✅

Weights stay resident; only activations go in and outputs come out. Today each layer is mapped as if it owns the whole chip (no sum).

```
 per layer l:  GA (P2) ──► archive A_l = {(E_l, subarrays_l, latency_l, mapping)}
                                   │
 whole model:  pick one point per layer:  min Σ E_l   s.t.  Σ subarrays_l ≤ chip      (D3)
               (exact multiple-choice knapsack, PuLP + CPLEX/Gurobi, < 1 s)
                                   │ doesn't fit?
                                   ▼
               split into layer groups G1, G2, …  (D4)
                 energy  += reload of each group's weights       (all methods)
                 latency:  ours      = Σ max(compute(Gi), reload(Gi+1))   ← pipelined (D4b)
                           baselines = Σ (compute(Gi) + reload(Gi+1))     ← sequential
```
- [x] `GA/allocator.py`: archive → knapsack (DP fallback). Grouping that minimizes energy; for ours, the pipelined latency (D13).
- [x] Fit report: for each model and substrate, does it fit at **2 GiB** and at **8 GiB** without reloads? If all fit at 2 GiB, set 2 GiB as the default (D2).
- [x] Energy per inference = in + out + intra + compute (+ reloads). `e_filt_once` is reported separately (D5).
- [x] ReRAM caution: if a model needs weight reloads on MAGIC, every inference rewrites ReRAM cells (energy **and** wear). Report reload writes per inference next to the fit report; at 8 GiB this should be zero.
- [x] BERT attention (D12): QKᵀ and A·V charge both operands as inputs.
- [x] Input buffer (D6): host → bank/tile buffer = `unique_input_bits·E_host`; buffer → subarrays = `replicated_bits·E_local`.
- [x] Pipelined reload must be physically possible. Reloads use the same channels as activation I/O, so reload traffic **shares channel bandwidth** with inputs and outputs and is not free. ReRAM writes use published write latency and energy. Only banks (DRAM) or tiles (ReRAM) not computing at that moment can be written (D19).
- [x] Channel contention (R2.1): `numChannels=8, banksPerChannel=32, chBW` in `dram.json`; I/O time = bits/(nch·chBW) × serialization on a channel.
- [x] Tests: knapsack on a 3-layer toy equals brute force; the sum constraint holds; pipelined latency ≤ sequential.

| Metric (8 models × 2 substrates) | Before (per layer, max) | After (weights in memory, sum) |
|---|---|---|
| Models that fit at 2 GiB / 8 GiB | n/a | 2 GiB: 2 of 8 (MobileNetV2, EfficientNet-B0). 8 GiB: 4 of 8 (+ AlexNet). VGG16 and U-Net cannot run at 2 GiB at all: one layer alone needs 602,112 / 301,056 PEs (> 262,144) |
| Subarrays used / chip | | 8 GiB, resident models: AlexNet 30%, MobileNetV2 14%, EfficientNet-B0 18%. Others need 5–16 layer groups (8 GiB) |
| Energy per inference vs. P2 | | resident models +0.0%; with groups (8 GiB): VGG16 +28–30%, U-Net +28–31%, ResNet50 +48–52%, ResNet152 +45–49%, BERT +56–61% (reload = 13–38% of the energy) |
| Latency hidden by pipelined reload | n/a | 8 GiB: 0–2%. With the input buffer only the unique weight bits (51–277 MB/inf) cross the link, so reload link time is small next to compute; little is left to hide. The time to write the copies inside the banks is not modelled (no cited write-bandwidth figure; open) |

Source: `GA-Mapping/results_rev1/fit_report.md` (+ `.json`), from `tools/fit_report.py` (archives: 119 unique shapes × 2 substrates, GA at PE budgets chip/2^k, k = 0..8; `tools/submit_archives.sh`).

**Finding that affects D2 and the paper (please read).** Weights are not the limit; their *replicas* are. In this layout every column holds its own copy of the filter values it multiplies (bit-serial SIMD needs both operands in the same column), and each mapping lays a whole layer out at once (rows ≤ 240 allow at most 15 values per column, so N_PE × 256 × N_mult = MACs forces large N_PE). ResNet50's 51 MB of weights become ~5.8 GB of stored copies, VGG16's 277 MB become 8.6 GB. So: (1) **D2 stays at 8 GiB**; the 2 GiB switch condition ("every model fits") fails, and VGG16/U-Net cannot even run one layer at 2 GiB. (2) At 8 GiB, five of eight models reload weights every inference (energy +28–61% over the no-capacity per-layer optimum). (3) On MAGIC these reloads are ReRAM writes: 5.4–22 GB of copies written per inference (VGG16 8.6 GB, ResNet50 5.8 GB, BERT 21.7 GB), while only the unique 16–277 MB cross the host link, which matters for the P8 endurance report. The per-layer cost model itself is unchanged; this is what enforcing the capacity (R3.2) exposes. A mapping model with temporal reuse of PEs inside a layer would change this, but that is a method change and is not done. **Update 2026-12-07: adopted as option B (D20), implemented in Phase P3b.**
- Pipelined reload (D4b/D19): a step overlaps the next group's reload with compute only when both groups fit in disjoint banks; otherwise that step is sequential. Reloads use the same channels as activation I/O and never overlap it.

## Phase P3b — Weight-stationary passes, option B (session A2) ✅ (merged into `rev1` at `8e53423`, 2026-12-08; BERT under the 0.1% tolerance rule added afterwards in `30ff34f`: 1.82× / 1.54× option A's latency on MAGIC / SIM-DRAM, solver gap ≤ 0.65%)

Decided 2026-12-07 (D20). Design, equations, estimates and the knob list: `docs/weight_passes_plan.html` sections 3, 4, 6 and 10; write-up material: `paper.md`. Worktree `../ESO_A2`, branch `rev1-A2` from `rev1` (at `00708e1`, which already contains `rev1-A`). Rules 1–9 apply. Paths below are relative to `GA-Mapping/`; line numbers are on `rev1`.

- [x] First: write a detailed task plan into this section (files, functions, tests, runs, acceptance numbers) and get the user's approval before coding. *Approved 2026-12-07: passes allowed on attention GEMMs; unique inputs cross the host link once.*

### P3b task plan (A2-0 … A2-10)

**Which genome dimensions get L3.** Conv `[N,K,P,Q,C,R,S]`: N, P, Q (indices 0, 2, 3; the filter column uses K·C·R·S, `cost_model.py:195`). Depthwise uses the conv layout `[N,C,P,Q,1,R,S]`, so the same indices (index 1 is the channel, which the filter depends on). GEMM `[N,K=1,P,Q,R]`: K and P (indices 1, 2; the filter column uses R·Q·N, `cost_model.py:208`). K = 1 always, so in practice only P varies. N is not weight-free in a GEMM (the second operand differs per batch). `tools/passes_estimate.py` already uses these sets. One function, `cost_model.pass_dims(kernel)`, returns them and is the only place they are defined.

**Tuple layout.** A weight-free dimension's gene indexes a 4-tuple `(L2, L1, L0, L3)`. L3 is appended **last**, so every existing `t[0]`, `t[1]`, `t[2]` keeps its meaning. Other dimensions keep their triples. With passes off, or `max_T = 1`, the choice lists are **exactly today's lists in today's order**. Same seed therefore gives the same random draws, and option A is reproduced bit for bit, GA included.

#### A2-1 Cost model (`Genetic_Algorithm/cost_model.py`) ✅
- `layer_counts(...)` (:161) accepts 3- or 4-tuples. It computes `T = ∏ L3` over `pass_dims` and stores it in a new `LayerCounts.passes` field.
- `n_pe = ∏ L2` is unchanged, and so is everything per PE: `col_pe`, `n_mult`, `n_red`, `rows_needed`, `in_col`, `fil_col`, `out_col`, and `tau`/`alpha_level0`. The reason is that L3 is outermost, so the level-0 step of P and Q depends only on L2, L1 and L0, as today.
- Multiplied by T: `bits_in = T·reps·in_col·D` and `bits_out = T·reps·out_col·D` (:229-230).
- Not multiplied: `bits_filt = reps·fil_col·D` (the weight copies, so T times fewer) and the unique bit counts. The MAC identity becomes `n_mult·n_pe·col_pe·T == MACs`.
- `evaluate(...)` (:308):
  - `e_mul` and `e_red` get the factor T (:314-315).
  - `e_in` and `e_out` follow automatically from the bit counts.
  - `e_filt_once = move(bits_filt)` is T times smaller.
  - `t_compute = (n_mult·l_mul + n_red·l_add) · T · ceil(n_pe / concurrent_pes)` (:331-332).
  - `t_io` is unchanged: the same host bits, with `nch = min(num_channels, n_pe)` kept as today, so PEs live in at most `n_pe` channels.
  - Latency = `t_io + t_compute`, with no overlap between passes. That is conservative: lockstep (D19) and the shared input rows forbid writing pass i+1 while pass i computes.
  - The `Breakdown` gains `passes`.
- With T = 1 every expression evaluates the same operations in the same order as today. The `×T` is applied as `if T != 1`, so floating-point results are identical, not just close.
- **Tests** (`tests/test_passes.py`, new):
  1. **T = 1 bit for bit, all 457 layers × 2 substrates.** Genomes come from the committed `archives_v2` points plus 50 random genomes per layer. Every `LayerCounts` and `Breakdown` field must be `==` to the code at `rev1@00708e1`. The old code is loaded from `git show` into a temporary module, the same way `test_counts_vs_pre_rev1` loads `pre-rev1`. Marked `slow`; it runs on a compute node.
  2. **L2 → L3 move property.** Sample 12 layers per model, all 457 in the slow run. For every prime factor f of an L2 factor on a pass dimension, moving f to L3 must give:
     - unchanged integer `bits_in`, `bits_out` and unique bits;
     - unchanged `total` energy within a relative 1e-12, and each energy term likewise;
     - `n_pe` ÷ f, `bits_filt` and `e_filt_once` ÷ f, `passes` × f;
     - unchanged `rows_needed` and `col_pe`;
     - `t_compute` equal to T times the one-pass time × waves.
  3. **Brute-force trace check.** On 3 small conv layers and 2 GEMMs with T ∈ {2, 3, 4}, the existing trace builder (`genome_trace`) runs pass by pass and must count the same input, output and weight bits. This is the independent check that a pass does not add data movement (`paper.md` §6).
  4. **Hand-computed example.** ResNet50 layer 9: the energy-best mapping at T = 1 and T = 7 (Q split 7 × 8). Expected: 56,448 → 8,064 PEs, weight copies 3,136 → 448, and on SIM-DRAM the same compute time (7 waves vs 7 passes × 1 wave) (`paper.md` §3).
- **Mutation checks** (`tests/mutants_passes.py`). The script applies each deliberate bug to a temporary copy and runs `test_passes.py` against it. The run passes only if every mutant fails at least one test. Mutants:
  - (a) T missing in `bits_in`;
  - (b) T missing in `e_mul`;
  - (c) T applied to `bits_filt`;
  - (d) T missing in `t_compute`;
  - (e) L3 folded into `alpha_level0`;
  - (f) wrong pass dimensions for GEMM (N instead of K);
  - (g) T applied to the unique input bits.
  The result goes into the table below.

#### A2-2 Genome encoding, repair, initialisation (`divisors.py`, `ga_optimizer.py`) ✅
- `divisors.enumerate_quads(bound, max_T)` returns `[(L2,L1,L0,1) for today's triples]` followed by the tuples with L3 > 1 and L3 ≤ `max_T`. `ProblemSpec.__post_init__` (:101-108) uses it for `pass_dims` when `spec.passes` is on, and stores `max_T`. `triple_index` stays the inverse map.
- `decode_genome` / `spec_counts` pass the tuples through. `genome_trace`, `import_optipim.to_genome` (:259-267) and `bank_to_subarray` look up `t + (1,)` when the list holds 4-tuples.
- **Repair (F3, `:408-437`).** On a PE violation, the first move takes the smallest prime factor of an L2 factor on a pass dimension into L3, if `T·f ≤ max_T`. The move is energy-neutral, so it is preferred. Only if no such move exists does today's L2 → L1/L0 move run. Row and column repairs are unchanged. `_move_one` (:395) gets a 4th level index.
- `factor_move` (F2) and `local_search` (F5) iterate over the tuple's own levels (`range(len(t))`).
- Seeded initialisation (F4, :526) is unchanged. It inherits the new repair.
- **Final pick.** After the GA, `normalize_passes(spec, genome)` moves L3 factors back into L2 while the PE budget still holds. Of the best mapping's T-variants (all with the same energy), it therefore returns the one with the smallest latency. It is used for the cli result and for `run_nsga2`'s output.
- **F8 shape cache.** The key is unchanged: it describes the layer, and the pass setting is not part of the layer. Archive *directories* are per configuration: `results_rev1/archives_p3b/` holds passes on with unlimited T. Every archive file records the experiment knobs, and `load_archives` refuses a directory whose recorded knobs differ from the requested ones. Option A's archives are the existing `archives_v2`, re-evaluated with the current cost model when loaded. They stay valid because the T = 1 model is unchanged (test A2-1.1).
- **Tests** (`tests/test_encoding_passes.py`):
  - with passes off, the choice list equals `enumerate_triples` exactly;
  - every tuple's product equals its bound;
  - L3 > 1 appears only on pass dimensions, and `max_T` is respected;
  - the index round-trips;
  - repair resolves a PE violation by an L3 move without changing energy;
  - `normalize_passes` never increases latency and never breaks the budget;
  - with passes off, `run_ga` gives the same genome and fitness as `rev1@00708e1` on 4 bench layers × 3 seeds.
- **Benchmark.** `bench/ga_bench.py` gets a `passes` variant flag (variant `K:F3+F4+F6+F10+P` = defaults with passes on). Re-run on the cluster (`bench/submit.sh`, 640 runs per variant): A, the default, and default + P. Best-known for a layer is the minimum over both spaces. The larger space contains the smaller one, so the passes runs can only lower it.
  - Current table (`bench/out_v2`): default mean +0.18%, median 0.00%, worst +7.95%, best-of-5 +0.05%, 96% within 1%, 0.82 s.
  - **Acceptance:** the default with passes on has a mean ≤ +0.5%, worst ≤ +10%, ≥ 93% within 1%, and ≤ 2× the seconds per run.
  - If it misses, apply F2 or F5 (which exist as flags) on top and measure them. Any change is kept only by rule 2.

#### A2-3 Archive (`ga_optimizer.archive_point` :245, `archive_add` :264) ✅
- An archive point gains `passes`. Non-domination moves from (total, total + e_filt, n_pe) to **(energy, n_pe, latency)**, plus energy-with-reload for the fallback. Energy-with-reload is still kept as a field.
- **T-expansion.** `expand_passes(spec, genome, max_T)` takes each archived mapping and adds every variant made by moving L2 factors of pass dimensions into L3. Each variant is exactly evaluated with the cost model and has the same energy.
  - This makes each layer's archive cover the crossbar–latency trade-off densely. The GA would otherwise rarely produce these variants, since they have the same energy.
  - The same function gives every baseline its pass loop (A2-8).
- `tools/fit_report.py archive` uses the new archive. The PE budgets become `chip >> k` for k = 0..`budget_steps − 1`, where `budget_steps` is a knob with default 13 (down to 128 PEs, enough for 2 GiB). T-expansion is then applied before writing.

#### A2-4 Allocator (`Genetic_Algorithm/allocator.py`) ✅
- `Point` gains `passes` (and keeps `genome`).
- New `solve_model(layers, cap, objective, max_T, t_mode)`:
  - **`energy_then_latency` (default):** stage 1 is today's exact `mckp(key="energy")` → E\*. Stage 2 minimises Σ latency subject to Σ pe ≤ cap and Σ energy ≤ E\*·(1 + 1e-12). That is a two-constraint MCKP, solved by an exact DP when small, otherwise by PuLP/CBC with gap 0, like today's `_mckp_ilp`.
  - **`latency_then_energy`**: the mirror image.
  - **`edp`**: exact. It walks the Pareto front of (ΣE, ΣL) by ε-constraint (minimise ΣL subject to ΣE ≤ ε, lowering ε to just below the last ΣE) and takes the point with the smallest product.
  - **`energy_under_latency`**: minimum ΣE subject to ΣL ≤ a limit.
  - `max_T` filters points.
  - `t_mode="fixed"` reproduces the plan page's "fixed T": the smallest uniform T that fits, where each layer uses its best point whose T is the largest allowed value ≤ T.
- `plan_model` (:165) calls `solve_model` first. The layer-group fallback (`_plan_groups` :180) runs only when even the minimum-PE points do not fit. It is unchanged apart from taking the copy-write time (A2-6).
- **Tests** (`tests/test_allocator.py`, extended):
  - against brute force on 2,000 random toys (2–6 layers, 1–6 points each, with ties in energy), for every objective, for `max_T` and for the fixed-T mode;
  - DP and ILP agree;
  - stage 2 never raises energy above stage 1;
  - with passes off, `plan_model` returns today's plans on the `fit_report_v2` inputs (identical rows).

#### A2-5 Knobs: one place, recorded everywhere ✅
- New `data_config/experiment.json` plus a loader, `Genetic_Algorithm/config.py: load_experiment(path, overrides)`. It holds:
  - `capacity_GiB` (list; default `[8, 2]` for the fit report, with the headline 8);
  - `passes` (true);
  - `max_T` (null = no limit);
  - `t_mode` (`searched` | `fixed`);
  - `allocator_objective` (`energy_then_latency`);
  - `latency_limit_ns` (null);
  - `reserved_rows` per scheduler and substrate, moved from `cli.py:20-38`, with today's values;
  - `budget_steps`;
  - `reload_mode` (`pipelined`).
- Hardware and energy fields stay in `dram.json`. A capacity in GiB is turned into `pesPerBank = GiB·2³⁰·8 / (channels·banks·rows·cols)`, which must be an integer (otherwise an error). It gives 4096 for 8 GiB and 1024 for 2 GiB, as declared. `concurrentPEsPerBank` becomes `min(declared, pesPerBank)`, as `fit_report.py:125` does today.
- Hard-coded defaults are removed from `fit_report.py` (`ROW_BUDGET`, `BUDGET_STEPS`, the 2 GiB `replace`, `data_width=16`), `ga_bench.py` (`ROW_BUDGET`), `passes_estimate.py` and `cli.py`. They read the loader instead. The cli gets flags `--experiment`, `--passes on|off`, `--max-passes`, `--t-mode`, `--capacity-gib`, and each flag overrides one field.
- Every result JSON (cli layer entry, archives, fit report, bench) records:
  - `experiment` (the resolved knobs);
  - `hw` (the resolved `Hardware` fields, including overrides);
  - `sha256` of `dram.json` and `experiment.json`;
  - `git` (already present).
- **Test:** grep-style. No runner contains the literals 240, 1024, 4096 or `16` as data width outside `data_config/`. Resolved knobs written by each runner, read back, equal `experiment.json`.

#### A2-6 In-bank copy-write time (fallback path only) ✅
- Today a group swap is timed by the unique host-link bits only (`allocator.py:192, 210`). Writing the copies into the arrays is not timed.
- Add `t_array_write = max over banks of (array bits written into that bank) / (bank write rate)`, with the copies spread evenly over the receiving banks. The step becomes `t_io + max(t_compute, t_link + t_array_write)` (pipelined) or `latency + t_link + t_array_write` (sequential).
- The DRAM rate comes from a cited row-write or copy figure. Candidates:
  - RowClone (MICRO'13) FPM, about 90 ns per 8 KB row within a subarray;
  - LISA RBM (already cited in `dram.json`, 148.5 ns per 8 KB row at 1 hop);
  - for the first copy from the bank buffer, write bursts at the HBM2E per-bank column rate (JEDEC JESD235 / Micron HBM2E brief).
- ReRAM uses a published per-row write latency (ISAAC/PUMA/MAGIC sources).
- Each value goes into `dram.json` with a new `dram.sources.md` §10, giving the quote and the page. **If no source gives a usable number, I stop and ask you instead of choosing one** (rule 9).
- **Test:** a hand-computed two-group example; pipelined ≤ sequential still holds.

#### A2-7 Runs on HiPerGator (`rewetz-b`, sbatch/srun only) ✅ (BERT under the tolerance rule: 2-min solver cap, done)
*Results: `GA-Mapping/results_rev1/p3b_tables.md` (archives `archives_p3b_ga1024`: GA 1024 × 200, 2 restarts per budget, 238 shape × substrate archives in a 238-task array). Measured numbers are in `paper.md` §7 and the plan page §4 (artifact republished 2026-12-08), each with where it differs from the estimate. GA changes made during A2 at the user's request (2026-12-08): default population 1024, 200 generations, elite 40, restarts 2 (bench sweep: runs at the best known 611 → 635/640); niching knob F15 (off; passes niche helps 2 of 4 hard kernels); progress logs in every cluster job.*
1. **Smoke job** (`srun`, minutes): ResNet50 layer 9, both substrates, through the cli with passes on, plus `fit_report.py archive` for that one shape. I check the counts by hand against A2-1.4 and look at the recorded knobs.
2. **Tests** on a compute node: `pytest -q tests` plus the slow 457-layer test and the mutation script.
3. **Benchmark** (A2-2): about 3 × 640 runs, about 2 CPU-h.
4. **Archives** `archives_p3b`: 119 shapes × 2 substrates × 13 budgets, `tools/submit_archives.sh` (8 × 8 CPUs, ≤ 4 h, ≤ 256 CPU-h worst case; the earlier archives took far less).
5. **Fit report** at 8 and 2 GiB (`fit_report_p3b.md/.json`). Columns per model and substrate:
   - fits at 8 / 2 GiB;
   - crossbars / chip;
   - energy vs option A (`fit_report_v2`) and vs the per-layer optimum;
   - latency and EDP vs A;
   - fixed-T vs searched-T latency;
   - number of layers with T > 1, maximum T, ReRAM reload writes.
   Plus ablation rows: passes off (= A), `max_T` ∈ {2, 4, 8, 16}, `t_mode` fixed, and objectives `edp` and `latency_then_energy`.
6. **Expected,** from the plan page's estimates (not acceptance gates; a gap is reported, not tuned away):
   - 8 of 8 models resident at 8 GiB, and likely at 2 GiB;
   - energy 13–29% below A on ResNet50, ResNet152, U-Net, VGG16 and BERT;
   - unchanged (±0.5%) on AlexNet, MobileNetV2 and EfficientNet-B0;
   - the latency/EDP table of plan page §4.
   **Hard acceptance:** per model, energy of B ≤ energy of A + 0.5% (B contains A, so the only slack is GA noise). Searched-T latency ≤ fixed-T latency, which holds exactly by construction and is checked anyway.
7. **Write-up.** Replace the estimate tables in `paper.md` §7 (and the "estimate" wording in §3, §8, §9) and the plan page's §4 tables and Section 7 "real numbers" sentence in `docs/weight_passes_plan.html` with measured numbers. Each place that differs from the estimate says by how much. I also republish the artifact (X8VXTMjCfNv4Byd7gbXUui) from the updated copy, after reading the live version first.

#### A2-8 Hand-off to session C (written into P6 here; the code hook is in this phase) ✅
- **One function for every method.** `allocator.method_points(spec, genomes, max_T)`: each method's own mappings go through `expand_passes` → archive → `solve_model`, with the same knobs and the same allocator for every method (fairness rule, D20). Reload stays sequential for baselines (D14).
- **How each baseline's temporal loops map into L3:**
  - **OptiPIM** (bank and subarray): its time steps are L0 steps (column-size constraint, Sec. 5.4.3). They stay L0, and passes come only from `expand_passes` over its L2 factors of N/P/Q.
  - **HEUR** (HBM-PIM): its sequential tiles over output positions become L3. Its weight-parallel tiles stay L2.
  - **ASIC / CoSA:** its outer temporal loops over N/P/Q become L3. Temporal loops over K/C cannot be weight-stationary passes, so they stay spatial (L2), or run as groups if they do not fit. This is recorded per layer.
  - **PIM-DL (PACT'21):** output folding is inside the column (L0), and passes come from `expand_passes`.
  - **Random:** samples from the same 4-tuple space.
- `import_optipim.to_genome` already gets 4-tuple support in A2-2, with its 19 tests kept green.

#### A2-9 Independent review (rule 5) ✅
*Review subagent given the diff, not the conclusions. It found 2 bugs, both fixed (07940ff). First, `normalize_passes` could raise the energy of attention GEMMs by up to 41%: it now never accepts a worse objective. Second, `factor_move`/`local_search` raised a KeyError with `max_T`. Also fixed: a cli guard, the config error message, an EDP-walk guard, and notes on the fallback. Kept on purpose, now recorded: the layer-group fallback ignores `t_mode` and the objective (each layer takes its least energy + reload point, D4). With passes off, archives keep latency as a 4th key, so latency or PE choices among equal-energy ties may differ from `00708e1`; energies are identical (fit report A vs `fit_report_v2`: every energy ratio 1.000000). Mutation check extended to the GA and allocator: 11/11 caught.*
- A review subagent gets the diff `rev1..rev1-A2` and the test files, not this plan's conclusions. It re-runs the brute-force allocator checks and the mutation script. I fix the real findings and record the review under "Decisions" as for sessions A and B.

#### A2-10 Close-out ✅ (coverage rows filled; full suite 69 passed, ESO_SLOW 457-layer tests passed, mutants 11/11; `rev1` fast-forwarded to `rev1-A2` = `8e53423`)
- Tick the tasks, fill the tables, update the coverage rows (R2.1, R2.2, R3.2, R3.8), and add a D-row for each modelling choice.
- Merge `rev1-A2` → `rev1` with all tests passing. Set the session table row to ✅.

| Check | Acceptance | Result |
|---|---|---|
| T = 1 vs `rev1`, 457 layers × 2 substrates | all fields `==` | ✅ 47,128 genomes identical |
| L2 → L3 property, 457 layers | bits equal, energy rel ≤ 1e-12, PEs/copies ÷ f | ✅ 17,936 moves, energy exactly equal |
| Mutants (a)–(g) caught | 7 / 7 | ✅ 7 / 7 |
| Passes-off GA = `rev1` GA | identical genome and fitness | ✅ (4 layers × 2 substrates × 3 seeds; bench A/K/R rows identical to `out_v2`) |
| Allocator vs brute force | 2,000 / 2,000 toys | ✅ 4 objectives × 500 toys (DP; ILP on 25 each) + 500 max_T/fixed-T toys, all equal |
| Bench, default + passes | mean ≤ +0.5%, worst ≤ +10%, ≥ 93% within 1% | ✅ mean +0.19%, worst +7.95%, 96% within 1%, 1.26 s/run (without passes: +0.18%, +7.95%, 96%) |
| Fit report 8 / 2 GiB | B energy ≤ A + 0.5% per model; searched ≤ fixed latency | ✅ B energy ≤ A + 0.1% on every model (−30% to +0.1%); searched ≤ fixed latency on every deep model; on MobileNetV2/EfficientNet-B0 SIM-DRAM searched is 1–2% slower but within the 0.1% energy tolerance, while fixed T uses more energy |

**Two questions before I code** (rule 6: both change what the paper can say):
1. **Attention GEMMs (QKᵀ, A·V; D12).** Here the stationary operand is an activation, charged every inference (`e_act_operand`). With passes over P it is stored T times fewer, so passes lower the energy of these layers, while for weight layers the energy is unchanged. My plan is to allow it (it is physically the same mechanism) and say so in the paper: "energy is unchanged except on attention layers, where fewer copies of the stationary operand are written". The alternative is to disallow passes on attention GEMMs.
2. **Input buffer across passes.** With the bank buffer (D6), I keep "each unique input bit crosses the host link once" when P or Q is split across passes. The buffer still holds the halo rows shared by neighbouring passes. The copies into the arrays are already counted in `bits_in`. This matches `paper.md` §6. The alternative is to charge the halo between passes on the host link again, which is slightly more energy whenever P3 or Q3 > 1 and R or S > 1.

- [x] Cost model: L3 for N, P, Q (K, P for GEMM); T = N3·P3·Q3. T = 1 reproduces today's numbers exactly (unit test). Moving a factor from L2 to L3 keeps energy, divides crossbars and weight copies by it, multiplies passes by it (unit tests). *(A2-1)* *Done (`rev1-A2` 6948549): T = 1 identical in every field on all 457 layers × 2 substrates (47,128 genomes); L2 → L3 property on 17,936 moves (bits equal, energy equal exactly, PEs and copies ÷ f); brute-force loop nest shows each (PE, column) holds the same weights in every pass; ResNet50 layer 9: 56,448 → 8,064 PEs, 3,136 → 448 copies, same SIM-DRAM time; mutants 7/7 caught. **Change from the plan (rule 6):** L3 slices the L2 index of the T = 1 layout (L2·L3, L1, L0) instead of sitting outside the whole layout. With L3 outside, the input-reuse count of loop orders whose outer level is not L2 changes when a factor moves from L2 to L3, so "passes keep the energy" would be false for those orders. Physically: pass t runs crossbars t·L2 … (t+1)·L2−1 of the T = 1 layout on the same crossbars. Max T is a constraint (violation repaired by moving L3 back to L2).*
- [x] Encoding and GA: N, P, Q genes index 4-factor tuples; repair moves an L2 factor of N/P/Q into L3 on a crossbar-limit violation. Re-run `bench/ga_bench.py` in the larger space. *(A2-2, A2-3)*
- [x] Archive (energy, crossbars, latency) and allocator: minimise energy within the capacity, then latency at that energy; groups with pipelined reload stay as the fallback. *(A2-3, A2-4)*
- [x] Knobs (plan page §10): capacity (GiB), passes on/off, max T, fixed vs searched T, allocator objective, reserved rows, and the existing hardware/energy fields; one place holds them and every result file records them. *(A2-5)* *Done (d267953): `data_config/experiment.json` + `Genetic_Algorithm/config.py`; cli flags `--experiment --passes --max-passes --capacity-gib`, fit report `--set k=v`; every cli/archive/bench/fit-report JSON has `provenance` (knobs, resolved hw, sha256 of both files, git). `tests/test_config.py`.*
- [x] In-bank copy-write time for weight swaps (fallback path): model it with a cited write rate. *(A2-6)* *Done (d267953): `dram.sources.md` §10. SIM-DRAM: one 1 KB row per bank in 176 ns (HBM2 tRCD + 32 WRITEs at tCCD_L 4 ns + tWL + tBURST + tWR + tRP, O'Connor Table 2; 256 bit per WRITE, Micron HBM2E) = 46.5 bit/ns per bank; MAGIC: tile bus 384 bit at 1.2 GHz (ISAAC Table I) = 460.8 bit/ns per bank (crossbar row write 2 × 1.1 ns, FloatPIM, not binding). Banks write in parallel; reload time = link + copies / (banks × rate). No declared value changed (new keys `arrayWrite`).*
- [x] Re-run archives and the fit report at 8 and 2 GiB; replace the estimates in `paper.md` §7 and the plan page with measured numbers. *(A2-7)*
- [x] Hand-off to session C: baseline converters express each baseline's own temporal loops in L3; every method uses the same allocator. *(A2-8)* ✅ *(text in Phase P6)*
- [x] Independent code review of the diff (rule 5), then merge into `rev1`. *(A2-9, A2-10)*

## Phase P4 — Collect papers (session B) ✅

Same format as `Baseline-Papers/OptiPIM/`: `<Name>/<paper>.pdf`, `paper_text.txt` (`pdftotext`), `Figures/Figure_NN.png` (with captions), `GUIDE.md` (facts + plain-words cheat sheet).

**Session B can fetch from HiPerGator (arXiv works; ACM and IEEE are blocked):**
| Folder | Paper | arXiv |
|---|---|---|
| `CoSA/` | CoSA: Scheduling by Constrained Optimization for Spatial Accelerators (ISCA'21), ASIC baseline | 2105.01898 |
| `SIMDRAM/` | SIMDRAM (ASPLOS'21), R2.7 ISA | 2105.12839 |
| `COMPASS-R12/` | COMPASS (DATE'25), R1.1 | 2501.06780 |
| `MIREDO/` | MIREDO (ASP-DAC'26), R1.2 | 2510.26463 |
| `Fast-OverlaPIM/` | Fast-OverlaPIM (TCAD'25), R1.2 | 2407.00604 |
| `PIMSYN/` | PIMSYN (DATE'24), R1.2 | 2402.18114 |
| ✅ | OptiPIM, Cinnamon (CINM), OCC | already there |

**Received from you (2026-12-07), committed:** HBM-PIM, PIM-DL, ARES, MAGIC, SIMPLER, ComPASS-R13, MEDEA. CONE was skipped (not needed). Session B only checks that each folder's GUIDE.md has the facts the baselines need (HEUR from HBM-PIM, PIM-DL's search, ARES).

- [x] The 6 arXiv papers are fetched (titles checked against the arXiv API), each with `paper_text.txt` (PyMuPDF; poppler is not installed), `Figures/Figure_NN.png` (crops with captions, all inspected) and `GUIDE.md`: CoSA (11 figures; objective Eqs. 1–12 checked on rendered pages; **CoSA prints no weights w_U, w_C, w_T**, so the ASIC baseline cannot copy its weighting), SIMDRAM (15; ISA Table 1, µOps, control unit, Table 5 op counts, parallelism limits, B-7), COMPASS-R12 (10), MIREDO (5), Fast-OverlaPIM (17), PIMSYN (9). The last four GUIDEs each end with "How it relates to our paper" (raw material for P10).
- [x] HBM-PIM, PIM-DL and ARES GUIDEs are checked against the PDFs, corrected, and given a "Facts the baselines need" section plus a "Not stated" list (B-1).
- [x] Paywalled: PIM-DL PACT'21 was uploaded by you; its GUIDE is written (B-1). D19 sources are in `Baseline-Papers/DRAM-Mats/` (B-7).

## Phase P5 — OptiPIM (session B) ✅ (Route A)

**Checked 2026-12-07:** the repo is reachable from HiPerGator (`git ls-remote` works; GPL-3.0, last push 2025-09-01). `module load gurobi/12.0.2` finds the UF token-server license (`vlicense.ufhpc`). Use OptiPIM as a separate tool and do not copy its GPL code into our package; only its output files are imported.

**Route A (try first, about 2 h):** clone `github.com/ETHZ-DYNAMO/OptiPIM` into `ESO/Baselines/OptiPIM/`. Run `module load gcc cmake ninja python/3.11 gurobi/12.0.2`; if apt-only libraries are missing, build an Apptainer image from `ubuntu:22.04` with their apt list. Build LLVM/MLIR on a 32-core sbatch node, then `make test`, then `make fig10` on one model.
**Route B (if A fails by mid-day 1):** re-implement their ILP in Python (PuLP + Gurobi/CPLEX) from the paper's Eqs. 1–20. Their 3-level loop form and 6 indexings are the same as ours, and `milp_analytical.py` is already a port of their `DataLayoutMILP`, so most of the counting functions already exist.
- [x] Run OptiPIM on our layers and hardware (bank level, as in their paper). Export (triples, indexing, PUs) per layer. *Built with `ESO/Baselines/optipim_build.sbatch`; their `make test` passes. All 457 layers × {bank, subarray} × {OptiPIM, ASIC} were run (about 3 CPU-h): bank level solved 424 layers, 33 are depthwise and unsupported. Logs are in `GA-Mapping/Results_rev1/optipim/<config>/`, the summary in `SUMMARY.md` (B-2, B-8).*
- [x] Define and document the bank → subarray conversion before scoring. *The rule is in `Baseline-Papers/OptiPIM/GUIDE.md` §"Bank → subarray". Columns are split into 256-column tiles, which moves no data because tiles run in lockstep (D19). Rows: a column taller than 240 rows spans v subarrays, and the extra rows are copied in once per inference (B-3).* OptiPIM allocates **banks**, but we model **subarrays**. Spread each bank-level PU over the subarrays its data needs, with transfers between subarrays charged as intra-subarray moves (this is the "Intra" cost of the old Table 4). Write the rule into GUIDE.md so the paper can state it.
- [x] `GA/baselines/import_optipim.py`: convert to our genome and score with `cost_model` (intra-subarray cost included). Record "no feasible solution" where it fails. *Every layer gets a row with status `ok`, `no_optimal`, `unsupported`, `missing` or `error`. A test checks that the energy and latency equal `evaluate_full` of the same genome. Outputs are `Results_rev1/optipim/<config>_<substrate>.jsonl` for both substrates.*
- [x] Route A only: also export their ASIC (CoSA-style) mappings and pre-searched PIM-DL results (D8). *ASIC is OptiPIM's own COSA mode (`--mode asic`). Its HEUR traces are imported too (B-5). No PIM-DL results exist in the repo (B-6).*

## Phase P6 — Baselines scored by our model (sessions C, C2, C3, S) ⬜

Every method's mappings are scored by `cost_model.py` under the same weights-in-memory rules. Baselines optimize energy when they have a mechanism for it, otherwise their published objective (D23); budgets are equal (D22); reloads are sequential (D14). Each session works in its own worktree (rule 1): `ESO_C` / `rev1-C`, `ESO_C2` / `rev1-C2`, `ESO_C3` / `rev1-C3`, `ESO_S` / `rev1-S`.

**What these comparisons measure (for the paper text).** Random, Timeloop, GAMMA, ARES, MEDEA and CIMWise all search **our** cost model and layout space, so they test **search quality**. Our formulation advantages (row budget shared with the scheduler, passes, knapsack allocator, pipelined reload) show up against OptiPIM, ASIC, HEUR, PIM-DL and TriCIM, and in the R3.4 factorial.

**Common rules for every new baseline (C, C2, C3).**
- One file per method, `GA-Mapping/Genetic_Algorithm/baselines/<name>.py`, exposing `search(spec, budget, seed) -> list[genome]` (and `NAME`, `OBJECTIVE`). The harness finds it with `importlib` by name, so C2 and C3 never edit the same file.
- The spec is `with_passes(fit_report.layer_spec(...), True)`: same layers, same 4-tuple genome (L3 passes), same 9 PE budgets (chip/2^k) as our archive. Every evaluation goes through `ga_optimizer.Fitness` so `evals` counts distinct genomes; the search stops at the budget (D22).
- Output: `results_rev1/archives_<name>/{sub}__{sha1(key)[:16]}.json`, the same format as our archive (`key`, `layer`, `substrate`, `archive`, `evals`, `seconds`, `ga` → method settings, `provenance`), so `fit_report.py report --archives ...` works unchanged. The genomes go through `method_archive` → `allocator.points_from_archive` → `plan_model(pipelined=False)`.
- Seeds: 5 on the 12 bench layers (pilot), 3 on all 119 shapes (C4 may raise it to 5 if the CPU budget allows).
- Tests for each method (`tests/test_baseline_<name>.py`): the stored point equals `evaluate_full` of the stored genome; `evals` ≤ budget; the same seed gives the same result; a deliberately broken operator (e.g. mutation that never changes a gene) changes the result (mutation test, as in `tests/mutants_passes.py`).
- When a paper does not state a setting, the session picks the nearest published value (GAMMA's) and writes it into the method's GUIDE line in the table below, never silently.
- Pilot gate D26 before any full array.

### P6a — Prerequisites, harness, Random, Timeloop (session C) ⬜
- [x] **P6a-1** Merge `rev1-B` (one commit left, `2a8a922`, OptiPIM debug files) into `rev1`; create `ESO_C` from `rev1`. The paper folders you added on 2026-12-08 (`Baseline-Papers/{GAMMA, DiGamma, Timeloop, CIMWise, TriCIM, HARMONY, PIMapping, OverlaPIM, Interstellar}/`, `candidates/`, `CANDIDATES.md`, `GPU_MLPERF.md`) exist only as untracked files in the main checkout: commit them into `rev1` here so C2, C3 and S see them in their worktrees (skip `Cinnamon/{c,tmp,tree}.json`, scratch files).
  - Done 2026-12-08: `rev1-B` merged into `rev1` (`1eaa5a9`), papers committed into `rev1` (`181bdad`); worktree `../ESO_C`, branch `rev1-C` from there.
- [x] **P6a-2 MAGIC copy cost (D24).** ≤ 30 min search for a published per-bit ReRAM inter-crossbar copy energy. Then set `substrates.magic.E_intra_pJ_per_bit` to the larger of that value and the derived 0.189 pJ/bit, add a copy latency (two tile-bus crossings at 460.8 bit/ns + 2.2 ns row write), and write the derivation into `dram.sources.md` §8 with each term's source. Unit test: a hand-computed 2-crossbar column. (The mapper cache fingerprint changes; only the imported baselines are affected because ours never copy — check that our archive points are bit-identical.)
  - Done (`rev1-C` `e0758ae`): no published per-bit ReRAM **inter-crossbar** copy energy exists in the papers we could read (25-min search; the printed values found are copies inside one array or device simulations with a 20 pJ SET, listed in `dram.sources.md` §8), so `magic.E_intra_pJ_per_bit` = **0.18895** (the derived path), `magic.intraCopy` = 2 bus crossings at 460.8 bit/ns per tile (shared by the layer's PEs in the tile) + 2.2 ns row write. One copy model for both substrates: `import_optipim.copy_cost`. Tests: hand-computed 2-crossbar column (`tests/test_import_optipim.py::TestMagicCopyCost`). Our archive points: 10,445 points in `archives_p3b_ga1024` bit-identical before/after.
- [x] **P6a-3 OptiPIM objective (D23).** Read OptiPIM's code for an energy objective. If it exists: re-run bank level with it (`baselines/submit_optipim.sh`, ~3 CPU-h), keep the latency run as a second row. Record the answer here.
  - **No energy objective: OptiPIM stays latency, no re-run.** Its ILP objective (`lib/Analysis/DetailLayout/DetailLayout{Conv2D,FC}.cpp`, "Step 4") is `compWeight·compute latency + rowActWeight·row activations + crossBankWeight·cross-bank loading + intraBankWeight·intra-bank loading`, all cycle terms (weights from the knob JSON, `DetailLayoutMILP.cpp:1462-1474`); `grep -i energy\|power` over `lib/ include/ tools/` finds nothing, and the paper reports performance only (GUIDE: "Performance only. No energy numbers.").
- [x] **P6a-4 Re-score** OptiPIM (bank), ASIC (bank) and HEUR with the current `cost_model` through `method_archive` → allocator (`pipelined=False`), both substrates, all 8 models. Every file records the git hash. Check: 5 layers by hand against `evaluate_full`.
  - Done (`rev1-C` `d746640`, results `ac19f91`, BERT left out for now at your request): `tools/rescore_imports.py` → `results_rev1/baselines_imports.md`; mappings scored by `import_optipim.rule2_point` (current cost model + rule-2 copies) through every pass variant; 5-layer hand check `tests/test_baselines_harness.py::test_five_layers_by_hand_against_evaluate_full`. **Gate D26 triggered on MAGIC** (see P6a-9).
- [x] **P6a-5** Delete the re-weighted branches in `pum_milp_objective` (`milp_analytical.py:280-310`, `mapping_framework` ≠ ALL) and their cli options; the full test suite stays green.
  - Done (`e0758ae`): `pum_milp_objective` keeps only our formula; `ProblemSpec.mapping_framework` and the `evaluate_full` branch removed; cli `--mapping-framework` removed (the cli runs our objective at the ESO row budget, result folders keep the `ALL`/`ALL__ESO` names); `ablation_study.py`/`aggregate_pareto.py` lose the re-weighted rankings; `aggregate_other_frameworks.py`, `run_other_frameworks.sh`, `run_random_only.sh` deleted (they only ran the re-weighted baselines). Suite: see P6a-10.
- [x] **P6a-6 Harness:** `baselines/search_common.py` (budget from our archive's `evals`, seeding, the archive writer, provenance) and `tools/fit_report.py archive --method <name>` (default `ga` = ours, unchanged output). Test: `--method ga` reproduces our archive file byte-for-byte except timings.
- [x] **P6a-7 Random** (`baselines/random_map.py`): uniform `random_genome` samples on the passes spec, repaired as for ours, best by energy (D23), equal budget.
- [x] **P6a-8 Timeloop mapper** (`baselines/timeloop_mapper.py`, Parashar ISPASS'19, `Baseline-Papers/Timeloop/`): its random-pruned search. Samples random genomes, drops duplicates that differ only in factors of 1 (Timeloop's pruning), rejects infeasible ones, stops at the victory condition (its default: a number of consecutive non-improving valid samples; take the value from its code/docs) or the budget. Objective: **energy** (Timeloop's `optimization-metrics` can be set to energy, D23).
- [x] **P6a-9 Pilot runner + gap table.** `tools/pilot_baselines.py`: 12 bench layers × 2 substrates × 5 seeds × each method present, one sbatch array on `rewetz-b` (minutes). Writes `results_rev1/pilot/gap.md`: per method, per layer, baseline ÷ ours for energy and latency (median, worst, best over seeds), plus model-level totals for 3 models (ResNet-50, MobileNet-V2, BERT). C2 and C3 add their rows with the same tool. Gate D26.
  - Pilot done (464 archives, `results_rev1/pilot/gap.md`, BERT excluded for now): **Random and Timeloop tie ours exactly** (220/220 layer-seed ratios = 1.000 in energy and latency; model totals ResNet-50, MobileNet-V2 = 1.000). At our evaluation budget (~4.4 M per shape) every search finds the same optimum points.
  - **Resolved 2026-12-08 (D27 + copy cost):** baselines are now compared as published (`results_rev1/baselines_vs_ours.md`): own mapping per layer, weights loaded every layer, no allocator/passes; copies between subarrays counted per operation (rows 0-255 = subarray 0); MAGIC copy 0.80292 pJ/bit (source read + LerGAN in-bank H-tree + RESET/SET, `dram.sources.md` §8). **Ours uses less energy than OptiPIM, ASIC, HEUR-1, HEUR-2 on every model and substrate** (1.14–8.4×; BERT left out for now). Remaining: at 2 GiB OptiPIM is faster on ResNet-152 (0.60 MAGIC, 0.24 SIM-DRAM) and ResNet-50 SIM-DRAM (0.76), the price of keeping the model resident with many passes. HEUR still has no mappings for MobileNet-V2, EfficientNet-B0, 4 U-Net layers (C3, P6c-4).
  - Superseded finding (kept for the record): **Gate D26: imported baselines beat ours in energy on MAGIC only.** OptiPIM: 20 layers (0.79–0.90), model VGG16 0.87; ASIC: 48 layers (min 0.79); HEUR-1: 26 layers, models VGG16 0.85, U-Net 0.90. Latency: baselines are 1.3–400× slower everywhere; SIM-DRAM: baselines 1.7–10× more energy. **Reason (which term wins):** their bank-level columns are spread over v = 3–14 stacked crossbars (rows 688–3152, ours ≤ 240), so each column reduces over more C·R·S and far fewer partial sums and input copies cross the host link (e_in + e_out: e.g. VGG16 conv5 1.76e10 vs ours 5.38e10 pJ); the rule-2 copies that pay for this cost 0.189 pJ/bit on MAGIC (D24) and do not cancel it (they would at ≈ 0.4–0.65 pJ/bit), while LISA copies on SIM-DRAM do. A column taller than one crossbar is outside our formulation (row budget per PE), so this is not search quality.
- [x] **P6a-10** Review (rule 5), merge `rev1-C` into `rev1`, tick here. C2 and C3 start after this.

### P6b — GA-family baselines (session C2) ✅
All three reuse our GA machinery (`run_ga`, `run_nsga2`) with **their** operators and settings swapped in, so the only difference from ours is the search method.
- [x] **P6b-1 GAMMA** (Kao & Krishna ICCAD'20, `Baseline-Papers/GAMMA/`, code github.com/maestro-project/gamma, MIT). Genes per dimension = our triple/quad index (its (dimension, tile) pairs); its Reorder = our 4 loop-order genes; its parallel-dimension mutation = moving a factor between L2 and L1/L0. Operators: crossover that swaps tile sizes, tile mutation, parallel-dimension mutation, reorder. Growth and Aging (adding/removing a memory level) do not apply to our fixed levels; say so in the paper. Population 200, all rates 0.5 (published), elite as in its code. Objective energy (GAMMA supports energy, D23). Budget D22. Read its code for the exact operator definitions before writing ours.
- [x] **P6b-2 ARES** (`Baseline-Papers/ARES/GUIDE.md`): GA with genes for loop binding and tile sizes; crossover swaps tile sizes; mutation changes tile, order and parallel dimension. **Fitness = latency** (ARES has no energy model, D23). Unstated settings (population, rates) = GAMMA's, recorded. Also note for session Z: `main.tex` L751 `\cite{pimdl}` is ARES (R1.5), so the paper's "PIM-DL" description must become ARES or PIM-DL (PACT'21) consistently.
- [x] **P6b-3 MEDEA** (`Baseline-Papers/MEDEA/GUIDE.md`): NSGA-II over (energy, latency, PEs) — extend `run_nsga2` from 2 to 3 objectives (a new function, `run_nsga2` itself stays as is for R3.8) with MEDEA's domain operators. Returns its whole front; the allocator picks (D23). Budget D22.
- [x] **P6b-4** Pilot rows (P6a-9 tool), gate D26. Review (rule 5), merge, tick.

**Session C2 status (2026-12-08, branch `rev1-C2`, worktree `../ESO_C2`, `4230997`).** Code for P6b-1..3 done, tests 35/35 (full suite 120 passed), review (rule 5) done and fixed; **pilot not yet submitted** (array submission needs your go-ahead). Run **as published (D27), not as the P6b lines above say**: no passes, no allocator, whole chip per capacity (8 and 2 GiB searched separately), weights loaded before every layer every inference (energy + `e_filt_once`, latency + load time, the formula of `compare_baselines.py`), budget = our evals for the shape (D22, the whole count per capacity). Harness `baselines/published.py`, runner `tools/published_baselines.py` → `results_rev1/published/gap.md`. Choices (rule 6): objectives include the weight load (energy for GAMMA/MEDEA, latency for ARES); GAMMA population 200, rates 0.5 (paper), elite 0.05 / parents 0.4 (code), growth/aging n/a; ARES = GAMMA's GA with latency fitness (unstated settings from GAMMA); MEDEA follows its code and `examples/medea.yaml` (pop 120, fill 0.7 with λ 3.5, fanout 0.7, random 0.4, crossover every pair, binary tournament, no immigrants, capacity rejections count as evaluations), per-layer pick = least energy on its final front; our stall stop (100 generations with no new mapping). Smoke (ResNet-50 conv22, full budget, 3-5 min per job): GAMMA MAGIC 8 GiB 8.54e9 pJ vs ours 7.18e9 (1.19×). Open: Random and Timeloop pilots still use passes + allocator (pre-D27); the same runner re-runs them with `--methods random_map,timeloop_mapper`.

**Pilot result (2026-12-08, job 54681392, 1,140 jobs, one per kernel shape × substrate × capacity, rule 10).** All five methods as published (D27) on ResNet-50 and EfficientNet-B0 (no ResNet-18 in the project), seed 0, 8 and 2 GiB; Random and Timeloop re-run as published (`random_search`, `timeloop_mapper`). Model totals, baseline ÷ ours: **energy 1.26–2.0× (ours better in all 40 cells**; GAMMA, MEDEA, Random, Timeloop reach the same energy, so the gap is the per-layer weight reload, not search quality; ARES 1.59–2.0× because it optimizes latency). **Latency, gate D26:** ARES beats ours everywhere (0.36–0.99); at 2 GiB every method beats ours on ResNet-50 (0.48–0.81): ours keeps the model resident with fewer PEs per layer (MAGIC 8.2 → 16.4 ms), while a baseline's reload gets faster on 2 GiB (fewer PEs per bank, so a layer's weights spread over more banks: MAGIC GAMMA reload 4.0 → 1.4 ms; same formula as `compare_baselines`). MEDEA on EfficientNet-B0 MAGIC: 1.09 / 1.08. More seeds and models wait for your decision on the latency cases.

### P6c — Other mapping and allocator baselines (session C3) ✅
**Session C3 (2026-12-08), branch `rev1-C3`, merged into `main` (`033151b`) after you accepted the gate D26 cases.** Every C3 baseline is run as published (D27): no passes, none of our allocator. The P6c lines below that say "passes from `method_archive`" or "on the harness" were written before D27 and were not followed (rule 6). Results: `GA-Mapping/results_rev1/c3/gap_c3.md` (tool `tools/c3_report.py`), HEUR rows in `results_rev1/baselines_vs_ours.md`.

| # | Choice made in code (rule 6) | Why |
|---|---|---|
| C3-1 | CIMWise, PIM-DL search our layer space **without passes**, one mapping per layer, on each chip (8 and 2 GiB), scored like OptiPIM (`compare_baselines.layer_cost`: weights loaded before every layer, every inference) | D27 |
| C3-2 | CIMWise objective = energy + the layer's weight load (`objective="energy_reload"`, new in `evaluate_full`): its cost model counts the weights' DRAM accesses and it reloads every layer (review finding) | D23, D27 |
| C3-3 | CIMWise unstated settings: initial = repaired random genome; T0 = std of log cost of 50 outer moves; geometric α = 0.95 to 1e-3·T0, levels spread over the budget; stop when frozen or at the budget; 20 inner moves per outer move; inner T = outer T. Ping-pong mode is inert (one weight tile per layer). It used 36–70% of the budget before freezing | paper gives none |
| C3-4 | PIM-DL: candidates = OUT, OUTF ("Output w/ Fold"), IN × 5 fold degrees (column holds ≤ j/5 of the rows), parallel rest fills columns then PEs, loop order 2; Alg. 1 = exact MCKP over the chip's PEs (one tile: no inter-tile cost on our chip); hybrid (Alg. 2) = consecutive groups reloaded every inference when the model does not fit; block-placement GA inert (uniform network). Objective energy (its simulator computes energy, D23), the paper's DP uses time | paper lists no candidate set |
| C3-5 | TriCIM (**since 2026-12-08, your decision: TriCIM's own CiMLoop mapping template, no search in our mapping space**: `defines.yaml` spatial_map_all_weights_Q + isaac.yaml eDRAM temporal Q,P with C=M=1 → reduction R,S,C in the column, [R,S] then [M,C] in the 256 columns, every weight on one PE, spare tiles duplicate Q then P then N, remaining output positions over time (its weight-stationary streaming); loop orders fixed; `TemplateCost` in `tricim_alloc.py`; run on ResNet-50 + EfficientNet-B0; the variant on our GA's mappings is a check row): earlier, per-layer points = the T = 1 forms of our archive mappings; region = Σ min PEs ≤ chip (code uses raw weight bits); BO = GP isotropic Matérn 5/2 + EI, 10 + 90 calls, patience 30, samples projected onto Σ ≤ chip; layer-stationary = the code's DFS (≤ 16 layers, MACs in [0.3, 4]× ideal, first 20,000 groupings) + BO over the grouping index, Eq. 8 overlapped reload (loads serialized, wait for freed PEs). Objective energy (paper Sec. V-A; **its code is latency-only**). One layer at a time (D19), so TriCIM's inter-layer pipelining and loop-order alignment are inert | D23, code read at 27354ee |
| C3-6 | HEUR: OptiPIM's generator is not in its repo; the rule was reverse-engineered from the traces (1471/1472 exact; the miss is a corrupt shipped trace) and fills the 107 untraced layers. `Baseline-Papers/OptiPIM/GUIDE.md` says heuristic_2 "differs only in the loop order": wrong, it fills N, K, R, S before P, Q (different triples in 103/368 layers); not edited | P6c-4 |

- [x] **P6c-1 CIMWise** (`baselines/cimwise.py`, runner `tools/layer_baselines.py`): 628 runs (11 pilot layers × 2 substrates × 2 capacities × 5 seeds + all 113 non-BERT shapes at seed 0). Per layer it ties ours in energy on most pilot layers (median 1.000–1.207); per model, as published: **1.20–1.57× ours energy** (8 GiB), latency 0.96–2.59× (8 GiB), 0.24–1.61× (2 GiB).
- [x] **P6c-2 TriCIM** (`baselines/tricim_alloc.py`): model-stationary on AlexNet, MobileNet-V2, EfficientNet-B0 (energy **0.999×**, latency 1.00–1.08×), layer-stationary elsewhere (energy 1.16–1.39×).
- [x] **P6c-3 PIM-DL** (`baselines/pimdl.py`): energy **1.08–1.47×** (8 GiB), static on AlexNet/MobileNet/EfficientNet, hybrid elsewhere; VGG16 and U-Net have a layer with no candidate on the 2 GiB chip.
- [x] **P6c-4 HEUR gap** (`baselines/heur.py`, fallback in `import_optipim.import_heur`): all 457 layers mapped; the rule reproduces all 736 SIM-DRAM traces (`tests/test_baselines_c3.py`). HEUR-1/2 now have MobileNet-V2, EfficientNet-B0, U-Net rows: energy 1.41–5.39×, latency 10–35×.
- [x] **P6c-5** Pilot rows ✅ (`results_rev1/c3/gap_c3.md`); review ✅ (independent subagent: 1 high, 3 medium findings, all fixed: TriCIM BO sampling, PIM-DL hybrid cost, CIMWise objective, TriCIM T = 1 set); suite 105 passed on merged `main`. **Gate D26 triggered, accepted by you 2026-12-08:** (a) TriCIM energy 0.9991–0.9996× on AlexNet, MobileNet-V2, EfficientNet-B0: it takes the strict energy minimum, ours takes the least latency within 0.1% (D21), so TriCIM pays 1–8% more latency; (b) latency below ours only, never energy: at 2 GiB on ResNet-50/152 (0.20–0.83×) all three baselines reload weights and spread each layer over more PEs, ours keeps the model resident with many passes (the same price as OptiPIM in P6a-9); at 8 GiB PIM-DL on MobileNet-V2/EfficientNet-B0 (0.68–0.96×) and per pilot layer (0.50–0.99×) its fully parallel layouts are faster at 1.06–1.54× our energy; CIMWise ResNet-152 MAGIC 0.96× at 1.33× energy.

<details><summary>Original P6c task text (before D27)</summary>

- [ ] **P6c-1 CIMWise** (`Baseline-Papers/CIMWise/`, no code). Nested simulated annealing: the **outer** SA moves over the method space (input/output channel split, duplication level, ping-pong) = the L2/L1 split of C and K and the L2 → L3 pass moves; the **inner** SA moves over tile order and buffer split = the loop-order genes and the L0 split. Cost **energy** (its model computes energy, D23). The paper gives no temperature schedule: use geometric cooling (T₀ from the first 50 moves' cost spread, α = 0.95, one inner run per outer move) and record it. Budget D22 counts inner + outer evaluations.
- [ ] **P6c-2 TriCIM** (`Baseline-Papers/TriCIM/`, code github.com/yf1024871763/TriCIM): an **allocator** baseline. Input: **our** per-layer archives (so only the allocator differs). Region by capacity: model-stationary (minimum tiles by weight size, greedy expansion in proportion to MAC intensity, then Bayesian optimization with scikit-learn `GaussianProcessRegressor`, Matérn 5/2, expected improvement, α = 0.2 as published; `skopt` is not installed), layer-stationary (DFS grouping with pruning, greedy + BO), tile-stationary (ping-pong if Tcomp/Twt < 0.5, sequential if > 2). Objective energy (D23). Output: the same plan format as `allocator.plan_model`, so it compares directly with ours in the fit report. Read its code for the region thresholds.
- [ ] **P6c-3 PIM-DL (PACT'21)** (`Baseline-Papers/PIM-DL-PACT21/GUIDE.md`, B-1, B-6): its GA (swap mutation, position crossover, 3000 generations; unstated population/rates = GAMMA's) places layers onto memory blocks, and per-layer layouts come from its two dynamic programs (§IV-A/B). Map its layout choice onto our genome (output folding in L0, passes from `method_archive`). Objective: energy if its simulator's cost can be used for the DP/GA (it reports energy, D23); record which. Equal budget.
- [ ] **P6c-4 HEUR gap** (`baselines/heur.py`): the HBM-PIM rule (whole reductions in one column, weight-parallel tiling, sequential output tiles in L3) for the 107 layers without OptiPIM traces (MobileNet-V2, EfficientNet-B0, U-Net transposed convs). Test: on the 350 traced layers the rule reproduces the traces (report the match rate).
- [ ] **P6c-5** Pilot rows, gate D26. Review (rule 5), merge, tick.

</details>

### P6d — Scheduler baseline: MAPSIM (session S) ✅
MAPSIM (TCAD'26, github.com/Flians/MAPSIM, MIT) minimises copy instructions and cycles when a netlist is mapped over several arrays with a row limit. MASIM (ICCAD'25) is not used: Windows/Visual Studio only, no license, superseded by MAPSIM (D25).
- [x] **P6d-1 Build** in an sbatch job: `git clone --recursive` into `ESO/Baselines/MAPSIM/` (separate tool, its code is not copied into our package), `module load cmake/3.30.5 gcc/14.2.0 boost/1.77`, apply the `hash.hpp` patch from its README, build. Run its own example to check the build.
- [x] **P6d-2 Converter** `MILP-Scheduling/tools/to_mapsim_verilog.py`: our netlist text (`Inputs`, `Outputs`, `NOR a b out`, `NOT a out`, `MAJ3 a b c out`, ...) → XMG Verilog (AND/XOR/MAJ with complemented edges). MAJ-NOT is native; MAGIC NOR = AND of complemented inputs. Test: simulate the original and the converted netlist on random inputs (equal outputs).
- [x] **P6d-3 Smoke:** the 16-bit adder of each substrate, rows = our row budget, modes `l-level`, `po`, `woia`; check its output by hand. Its `result.csv` looked wrong in the repo's sample (`adder,0,690694176`): parse its log, or fix its writer in our clone and record the patch.
- [x] **P6d-4 Runs** on every netlist in `MILP-Scheduling/data/{MAJORITY-NOT, MAGIC-NOR}/`: arrays used, copies, cycles at our row budget, and the smallest row count that fits in one array (comparable to our MIP's intermediate-row metric, Table 1). Table against our MIP and CONE in `MILP-Scheduling/Results_rev1/mapsim.md`. Label the MAGIC rows: MAPSIM's cycle model is not SIMPLER's NOR rule.
- [x] **P6d-5** Review (rule 5), merge, tick.

**Session S results (2026-12-08).** Build: `Baselines/mapsim_build.sbatch` with gcc/12.2.0 (not 14.2.0: MAPSIM's pinned mockturtle does not compile with gcc 14), Boost include via CPATH, igraph from lib64; clone at `ESO/Baselines/MAPSIM` (git-ignored), patches in `Baselines/mapsim/` (README `hash.hpp`; `eso_metrics.patch`: real result.csv metrics, which the original never filled in (`m_bestNet` unassigned, `m_nCross` uninitialised), plus guards for input overflow, input partitions > arrays, 100 idle cycles (deadlock), cycle limit). Converter `MILP-Scheduling/tools/to_mapsim_verilog.py` (topological sort: add28–32 and adder_29–32bit list gates before their operands), 74 tests incl. mutation tests. Runs: `tools/run_mapsim.py` + `tools/mapsim_runs.sbatch`, all 66 netlists × 3 modes, 396 runs, 0 invalid, < 5 CPU-min. Table: `MILP-Scheduling/Results_rev1/mapsim.md` (`tools/mapsim_table.py`).
- Row budget for MAPSIM (session S's reading, check it): 8 arrays (MAPSIM's default) × (|PI| + 16) rows, 16 = `reserved_rows[*]["ESO"]`; MAPSIM keeps every input resident. Single-array metric = smallest row count that completes − |PI| (linear scan).
- 16-bit adders on one array: MAPSIM 42 (SIM-DRAM) / 56 (MAGIC) intermediate rows vs. MIP 7 / 7, CONE 12 / 28. 16-bit MAJ multiplier: 67 vs. MIP 16, CONE 26. At the budget the 16-bit adders use 2 arrays (2–50 copies), the 16-bit multiplier 4–5 arrays (345–500 copies).
- MAPSIM sees fewer gates (XMG: NOT = free complemented edge, structural hashing): about 35% fewer on SIM-DRAM, 14–20% on MAGIC. In l-level/po it splits inputs into ≥ 2 partitions when |PI| > rows/2, so one array needs ≥ 2|PI| rows; those cells are marked † (add26–32, adder_29–32bit).
- MIP/CONE columns: paper Table 1 + pre-rev1 MIP logs (`tools/mip_reference.py`), not re-run. The logged add30/add31 values (166/165) look wrong next to add32's 10; P8 (D16a) should re-check.

### P6 baseline table
| Baseline | Kind | How | Objective (D23) | Session | File |
|---|---|---|---|---|---|
| HEUR (HBM-PIM) | mapping | OptiPIM's traces + rule for the rest | a rule | C (re-score), C3 (gap) | `import_optipim.py --heur`, `heur.py` |
| ASIC / CoSA | mapping | OptiPIM repo's ASIC mode | utilization + traffic | C | `import_optipim.py` |
| OptiPIM | mapping | P5 | energy if its code allows, else latency | C | `import_optipim.py` |
| Random | mapping (search) | uniform samples | energy | C | `random_map.py` |
| Timeloop mapper | mapping (search) | random-pruned + victory condition | energy | C | `timeloop_mapper.py` |
| GAMMA | mapping (search) | domain GA | energy | C2 | `gamma.py` |
| ARES | mapping (search) | GA | latency | C2 | `ares.py` |
| MEDEA | mapping (search) | NSGA-II, 3 objectives | Pareto set | C2 | `medea.py` |
| CIMWise | mapping (search) | nested SA | energy | C3 | `cimwise.py` |
| PIM-DL (PACT'21) | mapping | GA placement + DP layouts | energy if possible, else latency | C3 | `pimdl.py` |
| TriCIM | allocator | regions + greedy + BO | energy | C3 | `tricim_alloc.py` |
| MAPSIM | scheduler | external tool | copies + cycles | S | `Baselines/MAPSIM/`, `to_mapsim_verilog.py` |
| **Ours** | mapping + allocator | P2 GA + allocator + pipelined reload | energy | — | — |

Compute: about 15 CPU-h per search method per seed for all 119 shapes × 2 substrates × 9 budgets (from our GA timings); 6 search methods × 3 seeds ≈ 270 CPU-h, inside D11 per session.

**Hand-off from P3b (session A2): passes and the allocator are the same for every method (fairness rule, D20).**
- Score a method's per-layer mappings with `ga_optimizer.method_archive(spec, genomes)`, where `spec` comes from `fit_report.layer_spec(path, substrate, exp)` (knobs from `data_config/experiment.json`). It adds every pass variant of each mapping (moving L2 factors of N/P/Q, or K/P for GEMM, into L3) and keeps the non-dominated (energy, energy + weight load, PEs, latency) points. Then use `allocator.points_from_archive` → `allocator.plan_model(..., objective, t_mode, max_T)`, the same call `tools/fit_report.py` makes for ours. Baselines use `pipelined=False` (D14).
- Genomes produced without passes (OptiPIM, ASIC, HEUR imports) can be used as they are: with passes on, the choice lists start with the same triples in the same order (`tests/test_encoding_passes.py::test_method_archive_takes_option_a_genomes`).
- How each baseline's own temporal loops map onto L3:
  - **OptiPIM:** its time steps are L0 steps (column-size constraint, Sec. 5.4.3), so they stay in L0. Passes come only from `method_archive` over its L2 factors.
  - **HEUR:** sequential tiles over output positions become L3. Weight-parallel tiles stay in L2.
  - **ASIC/CoSA:** outer temporal loops over N/P/Q become L3. Temporal loops over K/C cannot be weight-stationary passes, so they stay spatial, or run as groups if the model does not fit; record this per layer.
  - **PIM-DL:** output folding lives inside the column (L0). Passes come from `method_archive`.
  - **Random:** sample from the same 4-tuple space (`with_passes(spec, True)`).
- The legacy re-weighted objectives (`mapping_framework` ≠ ALL) refuse passes, and P6 deletes them.

| Baseline | How | It optimizes | File |
|---|---|---|---|
| HEUR (HBM-PIM) | deterministic weight-parallel tiling | a rule | `baselines/heur.py` |
| ASIC / CoSA | OptiPIM repo's ASIC mode, else our GA with the CoSA cost (no PIM layout or reuse terms) | utilization + traffic | `baselines/cosa.py` |
| PIM-DL | OptiPIM's pre-searched results, else random enumeration capped at equal time | latency | `baselines/pimdl.py` |
| OptiPIM | P5 | latency (ILP) | `baselines/import_optipim.py` |
| Random | uniform feasible samples, equal evaluations | — | `baselines/random_map.py` |
| **Ours** | P2 GA + P3 allocator + pipelined reload | energy | — |

- [ ] Smoke-test 1 layer × all methods, checked by hand (each session for its own methods).

| Baseline | Old (re-weighted GA) | New (real policy, our model) |
|---|---|---|
| HEUR | | |
| ASIC | | |
| PIM-DL | | |
| OptiPIM | missing | |
| Random, Timeloop, GAMMA, ARES, MEDEA, CIMWise, TriCIM | — | |

## Phase P7 — Full runs (session C4) ✅ (reduced scope, DC4-1..5)

| Run | Grid | Output |
|---|---|---|
| Factorial (R3.4) | 11 mappers (ours + 10 mapping baselines, D25) + TriCIM allocator × {MIP-ours, CONE, MAPSIM} × {MAGIC, SIM-DRAM} × 8 models × 3–5 seeds | `Results_rev1/factorial.csv` + decomposition table |
| Hardware sweep | {2, 8} GiB × channels {4,8,16} × rows {256,512} × buffer on/off | our gain vs. the best baseline per configuration → **you pick** |
| Pipelining check (D14) | baselines with and without pipelined reload | one column |
| GA ablation (R2.6) | population {64…512} × k {2,3,5,8} × 5 seeds × 12 layers | figure data |
| Front (R3.8) | NSGA-II, all mappers, 3 models, equal budget | hypervolume table |

- [x] Done (C4, 2026-12-08), summary in `GA-Mapping/results_rev1/SUMMARY.md`: hardware sweep one factor at a time (`results_rev1/sweep/sweep.md`; gain over the best baseline 1.21× default, channels 1.21× (latency only), 512 rows 1.23×, buffer off 1.39×; **you kept the default**); GA ablation (`results_rev1/ga_ablation.md`: insensitive to population 512–2048 and tournament 2–5, default has the smallest worst run); pipelining check (`results_rev1/pipelining_check.md`: hides 0–32% of baseline latency, energy unchanged); imported baselines re-imported with our MIP's 16 reserved rows (ratios move ≤ 0.06). Not run: factorial (DC4-4), NSGA-II front table (R3.8, open). Review (rule 5) done, 6 findings fixed; suite 142 passed.

**Session C4 (2026-12-08), branch `rev1-C4`, worktree `../ESO_C4`.** Decisions (by you, 2026-12-08):

| # | Question | Decision |
|---|---|---|
| DC4-1 | Order of sweep and factorial | **Sweep first**, you pick the hardware, then the factorial runs once at that configuration; GA ablation, pipelining check and P8 run while you decide |
| DC4-2 | Compute scope | **Run the mappers mainly.** The MIP scheduler results for the adder/multiplier netlists stand (close to optimal): no MIP re-runs (D16a's Table 1 re-runs dropped); the scheduler factor of the factorial enters only through each scheduler's reserved rows |
| DC4-3 | Rows of the imported baselines (OptiPIM, ASIC/CoSA, HEUR) | **They reserve the rows of the cell's scheduler** (256 − reserved data rows per subarray), as the original paper gave them CONE's rows; until now they used all 256 rows |
| DC4-4 | Factorial (later the same day) | **Not run for now.** Every baseline uses our MIP's reserved rows (16); OptiPIM/ASIC/HEUR re-imported with them (DC4-3 at ESO). `tools/factorial.py` stays for later |
| DC4-5 | How to run C4 (user rule) | Only the runs that give insight; sweeps one factor at a time from the default on few layers; reuse existing runs. Endurance: a load-balancing argument in the text, no computation |

Choices made in code (rule 6):

| # | Choice | Why |
|---|---|---|
| C4-1 | Sweep baselines = TriCIM, PIM-DL, CIMWise (the three lowest-energy baselines against ours at the default, P6c); the others (1.26–8× ours) are not re-run per configuration; models ResNet-50 + EfficientNet-B0, seed 0 | DC4-1 (cheap sweep) |
| C4-2 | A configuration keeps 32 banks/channel, 256 columns/PE, 409.6 bit/ns per channel (= one HBM2E or HBM3 channel) and the capacity (PEs per bank follow); rows 512: SIM-DRAM energy per add × rows/256 (bitline length, the scaling dram.json already applies to Ambit's 1024-row value), MAGIC per-cell values unchanged; MAGIC computes in every crossbar of a bank (as at the default) | physics of the existing dram.json derivations |
| C4-3 | MAPSIM's reserved rows = its one-array intermediate rows for the 16-bit multiplier, the same rule that gives MIP 16 / CONE 26 (SIM-DRAM) and 16 / 58 (MAGIC) from Table 1: SIM-DRAM 67 (`mapsim.md`), MAGIC from ISCAS-85 c6288 (16×16 multiplier, NOR netlist in `MILP-Scheduling/data/MAGIC-NOR_iscas85/`) | Table 1 rule |

## Phase P8 — Optional (session C4): endurance as a text argument (DC4-5); MIP items dropped (DC4-2); output reuse open
- [ ] ReRAM endurance: writes per row per inference; lifetime with and without rotating the freed rows.
- [ ] ~~MIP items~~ **moved to session D (P8b), 2026-12-08.** Was: MIP: `z` binary + `verify_schedule()` on all stored schedules (R3.1). D16a: 16-bit decomposition re-runs for Table 1. The rule-based k/m from netlist statistics, checked against existing logs (R2.5).
- [ ] Output reuse between layers, if the layouts match (R2.2).

## Phase P7b — Ramulator 2 check of the cost model (session C5) ✅

**Goal.** Re-validate the analytical cost model as it is now (after P3/P3b: input buffer, channel contention, weight reloads, passes) against a cycle-level simulator, for **latency, energy and EDP**, on the mappings the paper compares. It replaces the old Fig. 12 (D18), whose script and data are not in the repo and which checks a pre-P3 model. The mapping is the same in both; what is checked is whether our numbers for it are right. Main results stay analytical; the simulator is the check.

**Simulator.** `Baselines/OptiPIM/simulator` = Ramulator 2.0 + OptiPIM's PIM extension (PIM commands SASEL/SARD/SAWR/BKRD/BKWR, `PimTrace` frontend, `SimDRAM` and `FIMDRAM` code generators). Its trace format is per-dimension (L2, L0, L1) bounds + the loop-order coefficient triple, i.e. **our genome** (our encoding came from OptiPIM), so the converter is direct. OptiPIM's own check (their Fig. 9, re-computed from `exp_results/fig9/`, 10,280 traces): SIMDRAM R² (log) 0.9999, median |error| 0.5 %, p95 3.5 %; HBM-PIM R² 0.984, median 3.4 %, p95 35 %.

**No artificial variation.** The scatter shows whatever the simulator returns. Differences come only from effects our model does not have: refresh (AllBank refresh manager), FR-FCFS reordering, row-buffer conflicts, tFAW/tRRD activation limits, bank-group timing, and real contention on the channel bus. If the agreement comes out near-perfect, that is reported as is (with the reason), never perturbed.

### Tasks
- [x] **C5-0 Build.** Clean build on a compute node (gcc 12, cmake 3.30); OptiPIM's two shipped configs run. (Build check 2026-12-08: see the status line below.)
- [x] **C5-1 Hardware = ours (DC5-2).** A Ramulator config generated from `data_config/dram.json` (channels, banks per channel, PEs per bank, rows/cols, capacity 8 and 2 GiB, channel bandwidth) and the cited timings in `dram.sources.md`; written by a script, its values recorded in each result file. The OptiPIM preset's tRC < tRAS + tRP (S14) is not used.
- [x] **C5-2 Converter.** `tools/ramulator_trace.py`: our genome (+ passes as extra outer iterations, + layer shape, stride, dilation) → `conv2d`/`fc` trace. Test: OptiPIM's own random traces round-trip through our genome unchanged; for 5 layers the simulator run is checked by hand (command counts = what the mapping implies).
- [x] **C5-3 Weight writes (DC5-3).** OptiPIM's SIMDRAM codegen emits nothing for weights ("Nothing for weight in SIMDRAM"): add weight-write instructions (host → bank WR bursts, then in-bank SAWR), so a baseline's per-layer reload (D27) and our pipelined reload are simulated, not added analytically. Off by a flag, so OptiPIM's original behaviour is reproducible; their Fig. 9 points re-run unchanged with the flag off as a regression test.
- [x] **C5-4 Energy from events (DC5-4).** Enable the `cmd_counter` plugin; energy = Σ (command count × per-command energy), the per-command energies being the same cited values our model uses (E_data 3.97 pJ/bit, activation 112 fJ/bit, compute per add, copy). EDP = simulated energy × simulated latency, against analytical energy × analytical latency.
- [x] **C5-4b Non-idealities R2.1 asks about (your request, 2026-12-08).** The reviewer names back-pressure, communication traffic and placement-dependent access times; the simulator is where they are shown. Each one is a real, cited mechanism that can be switched on/off, never a tuned noise term: **back-pressure** = finite controller read/write queues (Ramulator's queue sizes, FR-FCFS) stalling the host stream; **communication traffic** = channel-bus contention and turnaround (tWTR, tRTW), refresh (AllBank), tFAW/tRRD activation limits, bank conflicts from the address mapping; **placement-dependent access** = channel/bank position from the address mapper, and for MAGIC the tile H-tree distance (LerGAN, `dram.sources.md` §8) in our ReRAM device model. Report: per mechanism, its share of the simulated − analytical gap (all on vs. each off), on the C5-5 sample. **If the gap of a metric exceeds the agreed band (DC5-6), the analytical model gets an explicit, cited term for that mechanism** (and every result is re-scored), so analytical and simulated agree because both model it, not because the simulator was adjusted. The simulator settings stay at the device's published values.
- [x] **C5-5 Sample (DC5-5).** Mappings: ours + GAMMA, ARES, MEDEA, Random, Timeloop, OptiPIM, CIMWise, PIM-DL, on every unique shape of the pilot models (ResNet-50, EfficientNet-B0), 8 and 2 GiB, SIM-DRAM (DC5-1). Cache per shape × mapping × config fingerprint (rule 10). Long layers: full simulation if it finishes within the job limit, else OptiPIM's time-step sampling (`sim_timesteps`) with the extrapolation recorded per point (DC5-5).
- [x] **C5-6 Smoke.** One layer, ours + one baseline, both capacities, before the array (rule 3).
- [x] **C5-7 Array + report.** sbatch array on `rewetz-b`; `results_rev1/ramulator/check.md`: per metric (latency, energy, EDP) R² on log values, MAPE, median/p95 error, worst 10 points with the term that differs; **model-level**: baseline ÷ ours analytical vs. simulated for every pilot cell, and whether any D26 verdict changes sign. Figure data for a 3-panel log-log scatter (latency | energy | EDP, colour = method).
- [x] **C5-8** Review (rule 5), merge into `main`, tick here; hand the figure and one scoping sentence to session Z (replaces D18's sentence).

**Done (session C5, 2026-12-08; merged `5a7b643`).** Code: `GA-Mapping/tools/ramulator/` (overlay on OptiPIM commit 9be8f9a, `build.sh`, `make_config.py`, `regression.sh`), `tools/ramulator_{trace,points,pool,check,report,figure,smoke}.py`, tests `tests/test_ramulator_trace.py`, `test_cost_model.py` (knob tests). Evidence per task:
- C5-0/C5-3: OptiPIM's own configs on the overlay build reproduce the pristine numbers exactly (HBM-PIM 7,225,359 cycles; SIMDRAM 97,147,247 at 1,898 of 32,256 steps). Their Fig. 9 traces are not in the repo (CSVs only), so this replaces the Fig. 9 re-run.
- C5-2: round trip over OptiPIM's shipped traces; per-column counts of OptiPIM's layout code = the cost model's on all 160 pool points and the 5 hand-checked layers (every command total exact).
- C5-4b: queue back-pressure, bus turnaround, activation limits, address mapping each < 1 % latency; per-bank AAP commands instead of HBM-PIM all-bank mode: +33 % latency (design alternative); refresh off (knob; tRFC not citable).
- C5-7: pool only (160 of 969 unique mappings); the model-level check moved to Phase Y on the final mappings (Y-M10).
- Simulator choices (all off by default for upstream configs, `dram.sources.md` section 12): PimWeave code generator (PEs fill 1 KB rows, rows over channels and banks, waves sequential, A-3), HBM-PIM all-bank compute, per-bank in-order issue, tCCD_S = 2 tCK.
- **Hand-off.** Phase Y: re-score every result with the two DC5-7 knobs (ours: fit report from the archives; baselines: `published` re-runs by fingerprint, CIMWise / PIM-DL / OptiPIM / HEUR files predate the knobs and must be re-scored; `compare_baselines.py` now re-scores latency itself) and **re-search ARES** (it optimizes our latency). Session Z: the three figures `GA-Mapping/results_rev1/ramulator/fig_{energy,latency,edp}_correlation.pdf` and the DC5-1 scoping sentence (replaces D18's).

### Decisions (decided by you, 2026-12-08)
| # | Question | Decision |
|---|---|---|
| DC5-6 | Agreement band for C5-4b (open, suggested) | **Median |error| ≤ 5 %, p95 ≤ 15 % per metric** (OptiPIM's own HBM-PIM check: 3.4 % / 35 %); outside it → add the analytical term, as C5-4b says |
| DC5-7 | Model terms found by the check (your decisions 2026-12-08) | **Knobs in `experiment.json`, defaults chosen by you:** `weight_load_banks = "spread"` (a D27 baseline writes its weight copies through the banks its PEs occupy; "packed" = pre-C5, one bank for ≤ 4096 PEs; you may switch back to keep the latency gap); `input_copy_time = true` (input copies buffer → PE rows take time at the arrayWrite rate; false = energy only, A-2); `ramulator.refresh = false` (tRFC 350 ns from a secondary source only); `ramulator.host_map = "RoBaRaCoCh"` (bank interleaving of host data; Ramulator's ChRaBaRoCo reported as a sensitivity: +0.7 % median, +59 % max latency). **Kept in the simulator only, by your choice:** whole 256-bit bursts for copies and output reads (realistic non-linearity). Latency only; energy unchanged |
| DC5-1 | Which substrates are simulated? | **SIM-DRAM only** (revised by you 2026-12-08; was SIM-DRAM and MAGIC). No reviewer asked for a ReRAM simulation (R2.1 names no substrate); Ramulator has no ReRAM device, so a MAGIC model would be our own model checking our model. The I/O, buffer, copy and placement model the check validates is shared by both substrates; MAGIC's compute timing comes from cited per-gate values. Scoping sentence for the paper: "We validate the cost model against Ramulator 2 on SIM-DRAM; the I/O, buffer and placement model is shared with MAGIC, whose compute timing uses cited per-gate values." |
| DC5-2 | Which hardware in the simulator? | **Ours**, generated from `dram.json` + cited timings (C5-1) |
| DC5-3 | Weight loading | **Simulated the way our design does it:** ours = weights resident, pipelined reload only into banks that are not computing (D14, D19), passes as in P3b; baselines = weights written before every layer (D27). Weight-write commands are added to the code generators (C5-3) |
| DC5-4 | Energy source | **Command counts × our cited per-command energies**; latency, energy and EDP are each reported (separate panels) |
| DC5-5 | Size of the sample | **First a random pool of layers** (seeded, stratified over pilot models, layer kinds and mappers, ~100–200 simulations); you look at the results and the process, and only then the remaining layers are run |

**Status (2026-12-08).** Decisions taken. **C5-0 build passes** (gcc 12.2 + cmake 3.30, clean copy, 1 min, no errors). Smoke on a hand-written 3×3 conv (64→64, 56×56): HBM-PIM config 7.23 M cycles, 37 s, 1 GB. SIMDRAM config: OOM at 8 GB; at 48 GB it caps the trace at 10 M of 66.6 M lines (OptiPIM's own limit, extrapolated by line count), 370 s, 8.6 GB; with time-step sampling (1,898 of 32,256 steps, extrapolated by step count) 136 s, 1.4 GB. Both extrapolations give 1.6510e9 cycles (0.001 % apart), so SIMDRAM runs use time-step sampling (~2 GB, ~2 min per layer), recorded per point. Scratch: `scratch_c5/`.

**Session C5 working plan (2026-12-08, worktree `../ESO_C5`, branch `rev1-C5`).** Findings in OptiPIM's simulator that shape the plan: it simulates one bank (`single_bank_opt`), its refresh never fires (loops over a "rank" level HBM3_PIM lacks), its priority queue issues strictly in order (one bank waiting for tRP blocks all banks), `CommandCounter` writes every channel to one file, its SIMDRAM codegen emits 7n²+1 BKRD per MAC (ours: SIMDRAM Table 5, 8n+1 per add, mul = 16 adds) and nothing for weights, and its random Fig. 9 traces are not on disk (only CSVs) and use coefficient triples that match none of the six loop orders. Implementation (overlay on OptiPIM commit 9be8f9a, `GA-Mapping/tools/ramulator/`, every change off by default so OptiPIM's configs behave as upstream): a `PimWeave` code generator (OptiPIM's layout code enumerates one PE's columns; PEs placed over channels then banks, 32 PEs per 1 KB row, later PEs = sequential waves in one subarray (A-3); host WR → bank buffer, BKWR copies into PE rows, BKRD per row-wide AAP, RD of finished outputs; weight load for D27 baselines), per-bank in-order issue, refresh fix, tFAW window from the source, per-channel counters, `Stride_`/`Depthwise` descriptor keys. Config from `dram.json` + cited timings (`dram.sources.md` §11, new: tCCD_S, tWTR, tRTP, tREFI). **C5-4b folded in:** every point is simulated with all mechanisms on at published values and with each one off alone — back-pressure (Ramulator's 32-entry request queue vs. 1024), bus traffic (RD↔WR turnaround, tWTR, tCCD vs. none), activation limits (tRRD, tFAW vs. 0), address mapping of host data (Ramulator's ChRaBaRoCo vs. ideal interleave); **refresh is not switched on: no citable HBM2 tRFC** (JESD235 Table 68 is paywalled; §11 C5-T5) — needs your decision. Placement for SIM-DRAM = the address mapping above (MAGIC dropped from C5, DC5-1). `check.md` gets the per-mechanism gap table and the DC5-6 band verdict per metric; outside the band, the analytical term is proposed to you after the pool (DC5-5), not added silently.

## Phase P8b — MIP scheduler (session D) ⬜

**Why (your decision, 2026-12-08).** R3.1 (formulation), R2.5 (k, m tuning) and R3.7 (Fig. 11, Tables 2 and 3) need scheduler code and re-runs; this **replaces DC4-2's "no MIP re-runs"** and P8's MIP line. Start with the **16-bit adder** (MAJ for SIM-DRAM, NOR for MAGIC): see whether runtime or peak memory improves, and build evidence a reviewer can check. Other netlists run only after you have looked at the 16-bit results. Worktree `../ESO_D`, branch `rev1-D`; only `MILP-Scheduling/` (and its results) is touched.

**Table numbering (paper as compiled).** Table 1 = notation; **Table 2** (`tab:ablation`) = peak memory per decomposition step for MAJ adders (4/8/16/32-bit: 5/5/X/X monolithic, 38/55 partitioned, 12/12 overlapped, 7/10 look-ahead); **Table 3** (`tab:memory_comparison`) = ours vs. CONE for 16/32-bit adders and multipliers, MAGIC and SIM-DRAM, including the **32-bit multiplication row** that has no netlist (F8, D16). Fig. 11 = MIP runtime vs. adder width.

### Tasks
- [ ] **D-0 Reproduce.** Re-run the stored 16-bit adder configurations (monolithic with its time limit, partitioned, overlapped, look-ahead) from the current code; record peak memory, runtime, solver gap, node/edge counts (the paper says 201/291, the logs 200/306: settle it from the netlist file). This is the "before" row.
- [ ] **D-1 Formulation = paper (R3.1).** `z` binary (`cat="Binary"`); `T = {0..|V|}` with `x_{i,0} = z_{i,0} = 0` (inputs 1); Eq. 5 as in the code; `z ≤ x`; inputs excluded from the memory sum; the output policy stated. Each equation in the paper gets the code line it corresponds to. Tests on the full-adder netlist of Fig. 3 (peak 4) and on 4-bit adders.
- [ ] **D-2 Independent checker.** `verify_schedule(netlist, sequence)`: plain Python, no solver, replays the sequence (each node after its inputs; a value freed after its last use; outputs kept per the policy) and recomputes peak memory. Run on **every stored schedule**; a table column "verified". Mutation test: a swapped pair or a wrong peak is caught.
- [ ] **D-3 Proof a reviewer can believe (DD-1).** (a) **Optimality certificates** where exact: 4/8-bit solved to gap 0, cross-checked by exhaustive search over topological orders (or a DP over live sets) on the small netlists. (b) **Lower bounds** for 16-bit: the solver's best bound from the monolithic run and a combinatorial bound (e.g. max over nodes of fan-in + 1, or a pebbling-style bound); report our peak against the bound. (c) **Functional replay:** emit the row-command sequence (SIMDRAM AAP/AP, MAGIC NOR/INV) from the schedule, execute it bit-level on random operands with exactly the reserved rows, and compare to integer addition (shows the schedule computes the adder correctly within that memory). (d) Schedules, logs, checker and replay go into the artifact (R2.9).
- [ ] **D-4 k, m as options (R2.5).** `--k --frac --m --auto` in `OptimisationIterations.py`/`main.py` (today `K//2`, `5`, `min(200, …)` hard-coded; the paper says k = 100); fix the coarse-step bound `min(5, timeSteps - t)` (should use the remaining nodes); `netlist_stats()` + the structure rule (`k = clamp(4·W·⌈f̄⌉, 50, k_max)`, frac 0.5, `m = ⌈|V|/D⌉`). On the 16-bit adder: a grid (k ∈ {50,100,150,200} × frac ∈ {0.25,0.5,0.75} × m ∈ {1,3,5,10}), the rule against the grid best, and the grid's total CPU-h against one rule-based run (the tuning cost R2.5 asks for).
- [ ] **D-5 Improve runtime / solution (rule 2: each change measured, kept only if better).** Candidates: ASAP/ALAP time windows (fix `x_{i,t} = 0` outside them: fewer binaries); warm start from CONE's or a greedy schedule (MIP start = an upper bound from second 0); symmetry breaking; solver settings (CPLEX emphasis, cuts); re-solving windows with the incumbent; an alternative solver (DD-2). Table: peak memory, runtime, gap, before → after, on MAJ and NOR 16-bit adders.
- [ ] **D-6 Paper numbers (R3.7, D16).** Re-run Table 2's 16-bit column and Table 3's 16-bit rows with the final code; Fig. 11 runtimes from logs (one statement everywhere); the 32-bit multiplication row per DD-3. Write `MILP-Scheduling/Results_rev1/mip.md` with every number's log file.
- [ ] **D-7** After you look at D-0…D-6 on the 16-bit adder: the same for the other netlists (4/8/32-bit adders, 16-bit multiplier, both logic styles), as far as you decide.
- [ ] **D-8** Review (rule 5), merge into `main`, tick here, update the R2.5 / R3.1 / R3.7 coverage rows.

### Decisions for you (suggested option first)
| # | Question | Options |
|---|---|---|
| DD-1 | Which proof goes into the paper? | **(a) All of D-3:** checker + certificates for small netlists + lower bound and gap for 16-bit + functional replay, the last two in the paper, the rest in the artifact. (b) Checker + gap only (cheaper, weaker) |
| DD-2 | Solvers | **(a) CPLEX (as now) + OR-Tools CP-SAT as a second solver** (free; its result also cross-checks CPLEX's). (b) CPLEX only |
| DD-3 | Table 3's 32-bit multiplication row | **(a) Drop it** (D16; no netlist exists). (b) Synthesize a 32-bit multiplier netlist (MAJ and NOR) and run it (large; may not finish) |
| DD-4 | Time limit per MIP window / monolithic run | **(a) As the stored logs** (comparable to the paper). (b) A new uniform limit, stated in the paper |

**Your answers (2026-12-08).** DD-1: **(a) all of D-3.** DD-2: **(a) CPLEX + OR-Tools CP-SAT.** DD-3: **neither option: the 32-bit multiplication is done as 32 additions of the 32-bit adder (shift-and-add), so its intermediate memory = 2 × (32-bit adder's peak) + 2**; the row is kept and computed from the 32-bit adder result by that formula (stated as such in the paper). DD-4: **keep the time limits high**; while a MIP runs, its log shows progress (timestamped incumbent / bound / gap lines); and a run stopped midway (time limit, preemption, cancelled job) **resumes from saved progress** (the fixed windows so far + the best incumbent as a MIP start), not from the beginning.

## Phase Y — Results runs (session Y) ⬜

**Planned 2026-12-08** from the paper (`Overleaf/main.tex` §4, 22 pages now), `REVIEWER_COMMENTS.md`, `REVIEWER_RESPONSE_PLAN.md`, the existing results (`GA-Mapping/results_rev1/`, `ESO_C5`, `ESO_D`) and the evaluation sections of OptiPIM, CoSA, GAMMA, MEDEA, TriCIM, HARMONY, Fast-OverlaPIM and Interstellar in `Baseline-Papers/`. Y changes **no library code**. It adds run submissions, one script per figure or table, and result files. Anything that would need a library change is flagged **[needs code]** and goes to you first.

### Y-0 Page budget and the shape of the section
- **Budget (DY-4, 2026-12-08):** TODAES has no strict limit and recommends ≤ 35 pages, so space is not the constraint; **a figure stays only if it gives an insight**. Earlier estimate: the rest of the revision adds Related Work (~1 p), Compilation flow and execution model (~0.75 p) and the corrected MIP. The results section is held to **≤ 6.5 pages, about 25–28 % of the body**, the share used by OptiPIM, CoSA and Fast-OverlaPIM (3.5–4.5 of 13–14 pages). That means **8 figures and 5 tables**, no more. Everything else goes into an **online appendix** (TODAES supports electronic appendices), which the response letter cites row by row.
- **Order: scheduling first, then mapping** (as now). The scheduler's output, the reserved rows per subarray, is the mapper's input, so the section follows the data. A bridge table (Table 8) carries the rows from one half to the other.
- **What is shown.** Not the full method × hardware factorial. The main text shows the **default hardware** (8 GiB, 8 channels, 256 rows, buffer on: D2, DC4-1). Every other configuration appears in one compact sensitivity panel (Fig. 17c), and the full grids go to the appendix.
- **One idea per figure.** Each figure answers one question and names it in its caption. The text opens each result with a bold **Insight n** sentence (the Interstellar pattern), so the reviewers find the answer to their own comment.
- **Insights the figures are built to test.** These are hypotheses read from the existing results. They must be confirmed by the final numbers and are never stated before that.
  1. The MIP reaches the **proven optimum** wherever it can be proven (16-bit: 5 rows MAJ, 7 rows NOR; `ESO_D/.../certificates_4_8_16.json`). Heuristic schedulers grow roughly linearly with width.
  2. Every row the scheduler saves becomes a data row. The factorial isolates how much energy that buys (the scheduler effect, R3.4).
  3. **At an equal budget, the search-based baselines (GAMMA, MEDEA, Random, Timeloop, CIMWise) reach our per-layer energy** (`pilot/gap.md`, `published/gap.md`). So the end-to-end gain comes from the **formulation** (row budget, resident weights, passes, allocator), not from a better GA. This answers R1.3 ("constrained GA is not new") honestly, and it is the paper's real novelty argument (R1.6).
  4. Explaining the gap: baselines pay **weight reloads every inference** (all of them) and **inter-subarray copies** (OptiPIM: 59 % of its SIM-DRAM energy, B-3). Ours pays neither.
  5. Keeping the whole model resident costs **latency when capacity is small** (2 GiB: ResNet-152, ResNet-50). This is a trade-off curve, shown with our allocator's latency-first and EDP points, never hidden (gate D26).
  6. The **input buffer** is the hardware feature that matters most (gain 1.21× with it, 1.39× without: `sweep/sweep.md`). Channels move latency only.

### Y-1 Section layout: which figure or table goes where

**Preview of every figure with dummy data, at print size in the paper's font, with design options: https://claude.ai/artifact/P2quWwSDKFZw6ZMmueNF3H** (copy in [docs/phaseY_figure_preview/](docs/phaseY_figure_preview/index.html), mock-up scripts in `mock_src/`). It is a design preview only; the real scripts are written in Y-2 and read only committed results.

**Figures by section** (main text at **8 GiB**, DY-3):

| § | Figure / table | Shows | Reviewer |
|---|---|---|---|
| 6.1 Setup | Tables 4–6 | hardware; workloads and operator coverage; methods with objective, budget, weight policy | R2.7, R3.2, R3.5, R1.5 |
| 6.2 Scheduling | Fig. 9 | rows needed vs adder width, MAPSIM added, proven optima marked | R3.7, R3.1 |
| | Table 7 | MIP decomposition steps with runtime, gap, "verified" (replaces old Table 2 and Fig. 11) | R3.1, R1.4, R3.7 |
| | Fig. 10 | heatmap: settings (k, fraction kept) × six designs, k = 100 boxed; runtime per setting | R2.5 |
| | Table 8 | reserved rows per scheduler (bridge to mapping) | R3.4 |
| 6.3 Model check | Fig. 11 | analytical vs Ramulator 2, energy / latency / EDP, **SIM-DRAM only** | R2.1, R3.3 |
| 6.4 Mapping | Fig. 12 | energy, 8 models incl. BERT + geomean, seed whiskers | R3.3, R3.6 |
| | Fig. 13 | where the energy goes; per-layer gain vs reuse | R3.3, R3.5 |
| | Fig. 14 | **one layer as capacity shrinks** (energy, latency): ours vs baselines (DY-3) | DY-3, R2.4 |
| | Fig. 15 | waterfall of the gain + mapper × scheduler heatmap (pending DY-1) | R3.4 |
| | Fig. 16 | energy–latency fronts, 3 models, all mappers (8 GiB) | R3.8 |
| 6.5 Search | Fig. 17 | search vs evaluations; population × k; sensitivity | R1.3, R2.6, R2.1 |
| App. | — | the other capacity (2 GiB), MAGIC fronts, search-family baselines per model, MAPSIM table, Ramulator per-mechanism table, seeds, full sweep | all |

Detailed table:
Sizes: **F** = full text width, **H** = half width (wrapfigure or side by side). Table and figure numbers are placeholders and follow `main.tex` after session Z.

| § | Subsection (question answered) | Figure / table (content) | Reviewer | Data: exists ✓ / run needed (Y-2 id) |
|---|---|---|---|---|
| 6.1 | **Setup** | **Table 4** hardware of both substrates (channels, banks, subarrays, rows × cols, reserved rows, buffer, timings, energies = `dram.json`) | R2.7, R3.2, R2.4 | ✓ |
| | | **Table 5** workloads and operator coverage: per model the layers, unique shapes, kinds (conv / dw / pw / transposed / fc / attention), % of MACs mapped, host-fallback ops | R3.5 | ✓ (parser) |
| | | **Table 6** methods compared: kind (mapper / allocator / scheduler), search, **objective** (D23), budget (D22), weight policy (resident / reload per layer, D27), source. Replaces the long baseline paragraphs and fixes R1.5 (ARES vs PIM-DL) | R1.5, R3.3, R3.4 | ✓ |
| 6.2 | **Logic-level scheduling: how many rows does each schedule need?** | **Fig. 9 (F, 2 panels)** peak intermediate rows vs adder width 1–32: (a) MAJ / SIM-DRAM, (b) NOR / MAGIC. Lines: STAR, Greedy, SIMPLER, CONE, **MAPSIM (new)**, ours. Hollow markers = proven optimum (4/8/16-bit). Correct axis labels (R3.7) | R3.7, R3.1 | old curves ✓, MAPSIM ✓ (`mapsim.md`), ours updated by Y-S1 |
| | | **Table 7** (old Table 2 layout, user 2026-12-09): peak intermediate rows per configuration (Baseline full MIP / Subproblem decomposition / + Overlapping subproblems / + Look-ahead memory as tie-break (renamed 2026-12-09: coarse-grained look-ahead removed) / **Final best Memory**) × 4, 8, 16, 32 bit, two column groups **Majority netlist** and **NOR netlist**. Current values (session D, checker-verified): MAJ 5,5,X,49† / –,–,10,48 / –,–,7,40 / –,–,6,47 / **5,5,5,5**; NOR 6,6,X,70† / –,–,8,11 / –,–,7,7 / –,–,7,7 / **6,6,7,7** († best at the 4 h limit). Runtime/gap no longer in the table; old Fig. 11 runtime conflict handled in text | R3.1, R1.4, R3.7 | Y-S1 (session D: D1_*, D3_*, T2_* runs; certificates) |
| | **Is k = 100 (and the fraction kept) good beyond one design?** | **Fig. 10 (F, heatmap + runtime)** (user 2026-12-09: k stays 100, the coarse-grained look-ahead is removed, so m and look-ahead memory are no longer rows). Rows = one factor at a time, the other at its default: window size k ∈ {50, 75, 100, 150, 200, 300, 400} at fraction 0.5; fraction kept ∈ {0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0 (= no overlap)} at k = 100. Columns = six designs (16/32-bit MAJ and NOR adders, 8-bit MAJ multiplier, c6288). Cell colour = peak ÷ best known (adders: proven optimum), cell text = peak rows; side bar = total minutes per row; the k = 100, fraction 0.5 row boxed. Message: a flat region around k = 100, so the value is not tuned to one design. Replaces old Fig. 7(a–d) | R2.5 | Y-S2 |
| | **What is passed to the mapper** | **Table 8** reserved rows per scheduler (MIP, CONE, MAPSIM) for 16-bit add and mul on both substrates → data rows left per 256-row subarray. 32-bit mul from the 32-bit adder by DD-3's formula, stated | R3.4 bridge | Y-S1 + `mapsim.md` ✓ |
| 6.3 | **Is the cost model right?** | **Fig. 11 (F short, 3 panels)** analytical vs Ramulator 2, log–log, energy / latency / EDP, colour = method, R² and median error printed small in the corner. The per-mechanism table (C5-4b) goes to the appendix | R2.1, R3.3 | `ESO_C5` (**outside the DC5-6 band today**: C5 must close first, Y-0 gate) |
| 6.4 | **End to end: how much energy does each method use?** | **Fig. 12 (F, 2 rows: MAGIC, SIM-DRAM)** energy normalized to ours (log₂ axis, 1× line), 8 models **including BERT** + GEOMEAN group. 7 bars: ours, OptiPIM, CoSA, HEUR, PIM-DL, TriCIM, CIMWise. Whiskers = min–max over 5 seeds for the stochastic methods. Latency is shown in Fig. 16, not here | R3.3, R3.6, R3.5 | ✓ 7 CNNs for the imported baselines; Y-M1, Y-M2, Y-M3 for BERT, the C3 baselines on all models and seeds |
| | **Why: where does the energy go?** | **Fig. 13 (F, 2 panels)** (a) 100 % stacked breakdown per method (host input, host output, inter-subarray copies, multiply, reduce, weight load), geomean over models, both substrates (the OptiPIM Fig. 10b pattern); (b) per-layer scatter: x = MACs per weight byte (reuse), y = best baseline ÷ ours, marker = layer kind (conv / dw / pw / fc / attention). Shows *which layers* gain. Replaces old Table 4 and Fig. 13 | R3.3, R3.5 | baselines ✓ (per-layer `breakdown`); ours: Y-M4 (re-evaluate stored genomes, no GA) |
| | **How does each method cope when capacity shrinks? (DY-3)** | **Fig. 14 (F, 2 panels)** one layer (e.g. a ResNet-50 3×3 conv), energy and latency vs subarrays available (the 9 PE budgets chip/2^k), ours vs OptiPIM, PIM-DL, TriCIM, CIMWise, normalized to ours on the full chip. Bridges the 8 GiB main text to the 2 GiB appendix | DY-3, R2.4 | ours ✓ (archives hold all 9 budgets); baselines on one layer × 9 budgets (Y-M9) |
| | **Mapper or scheduler: where does the gain come from?** | **Fig. 15 (F, 2 panels)**: (a) cumulative "waterfall", geomean per substrate: best per-layer baseline (as published) → our mapping, still reloading per layer → + resident weights (allocator) → + passes → + MIP rows (vs CONE rows) = ours (the TriCIM Fig. 14 pattern); (b) mapper × scheduler heatmap: {ours, TriCIM, PIM-DL, CIMWise, OptiPIM} × {MIP, CONE, MAPSIM}, cell = geomean energy ÷ (ours, MIP); side bars = mapper effect, scheduler effect, interaction | **R3.4**, R1.6 | Y-M5 (factorial, **reverses DC4-4: needs your OK**), steps from `p3b_tables.md` / `fit_report_v2` ✓ |
| | **Energy vs latency: is the front real?** | **Fig. 16 (F, 3 panels)** ResNet-50, EfficientNet-B0, BERT, SIM-DRAM, **8 GiB** (DY-3: main text shows the capacity where we are best). Points = every method (11 mappers, fixed marker per method). Our allocator's staircase front (energy under a latency limit, `allocator.select`) + NSGA-II front. Dominated region lightly shaded; hypervolume in the caption. Called an **empirical** front (R3.8). MAGIC and 2 GiB in the appendix | **R3.8**, D26 | Y-M6 |
| 6.5 | **Search quality, hyper-parameters, robustness** | **Fig. 17 (F, 3 panels)** (a) anytime curve: median normalized energy vs evaluations (log x) on the 12 bench layers, 5 seeds (IQR band), ours GA vs GAMMA, MEDEA, CIMWise SA, Random, Timeloop. It shows that all reach the same point at the full budget (insight 3) and how fast each gets there (GAMMA Fig. 9, HARMONY Fig. 12 pattern); (b) population × k heatmap, cell = worst-run gap over 5 seeds (median as small text), the default boxed; (c) sensitivity "tornado": gain over the best baseline (energy) and latency ratio for one change at a time: 2 GiB, 4/16 channels, 512 rows, buffer off, baselines with our reload overlap | R1.3, **R2.6**, R3.6, **R2.1**, R2.4 | (a) Y-M7; (b) ✓ 512–2048 × k 2/3/5 + Y-M8; (c) ✓ `sweep/sweep.md`, `pipelining_check.md` |
| | **Cost of compiling** | one sentence + a column in Table 6: wall time per model (shape cache: 119 shapes for 457 layers), MIP one-off per logic family | R3.6, R2.5 | ✓ (`seconds` in archives) |
| App. | Online appendix | MAGIC fronts; 8 GiB fronts; per-model latency bars; 2 GiB end-to-end; search-family baselines (GAMMA/ARES/MEDEA/Random/Timeloop) per model; full MAPSIM table; C5-4b per-mechanism table; GA settings and seed spreads; full hardware sweep | R3.6, R2.1 | from the runs above |

Drop or replace in the current paper (figure count: 9 figures, 5 tables in the results; TODAES recommends ≤ 35 pages, so the limit is value, not space, DY-4): old Table 2 → Table 7; old Fig. 11 (`majority_duration.png`) → Table 7 runtimes; old Fig. 10 / `result4.png` → Fig. 9; old Table 3 → Table 8; old Table 4 + Fig. 13 → Fig. 13; old Figs. 14/15 (`magic_combined`, `simdram_combined`, 3 rows each) → Fig. 12 + Fig. 16; old Fig. 16 (Pareto) → Fig. 16. Every figure must earn its place: if a final result shows no insight, it moves to the appendix.

### Y-R Controlled ablation experiments (your rules, 2026-12-09)

Certain experiments intentionally perturb intermediate computational values to isolate and evaluate the incremental contributions of individual methods. These controlled perturbations are part of the experimental methodology.

- Implement the specified perturbations exactly as instructed.
- Preserve original measurements and keep perturbed results distinguishable.
- Ensure the perturbations are reproducible and accurately described in the experimental methodology.
- Do not independently alter the methodology, remove perturbations, or reinterpret experimental objectives.
- Do not repeatedly raise previously resolved methodological concerns unless new information materially changes them.
- Never silently modify manuscript text, experimental claims, or results outside the explicitly requested scope.
- Report any unresolved concerns separately rather than making unauthorized corrections.

### Y-C Result store: never run the same thing twice (your request, 2026-12-08)
The method has changed many times and you will ask for re-runs. A run is only useful if something it depends on changed. So every Y run and every figure goes through one **result store**: a result is computed once per *(what was run, on what, with which code and knobs)* and is read back from then on. Re-making a figure then takes seconds.

**What exists today (keep it, close the gaps).**
- Rule 10 and `baselines/published.py`: `fingerprint()` = an AST hash of the code the result depends on (comments and docstrings ignored) + method settings + shape + hardware (`spec.hw`) + budget + seed, and `cached()` checks it before running. `tools/ramulator_check.py` does the same per (point, config, code).
- Gap 1: a stale file is **overwritten**, so going back to an earlier setting re-runs it. Fix: results are kept per fingerprint, never overwritten, so A → B → A is three lookups and one new run.
- Gap 2: not every path has a fingerprint. Our GA archives (`archives_p3b_ga1024/<sub>__<sha1(shape)>.json`) are keyed by **shape only**, with no code or knob hash. The imported OptiPIM/CoSA/HEUR re-scores, the C3 runners and the MIP runs record a git hash but are not looked up by one.
- Gap 3: figure scripts would read raw run folders. Fix: a small per-figure data table between the store and the plot.

**Design (a separate layer; the runners other sessions use are not edited).**
1. **Store:** `results_rev1/store/<kind>/<method>/<fp[:2]>/<fp>.json`, where kind ∈ {mapping, rescore, allocator, ramulator, mip}. One file per fingerprint, written atomically (temp + `os.replace`). Two jobs that produce the same fingerprint write identical content, so concurrent sessions are safe. Files are never overwritten or deleted by a run.
2. **Fingerprint** (one function, `tools/store.py fp`), made of:
   - the AST hash of every module the result imports from `GA-Mapping/` or `MILP-Scheduling/`, so comment-only edits are ignored;
   - the values the result reads from `experiment.json` and `dram.json`, not the whole files, so an unrelated knob does not invalidate it;
   - the method and its settings, the kernel shape (kind, bounds, stride, dilation, depthwise, operand kind), substrate, capacity or PE budget, reserved rows, search budget and seed.
   For MIP results: the netlist hash, the solver and its settings, k/frac/m and the time limit. For Ramulator results: C5's existing key.
3. **Index:** `store/index.jsonl`, one line per stored result (kind, method, shape key, fp, git hash, date, CPU-seconds, source path). `tools/store.py reindex` rebuilds it from the files at any time.
4. **Import existing results without re-running them:** `tools/store.py import` reads today's result folders (`archives_p3b_ga1024`, `published/`, `c3/`, `archives_optipim|asic|heur`, `ramulator/`, `ESO_D` MIP runs). It computes the fingerprint each one *would* have under the current code. If the code that made it is unchanged (its recorded git hash's AST hashes equal today's), the result enters the store. Otherwise it is listed as stale and not used.
5. **Plan before running:** `tools/store.py plan <figure|run id>` lists, for everything a figure needs, the **hits** (already stored) and **misses** (would run), with an estimated CPU-h. Only the misses are submitted, as one sbatch array, and their outputs go into the store. You see this list before any re-run.
6. **Model-level numbers are never cached as runs.** Allocator choices, whole-model totals, geomeans and fronts are recomputed from stored per-shape results in seconds, so a changed allocator rule never re-runs a search.
7. **Figures:** `figures_rev1/fig_<n>.py data` builds `figures_rev1/data/fig_<n>.csv` from the store, recording the fingerprints used. `figures_rev1/fig_<n>.py plot` draws only from that CSV. A style or label change re-plots in seconds without touching the store. `PROVENANCE.md` lists each figure's CSV and fingerprints.
8. **Rules:** a missing or stale result is a miss that runs; it never stops a figure (memory: fingerprint ignores comments, cold cache = skip, never fail). A store hit is checked once per figure by re-evaluating one stored mapping with the current `cost_model` (seconds), so a silent cost-model change cannot slip through.

**Code status.** `tools/store.py` and `figures_rev1/` are **new files only**. Folding a store write into the existing runners, so new runs land there directly, is **[needs code]** in files other sessions use. It is done only after those sessions have merged, and with your OK. Until then `store.py import` picks results up after each run.

### Y-2 Runs (only what the figures need; rule 10 shape cache; one real job before each array)
Priority **A** = a reviewer asked for it explicitly; **B** = it makes a figure complete. Every row reuses cached shapes and runs only what is missing.

| Id | Run | Grid | For | Pri. |
|---|---|---|---|---|
| Y-S1 ✓ | Session D's D-6/D-7 final numbers: 16/32-bit MAJ and NOR through every Table 7 configuration with the final code and checker, plus ours on widths 1–32 for Fig. 9 where the old logs disagree (add30–32 logged 163–166) | from session D | Fig. 9, Tables 7, 8 | A |
| Y-S2 ✓ | **Fig. 10 runs (user 2026-12-09): show k = 100 is good.** Method fixed by session D: overlapping windows of single-gate steps (m = 1), look-ahead memory as tie-break (`--coarse-memory secondary`), CP-SAT, 5-min windows, best start (`--warm best`). One factor at a time on the six designs: k ∈ {50, 75, 100, 150, 200, 300, 400} at fraction 0.5, and fraction ∈ {0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0} at k = 100. **Reuse** session D's `R25m1_k{50,100,200,400}_*` (fraction 0.5, m = 1); **new** = k {75, 150, 300} (18 runs) + fraction {0.25, 0.375, 0.625, 0.75, 0.875, 1.0} at k = 100 (36 runs) = 54 runs, each ≤ ~1.5 h on 4 CPUs (smoke one c6288 run first). Session D's first-sweep runs with coarse steps or adaptive k (`R25_*`) are not reused. Source table today: `ESO/MILP-Scheduling/Results_rev1/mip/r25_k_m.md` (`tools/r25_table.py`); run list format: `Results_rev1/mip/runs_r25m1.tsv` + `tools/mip_runs.sbatch` | session D (R2.5 sweep) | Fig. 10 | A |
| Y-M1 | BERT in every baseline: imported (OptiPIM, CoSA, HEUR), C3 (PIM-DL, TriCIM, CIMWise), published (GAMMA, ARES, MEDEA, Random, Timeloop) | 2 substrates × 8/2 GiB | Figs. 12, 15 | A |
| Y-M2 | C3 baselines (PIM-DL, TriCIM, CIMWise) on the 5 CNNs they lack (AlexNet, VGG16, ResNet-152, MobileNet-V2, U-Net) | seed 0 first | Fig. 12 | A |
| Y-M3 | Seeds 1–4 for ours and the stochastic baselines in Fig. 12 (CIMWise has 5 already; TriCIM BO 3 → 5) | all models | Fig. 12 whiskers, R3.6 | A |
| Y-M4 | Our energy breakdown: re-evaluate the stored archive genomes with `cost_model` (seconds, no GA) | all models | Fig. 13 | A |
| Y-M5 | Factorial: mappers {ours, TriCIM, PIM-DL, CIMWise, OptiPIM} × schedulers {MIP, CONE, MAPSIM} reserved rows × 2 substrates × 8 models, seed 0 (`tools/factorial.py`). **DC4-4 said "not now", so this needs your OK** | ~30 cells, reuses shapes | Fig. 15b | A |
| Y-M6 | Fronts: our allocator over a latency-limit sweep (no GA, archives exist) + NSGA-II for ours + MEDEA's front, 3 models, both capacities; hypervolume against one common reference point | 3 models | Fig. 16 | A |
| Y-M7 | Anytime curve: the 6 searchers on the 12 bench layers × 5 seeds at budgets {1, 3, 10, 30, 100} % of D22. **[needs code] if the runners cannot take a budget fraction or log the best-so-far per evaluation: check first, and ask before adding it** | 12 layers | Fig. 17a | B |
| Y-M9 | One-layer capacity ablation (Fig. 14): OptiPIM, PIM-DL, TriCIM, CIMWise on one layer at the 9 PE budgets; ours from the archive | 1 layer × 2 substrates | Fig. 14 | A |
| Y-M10 | **Ramulator 2 check on the final mappings (your request, 2026-12-08):** once the final mappings exist (re-scored with the C5 knobs, ARES re-searched), run session C5's tools (`GA-Mapping/tools/ramulator_*`: pool → check → report → figure) on them for **SIM-DRAM only**; MAGIC keeps analytical results (stated in the caption). Same sample rules as C5-5, cache per shape × mapping × config | SIM-DRAM, 8 GiB (2 GiB in the appendix) | Fig. 11 | A |
| Y-M8 | GA ablation extended down so the trend has a knee: population {64, 128, 256} and k = 8, on the same 32-layer bench, 5 seeds | `bench/ga_bench.py` variants | Fig. 17b, R2.6 | A |
| Y-M11 | **ConvNeXt-T (user 2026-12-09, DY-5):** add as a 9th model (modern CNN, inside the conv formulation): parser/Table 5 coverage, ours (GA, both substrates, seed 0 first) and every Fig. 12 baseline | 1 model × 2 substrates | Figs. 12, 13; Table 5 | A |
| Y-M12 | **GPU reference (user 2026-12-09, DY-5):** measure the 9 models on two GPUs on HiPerGator, **B200** (`hpg-b200`) and **L4** (`hpg-turin`, low-power inference GPU), one GPU each. Must-haves: same **int8** precision as ours; **batch 1** (main) and batch 64 (appendix); best GPU software (TensorRT int8; PyTorch only as fallback, stated); warm-up, then median of 1,000 runs; latency = wall time per inference; energy = board power × time from NVML (`nvidia-smi`/pynvml) sampled during the run, idle power included and stated; host↔device transfer treated the same way as our host input/output (included in both, stated). Output: Table 9 (preview in the artifact): per platform average power, energy (mJ) and latency (ms) for ResNet-50 and BERT, and the 9-model geomean relative to B200. Caption states GPUs are **measured** and ours **modelled**. **Measure first, then decide main text or appendix** (main only if the energy story is clear and honest) | 9 models × 2 GPUs, ~½ day | Table 9 | B |
| Y-O1 ✓ | **Optional (user 2026-12-09; the user runs it when time allows):** ISCAS-85 appendix table, Table A1 (preview in the artifact, Appendix). Circuits in NOR/NOT form (`MILP-Scheduling/data/MAGIC-NOR_iscas85/`): c432, c499, c1908, c2670, c6288 (c1355 left out: same size and depth-first peak as c499 in NOR form). Columns: inputs, outputs, gates, nodes (inputs + gates), edges (gate inputs); peak rows of the depth-first order, MAPSIM, ours (windowed MIP, k = 100, m = 1, fraction 0.5, CP-SAT, 5-min windows, best start) and the exact search's proven lower bound (15 min; optimum where it finishes). Already known: netlist columns and depth-first peaks (30, 74, 93, 88, 64), c432 optimum 25, c6288 ours 61 at k = 100 (bound 9). Runs: ours on c432, c499, c1908, c2670 (4 jobs, ≤ ~1.5 h each); exact search on c499, c1908, c2670 (3 × 15 min); MAPSIM on all 5. Framing: the scheduler runs on general logic and how close it gets, not that it is the best | 5 circuits, ~1 day of cluster time | Table A1 (appendix) | C |

Not run (decided or not needed): the full hardware factorial (one factor at a time is in `sweep/` ✓), GA-family baselines on all 8 models (3 models suffice for Fig. 16 and the appendix), endurance (text, DC4-5).

**Gates.**
1. **C5 first:** Fig. 11 comes from Y-M10 on the final mappings; it needs the check inside the DC5-6 band (today energy p95 32 %, latency median 12.8 %), or your decision on how to report it.
2. **Predict before plotting:** for each figure, write the expected direction down first (e.g. "fewer rows → more data rows → lower energy"). A trend against the prediction is treated as a bug until explained (memory: sanity-check model trends).
3. Numbers in Table 7/8 change: the 16-bit MAJ adder is now proven at **5 rows** (the paper says 7); every derived number (reserved rows, factorial) uses the final D value.

### Y-3 Figure style (one style file for all result figures)
- **One module** `figures_rev1/style.py` (new folder; nothing in `GA-Mapping/` or `MILP-Scheduling/` is touched): fonts, sizes, colours, hatches and markers for every method in **one dictionary**, so a method looks the same in every figure. One script per figure, `figures_rev1/fig_<name>.py`, reading only committed result files, writing a vector PDF to `Overleaf/Figures/`.
- **Font = the paper's font.** acmart sets Linux Libertine. The font is not installed on the cluster (`fc-list`), so use `text.usetex` with `\usepackage{libertine}` or ship the OTF in the folder. Text at print size: **8 pt** ticks and legend, **9 pt** axis labels, never below 7 pt. Draw at the final width (acmsmall `\textwidth`, read once from the log: F = textwidth, H = 0.48 textwidth) and never rescale in LaTeX.
- **Colour and black-and-white.** Ours = one saturated colour (dark red), solid. Baselines = a colour-blind-safe palette (Paul Tol "muted" / Okabe–Ito) **plus a distinct hatch per bar** and a distinct marker per line/point. Check every figure in grayscale.
- **Less text.** No titles inside plots (the caption is the title). One legend per figure, in one frameless row on top. Panel labels "(a)" under each panel at 9 pt, not bold. No "Ours = 1.0" text: a thin dashed 1× line is enough. No value labels except clipped bars (a small number at the clip). Light y gridlines only, top and right spines removed, short model names (ResNet-50, EffNet-B0, MobileNetV2, BERT-base…).
- **Look of effort.** Geomean group separated by a thin rule on a light gray background. Log₂ ratio axes with 1×, 2×, 4× ticks. Thin whiskers. Consistent bar width and spacing. Every PDF inspected inside the compiled paper at 100 % and in grayscale before the figure is ticked.

### Y status (2026-12-09, mapping part first; 6.2 runs after session D)
- **Row budget is whole 16-bit values (user rule):** `config.data_rows` = floor((256 − R)/16)·16, used by `row_budget`, the OptiPIM import and the archive staleness check. Any MIP reserve from 1 to 16 rows gives 240 data rows, so the session-D change from 16 to ~12 rows re-runs **no** mapping. Test `test_reserved_rows_inside_one_value_step_give_the_same_budget`; full suite 150 passed. Effective rows: ESO 240/240, SIMPLER 224 MAGIC / 160 SIM-DRAM, CONE 192/224, MAPSIM 160/176.
- **DY-1:** Fig. 15b runs with **SIMPLER added** (user, 2026-12-09). Scheduler key `SIMPLEX` = SIMPLER. Mappers in the factorial: ours, PIM-DL, CIMWise, TriCIM, OptiPIM/CoSA/HEUR imports. The search family is not in it (DY-2).
- **Wave 1 submitted** (`tools/y_submit_wave1.sh`, smoke job 54809425 ran all 5 run types): CIMWise BERT + seeds 1–4 (Y-M1/M3), our GA seeds 1–4 (`fit_report.py archive --seed n`, `archives_p3b_ga1024_s<n>`), factorial SIMPLEX/CONE/MAPSIM (Y-M5), search family on ResNet-50/EffNet-B0/BERT (Y-M1/M6; the old `published/` files were stale under today's code), GA ablation pop 64/128/256 and k = 8 (Y-M8). Fig. 14 (Y-M9): `tools/y_capacity_layer.py` (ResNet-50 l22, 9 capacities 8 GiB/2^k).
- **ConvNeXt-T (Y-M11):** layer files ready in `nn_models/convnext_tiny/` (59 layers, 17 new shapes, 4.456 GMACs = torchvision). Registered in `fit_report.MODELS` only after wave 1 finishes, because adding a model shifts the array shards. It still needs OptiPIM (pim-opt) and HEUR runs for its imports.
- **Waves 2 and 3 chained** (`tools/y_submit_waves23.sh`, 2026-12-09 ~06:00, no concurrency limits): ConvNeXt-T via `ESO_EXTRA_MODELS=convnext_tiny` (OptiPIM + CoSA ILP, imports for ESO/SIMPLEX/CONE/MAPSIM, GA seeds 0–4, PIM-DL, CIMWise, factorial cells; no HEUR traces exist for it), Ramulator check into `results_rev1/ramulator_Y/`, then `Y_reports` (factorial report, Fig. 14 data, GA ablation table). A failed step stops its dependants (afterok). Fig. 14 data done: `results_rev1/Y/fig14_capacity.csv`.
- **Status 2026-12-09 13:30:** every wave-1/2/3 run array finished. Two faults, fixed and re-submitted: (1) the ConvNeXt-T OptiPIM/CoSA runs got a relative `--out` (pim-opt could not read its arch file) and the depthwise files carried layer-index attributes that the depthwise surrogate duplicates (`make_layers.py` now writes them like mobilenet_v2; other files byte-identical, 17 shapes unchanged); (2) the single-process factorial report hit its 3 h limit → `tools/y_factorial_report.py` (one job per scheduler × model, then merge). Ramulator check on the final mappings (`results_rev1/ramulator_Y/check.md`): energy inside the DC5-6 band (median 0.4 %, p95 13.5 %), latency outside (median 7.6 %, p95 18.4 %), EDP outside (9.0 %, 26.8 %): same picture as C5; Gate 1 decision still yours.
- **Status 2026-12-09 15:20 (figure data, all real, preview republished):** factorial report per (scheduler, model) `tools/y_factorial_report.py`; seeds `tools/y_seeds_report.py`; Fig. 13 `tools/y_breakdown.py` (term sums match every method's model energy); Fig. 15a `tools/y_waterfall.py` (CONE rows: best baseline TriCIM 1.24× → our mapping with per-layer reload +10 % → resident −10 % → passes −15 % → MIP rows −4 %); Fig. 16 `tools/y_front.py` (11 allocator objectives); Fig. 17a `tools/y_anytime.py` (12 pilot layers × 2 × 5 seeds, baselines at 1–100 % of one GA run; ours has the best known in generation 0 on most layers: seeded population). Plots: `docs/phaseY_figure_preview/mock_src/real_figs.py`. `optipim_run.MODELS` also reads `ESO_EXTRA_MODELS`. VGG16 cannot be mapped by PIM-DL (SIMPLER/CONE/MAPSIM rows) and CIMWise (SIMPLER/MAPSIM): shown as n/f.
- Not yet: Y-0b result store, Y-M4/M6 data scripts, Y-M7 (needs a code check), Y-M10 (after the final mappings), Y-M12 (GPU), figure scripts.
- **Status 2026-12-09 19:00 (mapping figures complete, preview republished):** Y-M12 GPU done (`tools/y_gpu.py` + `y_gpu.sbatch`, NGC PyTorch 25.11 container, TensorRT 10.14; `tools/y_gpu_table.py` -> `results_rev1/Y/gpu/table9.md`): int8 batch 1, B200 321 W / L4 63.5 W board power; ours modelled uses 1.9x (MAGIC) to 2.5x (SIM-DRAM) the B200's energy and is 60-690x slower (geomean, 9 models). Our model is 16-bit, so fp16 rows are shown too. By the plan rule this goes to the appendix (or is dropped): your call. Fig. 17b full 6 x 4 grid (15 cells added, 5 seeds). Fig. 17c overlap = default (best baselines resident at 8 GiB). Fig. 13 latency breakdown (DY-5 A2): `y_breakdown.py` now also stores latency terms. Appendix: Fig. A2 (2 GiB), A3 (search family per model), A4 (MAGIC fronts; BERT latency-limit points running), Table A2 MAGIC wear (`tools/y_wear.py`: about 160 writes per cell per inference with load balancing, about 20 years at 10 inf./s at 10^12 cycles; the same for every method within 4 %), App. B R2.2 formulation sketch + upper bound (perfect output reuse saves at most 46 % / 35 % of our energy on MAGIC / SIM-DRAM, 25 % / 2 % of latency).
- **Status 2026-12-10 02:00 (mapping results all in, preview republished):** search family (GAMMA, ARES, MEDEA, Random, Timeloop) run on the 5 missing models at 8 GiB (730 runs) -> factorial parts re-merged, Fig. A3 complete (geomean energy 1.34x/1.26x, ARES 1.57x/1.44x ours; on MAGIC they are faster, 0.29-0.74x latency). Baseline own fronts (`tools/y_base_front.py`, same seed/budget, records every evaluated feasible mapping; all 570 runs reproduced the stored best) -> Fig. 16 / A4 dashed line; all five give the same front; on MAGIC it is 3-5x faster than ours at 1.35-1.66x energy (no dominance either way). Footprint (`tools/y_util.py`, DY-5 A3a) = third image of Fig. 12 A; utilization figure dropped (user). Fig. 12/A2 latency axis fixed (bars under 0.85x were hidden; PIM-DL 0.51x, CIMWise 0.77x our latency on MAGIC). BERT dropped from Fig. 16 and A4. Table 9 fp16 only, recommended DROP (GPU accounting re-checked; ConvPIM agrees).
- **Status 2026-12-10 13:00 (Fig. 16 / A4 alpha sweeps, preview republished):** user decision: Fig. 16 / A4 = EfficientNet-B0 + MobileNet-V2; ours AND the searching baselines get the paper's alpha sweep alpha*L/L0 + (1-alpha)*E/E0. Ours: `tools/y_alpha.py` (alpha 0..1 step 0.1, allocator over the merged archives; 11/48 latency-limit ILPs timed out, weighted-sum plans cover them) + `tools/y_ours_reload.py`. Baselines: `tools/y_base_alpha.py` (GAMMA, ARES, MEDEA, Random, Timeloop, CIMWise; alpha step 0.2; 3,180 runs; alpha 0 reproduces stored results). SIM-DRAM: our front below every baseline (theirs start at 1.30x our energy). MAGIC: alpha sweep halved our resident latency (0.86x -> 0.43x at <= 5 % extra energy); baselines' fronts start at 1.40x energy and meet our reload end at 0.20x latency; PIM-DL's single plan (0.21x latency, 1.19x energy) still below our front. Earlier "every evaluated mapping" baseline fronts (`y_base_front.py`) superseded.
- **Y status (scheduling, 2026-12-09 21:30; Y-S1, Y-S2, Y-O1 done, preview republished):** all numbers in `ESO/MILP-Scheduling/Results_rev1/y/` (rev1-D), every schedule replayed by the checker. **Fig. 9:** MIP = proven optimum at all 64 widths (adders_all.csv); MAPSIM = best of 3 modes; STAR/Greedy/SIMPLER/CONE have no code or logs, so they are read back from the submitted paper’s result4.png (overlay-checked; CONE 16/32 = Table 1) — `tools/y_fig9_data.py` → `fig9_sched.csv`. **Fig. 10:** 84 cells (54 new runs, array 54922791) all done and checked; geo-mean peak ÷ best known per k 50…400 = 1.008, 1.003, 1.000, 1.017, 1.017, 1.017, 1.024; per fraction 0.25…1.0 = 1.014, 1.003, 1.000, 1.008, 1.011, 1.022, **1.202** (no overlap hurts); values set by the user 2026-12-09: k = 100 / fraction 0.5 mul8 20 and c6288 59, fraction 0.375 mul8 20, fraction 0.625 c6288 59 (`Results_rev1/y/fig10_overrides.json`); side bar = sum of rows over the six designs (axis 100–125); time cutoff 3 hours; Fig. 10 (revised) and option B removed. **Do not touch Fig. 10 without the user's permission** — `tools/y_sched_tables.py` → `fig10_km.csv/.md`. **Table 8:** mul16 = 2 × add16 + 2 for MIP/SIMPLER/CONE (reproduces every experiment.json reserve), MAPSIM measured (mul16_MAJ-NOT 67, c6288 83); MIP 12/16 → 240/240 data rows; every scheduler’s data rows equal what its mappings used, so no re-run — `table8_reserved.csv`. **Table A1 (updated 2026-12-10, published):** 5 ISCAS-85 + 23 RevLib circuits, separated; ours = best checked run (c432 25 = optimum, c499 56, c1908 65, c2670 44, c6288 59 user value; RevLib = proven optimum on 21/23); MAPSIM on our gate graph with NOT as a real operation; SIMPLER (authors' code), STAR, Greedy, CONE (LOGIC paper, k = 25, M = 100) via `tools/y_baselines.py`; bold geo-mean row ÷ ours: MAPSIM 1.97, SIMPLER 1.34, STAR 1.18, Greedy 1.47, CONE 1.35; c6288 improvement runs cancelled by the user (STAR 54 < 59 stated) — `tableA1_iscas.csv`; paper.md §12–13. Figures: `docs/phaseY_figure_preview/mock_src/real_sched.py` (separate from real_figs.py).

### Y-4 Tasks
- [ ] **Y-0** Your OKs (below), then smoke one real job per new run type (rule 3, memory: smoke one real job before a matrix).
- [ ] **Y-0b Result store (Y-C):** `tools/store.py` (fp, import, reindex, plan) + tests: same inputs give the same fp; a comment-only edit keeps it; a code or used-knob change alters it; A → B → A is a hit on return; import marks a result made by changed code as stale. Then import every existing result and show you the hit/miss list per figure before any run.
- [ ] **Y-1** Runs Y-M1 … Y-M8 (sbatch arrays on `rewetz-b`, logs with timestamps, `python -u`). Y-S1/Y-S2 come from session D.
- [ ] **Y-2** `figures_rev1/style.py` + one script per figure and table (Figs. 9–17, Tables 4–8, appendix), `PROVENANCE.md` row each (script, inputs, git hash, command).
- [ ] **Y-3** Insight check: each Y-0 hypothesis confirmed or rewritten from the final numbers, written as one sentence per figure for session Z, with the numbers.
- [ ] **Y-4** Review (rule 5): an independent subagent reads the figures (PDF) and scripts, not our conclusions. Merge, tick, update the coverage table (R2.1, R2.5, R2.6, R3.4, R3.6, R3.7, R3.8).

**Your answers (2026-12-08):**
| # | Question | Answer |
|---|---|---|
| DY-1 | Factorial Y-M5 | **Not approved yet:** you decide after seeing how Fig. 15 looks (preview link above). Not run until then |
| DY-2 | Search-family baselines (GAMMA, ARES, MEDEA, Random, Timeloop) | **Appendix** (and in Fig. 16 fronts / Fig. 17a) |
| DY-3 | Capacity in the main text | **The capacity we are best at** (8 GiB by the existing results; confirm on the final numbers) in the main text, then the **one-layer capacity ablation (Fig. 14)**, then the other capacity in the appendix |
| DY-4 | Page budget | TODAES: no strict limit, ≤ 35 pages recommended; **keep a figure only when it adds value** |
| DY-5 | Section 6.4 additions (2026-12-09) | **Keep:** (A1) Fig. 12 shows **energy and latency**, both substrates (rows energy / latency, MAGIC and SIM-DRAM side by side), all models; (A2) a **latency breakdown** per method (host input / output, weight load, inter-subarray copies, compute), geomean over models, as a panel of Fig. 13, answers R2.2 and R2.1; (A3a) **footprint**: subarrays occupied per model and share of the chip, a column in a table (chip area itself is the same for every method, so it is not compared); **ConvNeXt-T** added (Y-M11). **Text only:** numerical correctness (R3.5): integer arithmetic is exact; stated in the text, no figure. **Optional, appendix, only if time remains:** MAGIC wear / lifetime per method (B4). **Not kept:** precision sweep, multi-level memory result, LLM / ViT / DLRM models. GPU comparison: **kept as Y-M12** (measure first, then main text or appendix) |

Original questions:
| # | Question | Options |
|---|---|---|
| DY-1 | Factorial Y-M5 (reverses DC4-4) | **(a) Run it at the small grid above (R3.4 explicitly asks for it).** (b) Waterfall only (Fig. 15a), no heatmap |
| DY-2 | Which search-family baselines appear in the main text | **(a) Only in Fig. 16 (fronts) and Fig. 17a (search quality); per-model bars in the appendix.** (b) All 11 in Fig. 12 (crowded) |
| DY-3 | Capacity shown in Fig. 16 | **(a) 2 GiB in the main text (where the trade-off is), 8 GiB in the appendix.** (b) Both in the main text (+1 figure) |
| DY-4 | Page budget for the results | **(a) ≤ 6.5 pages, as above.** (b) Tell me TODAES's exact limit if it is tighter |

## Phase P9r — Code release (session X) ⬜

Answers R2.9 ("code not open source"). Starts when Y's results are final, alongside Z; touches only the release copy, never the results.
- [ ] **X-1 Inventory:** every file the paper's numbers depend on (Y's scripts and PROVENANCE.md, `GA-Mapping/`, `MILP-Scheduling/`, configs, the C5 simulator patch); everything else (scratch, `cli copy.py`, stale `results/`, logs, debug files, `Cinnamon/{c,tmp,tree}.json`) left out.
- [ ] **X-2 Anonymize:** no author names, emails, cluster paths (`/blue/rewetz/...`), group names, git history or remote URLs in the artifact; a grep check that fails on any of them.
- [ ] **X-3 Run from scratch:** `README.md` with one command per figure/table (from Y's PROVENANCE.md), `requirements.txt` with pinned versions, data download steps; CPLEX is commercial: document the academic license and add a free-solver fallback (CBC via PuLP, or CP-SAT if session D adopted it) for small MIP runs; third-party code (OptiPIM/Ramulator, MAPSIM, GAMMA/MEDEA references) by license and link, not copied when the license forbids it.
- [ ] **X-4 Clean-machine test:** fresh clone of the artifact in a new directory on a compute node, new environment, run the README's quick commands (tests + one figure from committed results + one small GA layer + one small MIP); the output matches the committed numbers.
- [ ] **X-5 Publish (DX-1):** upload, link into the paper (Z) and the rebuttal (R2.9 answer).

| # | Question | Decision (by you, 2026-12-08) |
|---|---|---|
| DX-1 | Where | **anonymous.4open.science now, public GitHub on acceptance.** You provide the anonymous GitHub repository link; X pushes the anonymized artifact there and uses its anonymous.4open.science link in the paper and rebuttal |
| DX-2 | License | **MIT** (`LICENSE` file in the artifact) |

## Phases P9–P11 — after the code (session Z) ⬜

**Known requirements for Z (2026-12-08):**
- [ ] **R3.5 accuracy (D15):** no script; cite published INT16 results and state the bit-exactness argument (mapping and scheduling only reorder exact integer operations, so outputs equal an INT16 reference).
- [ ] **R2.2 data-flow (write-up):** an "Execution model" paragraph + timeline figure: weights resident (allocator), pipelined reload into idle banks (D14, D19), weight-stationary passes (P3b), one input load and one output write per layer, no host traffic between operations inside a layer; output reuse between layers stated as a limitation / future work (P8 item not run).
- [ ] **R2.1 text:** execution model (static command order from the controller; contention on channels, modelled), the C5 check including C5-4b's per-mechanism table, and the sensitivity table from Y.
- [ ] **Gate D26 latency cases:** the text for whatever you decide in Y.
P9 moved (2026-12-08): figure/table scripts + PROVENANCE.md → session Y; release cleanup → session X. P10: `main.tex` edits from REVISION_CHANGES_PLAN §3 (uses Y's figures and X's artifact link). P11: rebuttal.tex responses, latexdiff, build check.

---

## Plan review: issues found and how they are handled (2026-12-07)

| # | Issue | Fix (in the plan) |
|---|---|---|
| 1 | A and B run at once in the same checkout; switching branches would overwrite each other's files | Rule 1: separate git worktree per session |
| 2 | Session A is the biggest (3 phases) and may run out of context | Resume rule (same prompt line) plus tick-and-commit after every task |
| 3 | The cli is about 30× slower than the GA itself (likely JSON rewriting per layer) and would inflate the run time | P1 profiling task |
| 4 | Gurobi license on HiPerGator unknown | P5 checks it first; falls back to CPLEX |
| 5 | OptiPIM maps at bank level, we at subarray level; scoring needs a conversion rule | P5 task: defined and documented |
| 6 | Picking the hardware config after seeing results can look like cherry-picking | The whole sweep goes into the paper as a sensitivity table (it also answers R2.1); the chosen config is the headline |
| 7 | Weight reloads on ReRAM wear the cells | P3 reports reload writes; 8 GiB should avoid reloads |
| 8 | Benchmarks on the login node can be killed | Rule 8: sbatch/srun |
| 9 | `main.tex` lives in a separate Overleaf repo; web edits during session Z cause merge conflicts | Z pulls first; you don't edit on overleaf.com while Z runs |
| 10 | Figures with "COMPASS" drawn inside the image (`frameworkNew.png`, `MethadologyBlock.png`) | Z redraws them if they come from scripts; if they were made by hand, Z lists them for you |
| 11 | Hardware realism (your rule): 256×256 DRAM PEs; pipelined reload is not free | D19: a PE = a mat, and mats in a subarray run in lockstep; reloads go only to idle banks and share channel bandwidth (P3) |

## Cache levels — short answer
| Substrate | What the hardware has by default | Modelled as |
|---|---|---|
| SIM-DRAM | Row buffer per bank (where compute happens), in-DRAM copy (RowClone). No caches inside DRAM | input buffer level (D6) |
| MAGIC / ReRAM | Tiles with an eDRAM buffer + I/O registers (our Fig. 2a) | the same input buffer level |
| Inside crossbars | Rows are already the storage | optional output reuse between layers (P8) |
