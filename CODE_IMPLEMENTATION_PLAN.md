# COMPASS Revision — Code Implementation Plan (2–3 days)

> **Read the diagram and the table under "How to run".** That is all you need to run this. The rest of the file is the detailed task list each session follows.
> Background: [REVISION_CHANGES_PLAN.md](REVISION_CHANGES_PLAN.md) §6 and [REVIEWER_RESPONSE_PLAN.md](REVIEWER_RESPONSE_PLAN.md). The MIP scheduler stays as it is, apart from a small correctness check (P8).

## How to run (4 sessions, 2 at a time)

```
   DAY 1 ─────────────────────────────── DAY 2 ───────────────────────── DAY 3 ──────────── LATER
   ┌───────────────────────────────────────────────────────┐
   │ A  "GA + model"      P1 → P2 → P3                     │──┐
   │   bugs, benchmark, GA upgrades, weights-in-memory     │  │   ┌─────────────────────────────┐    ┌─────────────────┐
   └───────────────────────────────────────────────────────┘  ├──►│ C  "Baselines + runs"       │───►│ D  "Paper"      │
   ┌─────────────────────────────────┐                        │   │   P6 → P7 → P8              │    │  P9 → P10 → P11 │
   │ B  "Baseline sources"  P4 + P5  │────────────────────────┘   │   baselines, all runs,      │    │  figures, text, │
   │   papers, OptiPIM               │                            │   hardware sweep            │    │  rebuttal       │
   └─────────────────────────────────┘                            └──────────────┬──────────────┘    └─────────────────┘
                                                                                 ▼
                                                                     YOU pick the hardware config
```

| # | Session | Type this in a new Claude session (in `ESO/`) | Start | Your action | Status |
|---|---|---|---|---|---|
| 1 | **A — GA + model** (P1 → P2 → P3) | `Run session A of CODE_IMPLEMENTATION_PLAN.md` | **now** | read the P3 finding and Decision A-7 | ✅ |
| 1 | **B — Baseline sources** (P4 + P5) | `Run session B of CODE_IMPLEMENTATION_PLAN.md` | **now**, alongside A | none | ✅ |
| 1b | **A2 — Weight-stationary passes** (P3b, option B, D20) | the prompt in `prompts/session_A2_option_B.md` | **now** (A and B are ✅) | approve its plan before it codes | ⬜ |
| 2 | **C — Baselines + runs** (P6 → P7 → P8) | `Run session C of CODE_IMPLEMENTATION_PLAN.md` | when A, **A2** and B are ✅ | pick the hardware config from its sweep table | ⬜ |
| 3 | **D — Paper** (P9 → P10 → P11) | `Run session D of CODE_IMPLEMENTATION_PLAN.md` | when C is ✅ | don't edit on overleaf.com while D runs; review the text diff | ⬜ |
| — | **Resume** any session that stopped or ran out of context | the same line again | anytime | none | — |

The snapshot commit is **already done** (tag `pre-rev1`, branch `rev1`, 2026-12-07). Cluster jobs up to 600 CPU-h are pre-approved (D11), so sessions submit them without asking.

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
9. **Hardware must be realistic:** every hardware feature or parameter (capacity, geometry, channels, bandwidth, buffer, in-DRAM copy, write cost, pipelined reload) must exist in a real device or a published design (HBM2E/HBM-PIM, SIMDRAM, RowClone/LISA, ISAAC/PUMA ReRAM tiles). Each one is written into `GA-Mapping/data_config/dram.sources.md` with its citation and value. No invented features. Values stay inside the published ranges, including in the hardware sweep.

### What each session does
| Session | Phases and outputs |
|---|---|
| **A** | **P1:** cost-model bug fixes (input reuse, PE cap, float energies, depthwise/transposed conv), single `cost_model.py`, `bench/ga_bench.py`, Before numbers. **P2:** GA upgrades F1–F14 (including your factor-move mutation), each measured. **P3:** weights in memory (sum of subarrays, knapsack allocator, layer groups + pipelined reload for ours), input buffer, channel contention, BERT attention operands, 2 GiB vs. 8 GiB fit report |
| **B** | **P4:** arXiv papers into `Baseline-Papers/` plus the local prompt for the paywalled ones. **P5:** OptiPIM built on HiPerGator (Route A), or its ILP re-implemented in Python (Route B); its mappings exported and converted to our genome |
| **C** | **P6:** HEUR, CoSA/ASIC, PIM-DL, OptiPIM, Random, all scored by our model under the same rules. **P7:** factorial (mapper × scheduler × substrate × 5 seeds), hardware sweep, GA population/k ablation, NSGA-II fronts, pipelining check, `Results_rev1/SUMMARY.md`. **P8:** ReRAM endurance, MIP checker, 16-bit Table 1 re-runs, k/m rule |
| **D** | **P9:** one script per figure/table + PROVENANCE.md + release cleanup. **P10:** `main.tex` edits (REVISION_CHANGES_PLAN §3) + new name. **P11:** `rebuttal.tex` responses, latexdiff, build check |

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
| B-1 | **Two different papers are called "PIM-DL" (resolved 2026-12-07).** OptiPIM's "PIMDL" baseline (its ref. [65]) is Zhou et al., PACT'21 (bib `pimdlGA`). You uploaded it, and `Baseline-Papers/PIM-DL-PACT21/GUIDE.md` is written. Its GA (3000 generations; swap mutation; position crossover; population size and rates not stated) only places layers onto memory blocks and optimizes execution time. Per-layer layouts come from two dynamic programs (§IV-A/B). So OptiPIM's per-operator GA with a 1-hour cap is OptiPIM's adaptation, and P6's PIM-DL must say which of the two it follows. `Baseline-Papers/PIM-DL/` holds the other paper, Li et al., ASPLOS'24 (an exhaustive search, no GA). Separately, `main.tex` L751 describes the ASPLOS'24 Algorithm 1 but cites `\cite{pimdl}`, which is ARES in `references.bib` (session D) | PIM-DL-PACT21/, PIM-DL/, ARES/ GUIDE.md | P6 PIM-DL baseline, P10 citations |
| B-2 | **OptiPIM runs at bank level, as in its paper.** At subarray level its code fails or misbehaves: (a) 46 layers end without an optimum, 41 of them "infeasible" because of its own variable bounds (IIS = channel/bandwidth chain); (b) it hard-codes 16 PUs per channel, so it spreads each layer over about 1M subarrays. Bank-level mappings are converted by the rule in `Baseline-Papers/OptiPIM/GUIDE.md` ("Bank → subarray"). Subarray-level results are kept as a check | `Results_rev1/optipim/SUMMARY.md` | P6 OptiPIM column |
| B-3 | **Data movement between subarrays for the computation (bank-level conversion, rule 2; revised 2026-12-07 at your request).** A converted column taller than one subarray holds its most-used values in the compute subarray. Every use of any other value is a LISA row copy at its hop distance: [LISA] Table 1, 0.09/0.12/0.17 µJ and 148.5/196.5/260.5 ns per 8 KB row for 1/7/15 hops, now `substrates.majority.LISA_copy` in `dram.json`, `dram.sources.md` §8. Result on SIM-DRAM: copies are **59% of OptiPIM-bank's total energy** (per spread layer median 47%, range 18–78%), 59% for ASIC-bank and 90% for HEUR, and 11% / 18% / 47% of latency. The earlier "median 20%" counted each overflow row once; that count is kept only as `e_intra_once_lower_bound` and is 4.2× smaller. MAGIC has no published copy model: only the 0.0238 pJ/bit cell write is charged, as a lower bound (2% of energy), and its latency is not reported. Worked example: ResNet-50 conv12, in `Baseline-Papers/OptiPIM/GUIDE.md` and a unit test | dram.json, `Results_rev1/optipim/SUMMARY.md` | OptiPIM, ASIC, HEUR scores |
| B-4 | **OptiPIM settings** are as published (its `test.sh`) except `--storage-method 2`, which keeps outputs in the column too (SIMDRAM's rule and ours). OptiPIM keeps its own Gurobi 400 s limit; a run without a proven optimum is recorded as `no_optimal`. Built with Gurobi 11.0.1 (the 12.0.2 module has no C++ API; the paper used 11.0.3) | `optipim_run.py` | — |
| B-5 | **HEUR = OptiPIM's shipped heuristic traces** (`baseline_mappings/heuristic_{1,2}`), matched to our layers by shape: 350 of 457 layers. There are no traces for MobileNet-V2, EfficientNet-B0 or the U-Net transposed convolutions, so session C's `heur.py` rule covers those. These traces keep whole reductions in one column (v up to 1,230 subarrays) | `Results_rev1/optipim_heur/` | P6 HEUR |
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
| R1.1 name | P9/P10 | no | needs D17 | B (sources): `Baseline-Papers/COMPASS-R12/GUIDE.md` (what the other COMPASS does; the collision is name only). Rename: D |
| R1.2, R1.6, R2.8 related work | P4 papers → P10 text | no | — | B (sources): "How it relates to our paper" in COMPASS-R12, MIREDO, Fast-OverlaPIM, PIMSYN GUIDEs; CoSA, OptiPIM, PIM-DL (B-1) GUIDEs. Text: D (P10) |
| R1.3 GA not new | **P2** (factor-move, repair, measured table) | ✅ | — | A: P2 table (bench/ga_bench.py, 9,600+2,560 runs): constraint-directed factor-move repair (F3) cuts the worst run from +19.5% to +3.5%; free factor-move mutation (F2) helps only without repair. Open: paper text (D) |
| R1.4 rolling horizon | P10 text | no | — | |
| R1.5 citation | P10 | no | — | |
| R2.1 idealistic architecture | **P3** (channels, contention, placement) + P7 sensitivity | ✅ | — | A (partial): HBM2E geometry, cited parameters (`data_config/dram.sources.md`), channel-bounded I/O, realistic PE concurrency (Decision A-3), capacity enforced, D19 bank-disjoint reload. Sensitivity sweep: C (P7) |
| R2.2 data-flow | P3 (pipelined reload, groups) + P10 text; P8 output reuse optional | ✅ | — | A (partial): weights resident + layer groups + pipelined reload (`allocator.py`, fit report). Output reuse between layers (P8): open |
| R2.3 MLIR flow | P10 text + figure | no | — | |
| R2.4 one memory level | **P3** input buffer + host level | ✅ | — | A: input buffer level (D6) in `cost_model._move_energy`, on by default; test `test_buffer_charges_unique_bits_on_host_link` |
| R2.5 k, m tuning | P8 minimal (rule + existing logs) | partial | MIP de-prioritized by you. The response will use the rule plus existing runs, not a full grid | |
| R2.6 population / k ablation | **P7** | ✅ | — | Open (C, P7). `bench/ga_bench.py` can run it (add variants) |
| R2.7 ISA / banks | P3 config + P10 table | ✅ | — | B (sources): `SIMDRAM/GUIDE.md` "Facts our revision needs" (bbop ISA Table 1, µOp format, control unit, op counts, bank/subarray organization, one bbop at a time) |
| R2.9 open source | P9 release cleanup | small | needs D5 (from REVISION plan): anonymous artifact | |
| R3.1 MIP | P10 equations + P8 verifier | small | — | |
| R3.2 capacity | **P1/P3** (enforced, 8 or 2 GiB) | ✅ | — | A: per-layer cap + whole-model knapsack (`allocator.py`, `tests/test_allocator.py`); fit report `results_rev1/fit_report.md`. Result: 8 GiB kept (2 GiB fails) |
| R3.3 energy model | **P1** cost model, **P3** weights-in-memory, **P6** shared scoring | ✅ | — | A (partial): one cost model (`cost_model.py`), E_data 3.98 everywhere, breakdown in every result JSON; baselines scored by it: C (P6) |
| R3.4 factorial | **P6 + P7** | ✅ | — | B (partial): OptiPIM, ASIC and HEUR mappings for every layer, scored by `cost_model` (`Results_rev1/optipim*`); factorial: C |
| R3.5 operator coverage | **P1** depthwise/transposed, P3 attention (D12), P10 coverage table | ✅ | accuracy via D15 | A: depthwise (33 layers), transposed conv (4 U-Net layers), attention operands (D12), BERT K/V; tests `test_parsed_depthwise_and_transposed_layers`, `test_attention_operand_charged_per_inference`. Accuracy (D15): D |
| R3.6 reproducibility | **P2** (stop rule, settings logged) + P7 (5 seeds) | ✅ | — | A (partial): seeds and all GA settings written into every result JSON (`ga`, `git`, `wall_seconds`); 10-seed spread in the P2 table; F9 stall rule available (`--stall-generations`). 5-seed runs: C |
| R3.7 Fig. 11 | P8 (D16) + P9 re-plot | partial | needs D16 | |
| R3.8 Pareto | **P2** NSGA-II + **P7** equal budget + all baselines | ✅ | — | A (partial): `run_nsga2` (F12). Fronts at equal budget: C (P7) |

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

## Phase P3b — Weight-stationary passes, option B (session A2) ⬜

Decided 2026-12-07 (D20). Design, equations, estimates and the knob list: `docs/weight_passes_plan.html` sections 3, 4, 6 and 10; write-up material: `paper.md`. Worktree `../ESO_A2`, branch `rev1-A2` from `rev1` (after merging `rev1-A`). Rules 1–9 apply.

- [ ] First: write a detailed task plan into this section (files, functions, tests, runs, acceptance numbers) and get the user's approval before coding.
- [ ] Cost model: L3 for N, P, Q (K, P for GEMM); T = N3·P3·Q3. T = 1 reproduces today's numbers exactly (unit test). Moving a factor from L2 to L3 keeps energy, divides crossbars and weight copies by it, multiplies passes by it (unit tests).
- [ ] Encoding and GA: N, P, Q genes index 4-factor tuples; repair moves an L2 factor of N/P/Q into L3 on a crossbar-limit violation. Re-run `bench/ga_bench.py` in the larger space.
- [ ] Archive (energy, crossbars, latency) and allocator: minimise energy within the capacity, then latency at that energy; groups with pipelined reload stay as the fallback.
- [ ] Knobs (plan page §10): capacity (GiB), passes on/off, max T, fixed vs searched T, allocator objective, reserved rows, and the existing hardware/energy fields; one place holds them and every result file records them.
- [ ] In-bank copy-write time for weight swaps (fallback path): model it with a cited write rate.
- [ ] Re-run archives and the fit report at 8 and 2 GiB; replace the estimates in `paper.md` §7 and the plan page with measured numbers.
- [ ] Hand-off to session C: baseline converters express each baseline's own temporal loops in L3; every method uses the same allocator.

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

## Phase P6 — Baselines scored by our model (session C) ⬜

- [ ] First: re-score every baseline result from P5 with the current `cost_model` (per-column compute energies, merge `9e30647`); see the warning at the top.

Every method's mappings are scored by `cost_model.py` under the same weights-in-memory rules. Baselines optimize their own published objective; budgets are equal; reloads are sequential (D14).

| Baseline | How | It optimizes | File |
|---|---|---|---|
| HEUR (HBM-PIM) | deterministic weight-parallel tiling | a rule | `baselines/heur.py` |
| ASIC / CoSA | OptiPIM repo's ASIC mode, else our GA with the CoSA cost (no PIM layout or reuse terms) | utilization + traffic | `baselines/cosa.py` |
| PIM-DL | OptiPIM's pre-searched results, else random enumeration capped at equal time | latency | `baselines/pimdl.py` |
| OptiPIM | P5 | latency (ILP) | `baselines/import_optipim.py` |
| Random | uniform feasible samples, equal evaluations | — | `baselines/random_map.py` |
| **Ours** | P2 GA + P3 allocator + pipelined reload | energy | — |

- [ ] Delete the re-weighted branches in `pum_milp_objective` (`milp_analytical.py:280-310`). Smoke-test 1 layer × all methods, checked by hand.

| Baseline | Old (re-weighted GA) | New (real policy, our model) |
|---|---|---|
| HEUR | | |
| ASIC | | |
| PIM-DL | | |
| OptiPIM | missing | |

## Phase P7 — Full runs (session C) ⬜

| Run | Grid | Output |
|---|---|---|
| Factorial (R3.4) | 6 mappers × {MIP-ours, CONE} × {MAGIC, SIM-DRAM} × 8 models × 5 seeds | `Results_rev1/factorial.csv` + decomposition table |
| Hardware sweep | {2, 8} GiB × channels {4,8,16} × rows {256,512} × buffer on/off | our gain vs. the best baseline per configuration → **you pick** |
| Pipelining check (D14) | baselines with and without pipelined reload | one column |
| GA ablation (R2.6) | population {64…512} × k {2,3,5,8} × 5 seeds × 12 layers | figure data |
| Front (R3.8) | NSGA-II, all mappers, 3 models, equal budget | hypervolume table |

- [ ] One-layer smoke job before each array; shard with `--shard i/n` on `rewetz-b`. Write `Results_rev1/SUMMARY.md` with one table per run.

## Phase P8 — Optional (session C) ⬜
- [ ] ReRAM endurance: writes per row per inference; lifetime with and without rotating the freed rows.
- [ ] MIP: `z` binary + `verify_schedule()` on all stored schedules (R3.1). D16a: 16-bit decomposition re-runs for Table 1. The rule-based k/m from netlist statistics, checked against existing logs (R2.5).
- [ ] Output reuse between layers, if the layouts match (R2.2).

## Phases P9–P11 — after the code (session D) ⬜
P9: one script per figure and table, plus PROVENANCE.md and release cleanup. P10: `main.tex` edits from REVISION_CHANGES_PLAN §3. P11: rebuttal.tex responses, latexdiff, build check.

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
| 9 | `main.tex` lives in a separate Overleaf repo; web edits during session D cause merge conflicts | D pulls first; you don't edit on overleaf.com while D runs |
| 10 | Figures with "COMPASS" drawn inside the image (`frameworkNew.png`, `MethadologyBlock.png`) | D redraws them if they come from scripts; if they were made by hand, D lists them for you |
| 11 | Hardware realism (your rule): 256×256 DRAM PEs; pipelined reload is not free | D19: a PE = a mat, and mats in a subarray run in lockstep; reloads go only to idle banks and share channel bandwidth (P3) |

## Cache levels — short answer
| Substrate | What the hardware has by default | Modelled as |
|---|---|---|
| SIM-DRAM | Row buffer per bank (where compute happens), in-DRAM copy (RowClone). No caches inside DRAM | input buffer level (D6) |
| MAGIC / ReRAM | Tiles with an eDRAM buffer + I/O registers (our Fig. 2a) | the same input buffer level |
| Inside crossbars | Rows are already the storage | optional output reuse between layers (P8) |
