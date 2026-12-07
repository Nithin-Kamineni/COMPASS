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
| 1 | **A — GA + model** (P1 → P2 → P3) | `Run session A of CODE_IMPLEMENTATION_PLAN.md` | **now** | none | ⬜ |
| 1 | **B — Baseline sources** (P4 + P5) | `Run session B of CODE_IMPLEMENTATION_PLAN.md` | **now**, alongside A | run the local paper prompt (§P4) on your PC; give a Gurobi license only if B asks | ⬜ |
| 2 | **C — Baselines + runs** (P6 → P7 → P8) | `Run session C of CODE_IMPLEMENTATION_PLAN.md` | when A **and** B are ✅ | pick the hardware config from its sweep table | ⬜ |
| 3 | **D — Paper** (P9 → P10 → P11) | `Run session D of CODE_IMPLEMENTATION_PLAN.md` | when C is ✅ | don't edit on overleaf.com while D runs; review the text diff | ⬜ |
| — | **Resume** any session that stopped or ran out of context | the same line again | anytime | none | — |

The snapshot commit is **already done** (tag `pre-rev1`, branch `rev1`, 2026-12-07). Cluster jobs up to 600 CPU-h are pre-approved (D11), so sessions submit them without asking.

### Rules every session follows (correctness is not traded for speed)
1. **Own worktree, branch and commits:** A and B run at the same time, so they must not share a checkout. Each session works in its own git worktree, `git worktree add ../ESO_<X> -b rev1/<X> rev1` (or re-enters it if it exists), commits after every ticked task, and merges into `rev1` only when its tests pass. Ticks and table entries go into **this file in the main checkout** (`/blue/rewetz/vkamineni/Projects/ESO/CODE_IMPLEMENTATION_PLAN.md`), so progress is visible to every session.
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

### Open
| # | Question (plain words) | Options | My recommendation |
|---|---|---|---|
| **D19** | **Realistic PE size for SIM-DRAM.** The paper uses 256×256 "subarrays" for both technologies. That is realistic for ReRAM crossbars (ISAAC/PUMA use 128×128) but **not for DRAM**: a real DRAM subarray has about 512 rows, and a row is 1–8 KB wide (8K–65K columns), and SIMDRAM computes across the whole row. | a) keep 256×256 for both (as in the paper) · b) MAGIC 256×256; SIM-DRAM realistic subarrays (512 rows × 8192 columns, HBM2E 1 KB page), same 8 GiB total · c) include both in the hardware sweep and decide from the results | **b**, with (a) as one row in the sweep. A reviewer who checks hardware realism (R2.1, R3.2) would flag 256×256 DRAM. Under (b) the mapper sees far more columns per PE, so the results change, which is why it must be decided before session A's P3 |

### Decided (2026-12-07, continued)
| # | Decision | Answer |
|---|---|---|
| D12 | BERT QKᵀ / A·V | Both operands charged as inputs every inference (all methods) |
| D13 | Pipelined reload group size | The allocator chooses the split |
| D14 | Pipelining for baselines | No (as published); C reports a "baselines with pipelining" column as a check |
| D15 | INT16 accuracy | Cite published results + the bit-exactness argument |
| D16 | Table 1 / Fig. 11 | Re-run the 16-bit configurations only; drop the 32-bit multiplication row |
| D17 | New name | **PIMWeave** ✅ approved 2026-12-07 (still do a quick Google Scholar check) |
| D18 | Ramulator Fig. 12 | Keep it, with a sentence that it validates the compute + I/O terms |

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
| R1.1 name | P9/P10 | no | needs D17 | |
| R1.2, R1.6, R2.8 related work | P4 papers → P10 text | no | — | |
| R1.3 GA not new | **P2** (factor-move, repair, measured table) | ✅ | — | |
| R1.4 rolling horizon | P10 text | no | — | |
| R1.5 citation | P10 | no | — | |
| R2.1 idealistic architecture | **P3** (channels, contention, placement) + P7 sensitivity | ✅ | — | |
| R2.2 data-flow | P3 (pipelined reload, groups) + P10 text; P8 output reuse optional | ✅ | — | |
| R2.3 MLIR flow | P10 text + figure | no | — | |
| R2.4 one memory level | **P3** input buffer + host level | ✅ | — | |
| R2.5 k, m tuning | P8 minimal (rule + existing logs) | partial | MIP de-prioritized by you. The response will use the rule plus existing runs, not a full grid | |
| R2.6 population / k ablation | **P7** | ✅ | — | |
| R2.7 ISA / banks | P3 config + P10 table | ✅ | — | |
| R2.9 open source | P9 release cleanup | small | needs D5 (from REVISION plan): anonymous artifact | |
| R3.1 MIP | P10 equations + P8 verifier | small | — | |
| R3.2 capacity | **P1/P3** (enforced, 8 or 2 GiB) | ✅ | — | |
| R3.3 energy model | **P1** cost model, **P3** weights-in-memory, **P6** shared scoring | ✅ | — | |
| R3.4 factorial | **P6 + P7** | ✅ | — | |
| R3.5 operator coverage | **P1** depthwise/transposed, P3 attention (D12), P10 coverage table | ✅ | accuracy via D15 | |
| R3.6 reproducibility | **P2** (stop rule, settings logged) + P7 (5 seeds) | ✅ | — | |
| R3.7 Fig. 11 | P8 (D16) + P9 re-plot | partial | needs D16 | |
| R3.8 Pareto | **P2** NSGA-II + **P7** equal budget + all baselines | ✅ | — | |

Not in the earlier plan and added now: weights-in-memory with the summed constraint (P3), pipelined reload (P3), BERT attention operands (D12), and the 8 GiB/2 GiB fit check (P3).

---

## Phase P1 — Snapshot, bug fixes, benchmark (session A) ⬜

- [x] Snapshot commit `d64ccae`, tag `pre-rev1`, branch `rev1` (done 2026-12-07). Session A: `git checkout -b rev1/A rev1`.
- [ ] A1: fix input reuse to match Appendix A (divide by `gcd(cP·s, cR·d)`, pass stride/dilation). Unit test with s=d=1 innermost: P0+R0−1. (`milp_analytical.py:107-110`)
- [ ] A4: float energies (`ga_optimizer.py:481-485`). A5: remove the 3.98 knobs from energy.
- [ ] A6: depthwise conv (`groups`; EfficientNet's 162M "params" fall to about 5M) and transposed conv (U-Net) in `mlir_parser.py` and the generators.
- [ ] A7: delete the dead code in `mutate()` (L265-294).
- [ ] `cost_model.py` is the only place energy and latency are computed, with a breakdown `e_in, e_out, e_intra, e_mul, e_red, e_filt_once`. Wire it into `pum_milp_objective(ALL)`, `ablation_study`, `run_simulation`, and the cli JSON.
- [ ] Profile the cli: the benchmark script runs a layer in ~1.4 s but the cli takes ~45 s. Suspect: `upsert_ga_result_json` rewrites a 54k-line JSON after every layer. Write one result file per layer/shard instead, and merge at the end.
- [ ] Per-layer cap `N_PE ≤ chip subarrays` for every mapper (the whole-model sum comes in P3).
- [ ] `bench/ga_bench.py`: 32 fixed layers × 10 seeds × both substrates. Reports median/worst vs. best-known, best-of-5, % within 1%, evaluations, seconds. (Prototype: `/blue/rewetz/vkamineni/.claude_scratch/mutcmp/mut_compare4.py`)

| Metric (32 layers × 10 seeds) | Before (current code) | After P1 fixes |
|---|---|---|
| Median run vs. best-known | +6.0% (prototype, old model) | |
| Worst run | +55.6% | |
| Best of 5 seeds | +2.7% | |
| Runs within 1% | 40% | |
| Seconds per layer-run | 1.4 s (script) / ~45 s (cli) | |

## Phase P2 — GA improvements, measured one at a time (session A) ⬜

Keep a change only if it helps (or is needed for correctness). Prototype numbers are from 2026-12-07 (old cost model).

| # | Change | Prototype result | After (real code) | Kept? |
|---|---|---|---|---|
| F1 | Immigration 0.8 → 0.1 | median +6.0 → +3.2% | | |
| F2 | **Factor-move mutation** (your idea: divide one or two levels, multiply another, e.g. (4,6,2)→(2,2,12)), as an *extra* operator at 30% | +3.2 → +2.8% | | |
| F3 | Repair: factor moves aimed at the violated constraint (rows → move L0 out; columns → L1; subarrays → L2) | not tested | | |
| F4 | Feasibility-seeded initial population | +3.2 → +1.8% | | |
| F5 | Local search on the best individual (single + pairwise factor moves, ≤400 evaluations) | worst +36 → +15% | | |
| F6 | Annealed mutation 0.3 → 0.05 | +3.2 → +2.5% | | |
| F7 | Fitness cache | speed | | |
| F8 | Reuse results across layers of the same shape (430 → 115 unique) | 3.7× fewer runs | | |
| F9 | Stall stopping rule (`--stall-generations 15`) | speed, R3.6 | | |
| F10 | Graded penalty instead of a flat 1e18 | not tested | | |
| F11 | Per-dimension uniform crossover | not tested | | |
| F12 | NSGA-II mode (energy, latency) | R3.8 | | |
| F13 | Return a per-layer **archive** of non-dominated (energy, subarrays) mappings | needed by P3 | | |
| F14 | Loop-order genes for GEMM and depthwise | correctness | | |
| **All** | Combined defaults | median +1.6%, worst +10.6%, best-of-5 +0.03% | | |

## Phase P3 — Weights-in-memory model (session A) ⬜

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
- [ ] `GA/allocator.py`: archive → knapsack (DP fallback). Grouping that minimizes energy; for ours, the pipelined latency (D13).
- [ ] Fit report: for each model and substrate, does it fit at **2 GiB** and at **8 GiB** without reloads? If all fit at 2 GiB, set 2 GiB as the default (D2).
- [ ] Energy per inference = in + out + intra + compute (+ reloads). `e_filt_once` is reported separately (D5).
- [ ] ReRAM caution: if a model needs weight reloads on MAGIC, every inference rewrites ReRAM cells (energy **and** wear). Report reload writes per inference next to the fit report; at 8 GiB this should be zero.
- [ ] BERT attention (D12): QKᵀ and A·V charge both operands as inputs.
- [ ] Input buffer (D6): host → bank/tile buffer = `unique_input_bits·E_host`; buffer → subarrays = `replicated_bits·E_local`.
- [ ] Pipelined reload must be physically possible. Reloads use the same channels as activation I/O, so reload traffic **shares channel bandwidth** with inputs and outputs and is not free. ReRAM writes use published write latency and energy. Only banks or tiles not computing at that moment can be written.
- [ ] Channel contention (R2.1): `numChannels=8, banksPerChannel=32, chBW` in `dram.json`; I/O time = bits/(nch·chBW) × serialization on a channel.
- [ ] Tests: knapsack on a 3-layer toy equals brute force; the sum constraint holds; pipelined latency ≤ sequential.

| Metric (8 models × 2 substrates) | Before (per layer, max) | After (weights in memory, sum) |
|---|---|---|
| Models that fit at 2 GiB / 8 GiB | n/a | |
| Subarrays used / chip | | |
| Energy per inference vs. P2 | | |
| Latency hidden by pipelined reload | n/a | |

## Phase P4 — Collect papers (session B) ⬜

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

**You run this on your local machine** (Claude with Chrome, logged in through UF library access), then copy the folders to `ESO/Baseline-Papers/`:

```text
Collect these papers as PDFs. For each, make a folder <Name>/ containing:
the PDF, paper_text.txt (pdftotext output), Figures/Figure_NN.png (each figure
cropped with its caption, numbered as in the paper), and GUIDE.md (title,
authors, venue, DOI, code link if any, and a short plain-words summary of the
method, the hardware it targets, and its main results). Use the UF library
proxy for paywalled papers. If a DOI below does not resolve, search by title.

1. HBM-PIM/   Lee et al., "Hardware Architecture and Software Stack for PIM Based on
              Commercial DRAM Technology", ISCA 2021. DOI 10.1109/ISCA52012.2021.00013
2. PIM-DL/    Li et al., "PIM-DL: Expanding the Applicability of Commodity DRAM-PIMs
              for Deep Learning via Algorithm-System Co-Optimization", ASPLOS 2024.
              DOI 10.1145/3620665.3640376
3. ARES/      Cui et al., "ARES: A Mapping Framework of DNNs Towards Diverse PIMs with
              General Abstractions", ICCAD 2023 (see the bib key 'pimdl' in our references.bib)
4. CONE/      the CONE scheduler paper cited as \cite{ConeAlgo} in our references.bib
5. MAGIC/     Kvatinsky et al., "MAGIC—Memristor-Aided Logic", IEEE TCAS-II 2014.
              DOI 10.1109/TCSII.2014.2357292
6. SIMPLER/   Ben-Hur et al., "SIMPLER MAGIC: Synthesis and Mapping of In-Memory Logic
              Executed in a Single Row ...", IEEE TCAD 2020
7. ComPASS-R13/ Yu et al., "ComPASS: A Compatible PIM Protocol Architecture and
              Scheduling Solution for Processor-PIM Collaboration", MICRO 2025.
              DOI 10.1145/3725843.3756017
8. MEDEA/     Russo et al., "MEDEA: A Multi-objective Evolutionary Approach to DNN
              Hardware Mapping", DATE 2022
```
Only 1–3 matter for the code (baselines). 4–8 are for the paper text and can wait. The other R1–R23 references need only bib entries (from DOIs), not PDFs.

## Phase P5 — OptiPIM (session B) ⬜

**First, 5 min:** `module load gurobi/12.0.2 && gurobi_cl --license` (or a tiny model). If there is no license, Route B uses CPLEX (already licensed) instead of Gurobi, and you are not blocked.

**Route A (try first, about 2 h):** clone `github.com/ETHZ-DYNAMO/OptiPIM` into `ESO/Baselines/OptiPIM/`. Run `module load gcc cmake ninja python/3.11 gurobi/12.0.2`; if apt-only libraries are missing, build an Apptainer image from `ubuntu:22.04` with their apt list. Build LLVM/MLIR on a 32-core sbatch node, then `make test`, then `make fig10` on one model.
**Route B (if A fails by mid-day 1):** re-implement their ILP in Python (PuLP + Gurobi/CPLEX) from the paper's Eqs. 1–20. Their 3-level loop form and 6 indexings are the same as ours, and `milp_analytical.py` is already a port of their `DataLayoutMILP`, so most of the counting functions already exist.
- [ ] Run OptiPIM on our layers and hardware (bank level, as in their paper). Export (triples, indexing, PUs) per layer.
- [ ] Define and document the bank → subarray conversion before scoring. OptiPIM allocates **banks**, but we model **subarrays**. Spread each bank-level PU over the subarrays its data needs, with transfers between subarrays charged as intra-subarray moves (this is the "Intra" cost of the old Table 4). Write the rule into GUIDE.md so the paper can state it.
- [ ] `GA/baselines/import_optipim.py`: convert to our genome and score with `cost_model` (intra-subarray cost included). Record "no feasible solution" where it fails.
- [ ] Route A only: also export their ASIC (CoSA-style) mappings and pre-searched PIM-DL results (D8).

## Phase P6 — Baselines scored by our model (session C) ⬜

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
| 11 | Hardware realism (your rule): 256×256 DRAM subarrays are not realistic; pipelined reload is not free | Rule 9 + D19; reloads share channel bandwidth (P3) |

## Cache levels — short answer
| Substrate | What the hardware has by default | Modelled as |
|---|---|---|
| SIM-DRAM | Row buffer per bank (where compute happens), in-DRAM copy (RowClone). No caches inside DRAM | input buffer level (D6) |
| MAGIC / ReRAM | Tiles with an eDRAM buffer + I/O registers (our Fig. 2a) | the same input buffer level |
| Inside crossbars | Rows are already the storage | optional output reuse between layers (P8) |
