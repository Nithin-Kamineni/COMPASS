# COMPASS Revision — Code Implementation Plan (2–3 days)

> **Read the flow diagram and the session table.** Run one Claude session per box. Each session reads this file, does only its phase, fills in its **Before → After** table, ticks its boxes, and sets Status to ✅.
> Background: [REVISION_CHANGES_PLAN.md](REVISION_CHANGES_PLAN.md) §6 and [REVIEWER_RESPONSE_PLAN.md](REVIEWER_RESPONSE_PLAN.md). The MIP scheduler stays as it is, apart from a small correctness check (P8).

## Session flow

```
 DAY 1 ──────────────────────────────────────────────────────────────────────────────
  ┌──────────────────────────┐
  │ S1  P1  bugs + benchmark │  ← start FIRST. Its first step commits/tags the repo (~5 min).
  └────────────┬─────────────┘      After you see "tagged pre-rev1", start S2 and S3.
               │                 ┌──────────────────────────┐   ┌───────────────────────────┐
               │                 │ S2  P4  collect papers   │   │ S3  P5  OptiPIM setup     │
               │                 │ (arXiv ones; lists the   │   │ (build theirs, or Python  │
               │                 │  rest → you run LOCAL    │   │  re-implementation)       │
               │                 │  prompt, see §P4)        │   └─────────────┬─────────────┘
               ▼                 └──────────────────────────┘                 │
  ┌──────────────────────────┐                                                │
  │ S4  P2  GA improvements  │  (starts when S1 is ✅)                         │
  └────────────┬─────────────┘                                                │
 DAY 2 ────────┼──────────────────────────────────────────────────────────────┼───────
               ▼                                                              │
  ┌───────────────────────────────────────┐                                   │
  │ S5  P3  weights-in-memory model       │                                   │
  │  (sum of subarrays, groups, pipelined │                                   │
  │   reload, input buffer, channels)     │                                   │
  └────────────┬──────────────────────────┘                                   │
               ▼                                                              │
  ┌───────────────────────────────────────┐ ◄─────────────────────────────────┘
  │ S6  P6  baselines (scored by our model)│
  └────────────┬──────────────────────────┘
 DAY 2–3 ──────┼──────────────────────────────────────────────────────────────────────
               ▼
  ┌───────────────────────────────────────┐      ┌──────────────────────────────┐
  │ S7  P7  full runs + hardware sweep    │ ───► │ YOU: pick hardware config    │
  └────────────┬──────────────────────────┘      └──────────────────────────────┘
               ▼
  ┌───────────────────────────────────────┐
  │ S8  P8  optional (endurance, MIP      │
  │         verifier, output reuse)       │
  └────────────┬──────────────────────────┘
 AFTER CODE ───┼──────────────────────────────────────────────────────────────────────
               ▼
   S9  P9  figures + tables   ──►  S10  P10  paper edits (main.tex)  ──►  S11  P11  rebuttal.tex + latexdiff
```

**Starting S1, S2, S3 together:** almost. Start **S1** first, then S2 and S3 once S1 says it has tagged `pre-rev1` (about 5 minutes). This keeps S1's snapshot commit from catching half-written files from S2 or S3. After that, the three run in parallel without conflict: S2 writes only `Baseline-Papers/`, S3 only `Baselines/OptiPIM/`, and S1 the GA code.

## Session table

| Order | Session | Phase | What it does | Start when | Status |
|---|---|---|---|---|---|
| 1 | **S1** | P1 | Snapshot commit; fix the cost-model bugs; one `cost_model.py`; 32-layer GA benchmark; record **Before** numbers | now | ⬜ |
| 2 ∥ | **S2** | P4 | Download the arXiv papers into `Baseline-Papers/`; give you the local prompt for the rest | S1 has tagged | ⬜ |
| 2 ∥ | **S3** | P5 | OptiPIM: build theirs on HiPerGator, or re-implement their ILP in Python if the build fails | S1 has tagged | ⬜ |
| 3 | **S4** | P2 | GA improvements F1–F14, one at a time, in a before/after table | S1 ✅ | ⬜ |
| 4 | **S5** | P3 | Weights-in-memory model: subarrays summed over all layers, layer groups and reloads, **pipelined reload for ours**, input buffer, channel contention; checks whether 2 GiB is enough | S4 ✅ | ⬜ |
| 5 | **S6** | P6 | HEUR, CoSA/ASIC, PIM-DL, OptiPIM, Random: their mappings scored by our model under the same rules | S3 ✅ + S5 ✅ | ⬜ |
| 6 | **S7** | P7 | Factorial (mapper × scheduler × substrate), 5 seeds, hardware sweep, GA ablation, energy–latency front | S6 ✅ | ⬜ |
| 7 | **S8** | P8 | Optional: ReRAM endurance, MIP checker, output reuse between layers | S7 ✅ | ⬜ |
| 8 | **S9–S11** | P9–P11 | Figures and tables → paper edits → rebuttal + marked-up PDF | S7 ✅ | ⬜ |

**What to paste into each new session** (opened in `/blue/rewetz/vkamineni/Projects/ESO`):
> `Do phase P<n> of CODE_IMPLEMENTATION_PLAN.md. Work on branch rev1/p<n>, merge into rev1 when tests pass. Fill in the phase's Before→After table, tick tasks, set status ✅, then summarize what changed.`

---

## Decisions

### Decided (2026-12-07)
| # | Decision | Answer |
|---|---|---|
| D1 | Snapshot commit + tag `pre-rev1` | Yes |
| D2 | Hardware | **8 GiB default:** 8 channels × 32 banks × 4096 subarrays × 256×256 (1,048,576 subarrays, HBM2E-like). **Switch to 2 GiB** (1024 subarrays per bank) **if every model fits** (S5 checks). Raw 16-bit weights are at most 0.30 GiB per model, so 2 GiB will probably fit unless layout replication is high. |
| D3 | Sharing the chip between layers | Each subarray belongs to one layer |
| D4 | Model doesn't fit | Split it into layer groups; weight reloads are paid in energy, with the same rule for every method |
| D4b | **Our method:** the next group's weights load into other subarrays while the current group computes (ping-pong / pipelined), so reloads are off the critical path. Baselines reload sequentially, as published | Yes (S5) |
| D5 | One-time weight-load energy | Reported separately |
| D6 | Extra memory level | One input buffer per bank/tile only |
| D7–D11 | Gurobi module; OptiPIM's repo for its baselines; you fetch paywalled PDFs; endurance report-only; ≤600 CPU-h | As recommended |
| P5 | OptiPIM | Whichever is easier: build theirs, or re-implement in Python |

### Still open — needed before the session listed
| # | Question (plain words) | Options | My recommendation | Needed by |
|---|---|---|---|---|
| **D12** | In BERT, attention's QKᵀ and A·V have **no weights**: both inputs are activations, but today they are treated like weight layers. With weights kept in memory, both operands must be loaded every inference. | a) charge both operands as inputs · b) leave as is | **a**. It is correct, and it applies to every method equally | S5 |
| **D13** | Pipelined reload needs space for two groups at once (the computing one and the loading one). Groups are therefore at most about ½ of the chip for **our** method. | a) ½ chip per group · b) let the allocator choose the split | **b**. The allocator decides where pipelining pays off | S5 |
| **D14** | Should baselines also get the pipelined reload? | a) no, as published · b) yes | **a**, and the paper states it is our scheduling contribution. Reviewers may ask, so we also report a column "baselines with pipelining" in S7 as evidence the gain is not only from this | S6/S7 |
| **D15** | INT16 accuracy for R3.5 | a) cite published INT16/INT8 results + the bit-exactness argument · b) run ImageNet/GLUE evaluation | **a**. Saves a day; mapping does not change the arithmetic | S10 |
| **D16** | Table 1 rows (38/55/12/12) and Fig. 11 runtimes have no logs, and there is no 32-bit multiplier netlist | a) re-run the 16-bit configurations only (≤8 h each, in parallel), drop the 32-bit multiplication row · b) re-run everything (days) · c) keep as is | **a** | S8 |
| **D17** | New framework name (R1.1). Not needed for code, only for the paper and figure labels | CAMPS / PRIMS / MILAN / your own | your choice | S9 |
| **D18** | Ramulator validation (Fig. 12): keep it? See the note below | a) keep, and say it validates the compute + I/O terms · b) also re-validate the new terms with OptiPIM's Ramulator2 PIM simulator (S3 builds it anyway) | **a**; b only if S3 gets their simulator running easily | S10 |

**About the Ramulator figure.** You're right: no reviewer asked about it. I flagged it only because its script and data aren't in the repo, and because P3 changes the cost model (input buffer, channel contention, reloads). After P3, Fig. 12 validates an older version of the model. Keeping it with one honest scoping sentence (D18a) is enough. Re-validating is optional. It would help against R2.1 ("idealistic model"), and it is cheap only if OptiPIM's simulator builds.

---

## Coverage: do these code phases answer the reviewer plans?

| Comment | Answered by | Code? | Gap / note |
|---|---|---|---|
| R1.1 name | P9/P10 | no | needs D17 |
| R1.2, R1.6, R2.8 related work | P4 papers → P10 text | no | — |
| R1.3 GA not new | **P2** (factor-move, repair, measured table) | ✅ | — |
| R1.4 rolling horizon | P10 text | no | — |
| R1.5 citation | P10 | no | — |
| R2.1 idealistic architecture | **P3** (channels, contention, placement) + P7 sensitivity | ✅ | — |
| R2.2 data-flow | P3 (pipelined reload, groups) + P10 text; P8 output reuse optional | ✅ | — |
| R2.3 MLIR flow | P10 text + figure | no | — |
| R2.4 one memory level | **P3** input buffer + host level | ✅ | — |
| R2.5 k, m tuning | P8 minimal (rule + existing logs) | partial | MIP de-prioritized by you. The response will use the rule plus existing runs, not a full grid |
| R2.6 population / k ablation | **P7** | ✅ | — |
| R2.7 ISA / banks | P3 config + P10 table | ✅ | — |
| R2.9 open source | P9 release cleanup | small | needs D5 (from REVISION plan): anonymous artifact |
| R3.1 MIP | P10 equations + P8 verifier | small | — |
| R3.2 capacity | **P1/P3** (enforced, 8 or 2 GiB) | ✅ | — |
| R3.3 energy model | **P1** cost model, **P3** weights-in-memory, **P6** shared scoring | ✅ | — |
| R3.4 factorial | **P6 + P7** | ✅ | — |
| R3.5 operator coverage | **P1** depthwise/transposed, P3 attention (D12), P10 coverage table | ✅ | accuracy via D15 |
| R3.6 reproducibility | **P2** (stop rule, settings logged) + P7 (5 seeds) | ✅ | — |
| R3.7 Fig. 11 | P8 (D16) + P9 re-plot | partial | needs D16 |
| R3.8 Pareto | **P2** NSGA-II + **P7** equal budget + all baselines | ✅ | — |

Not in the earlier plan and added now: weights-in-memory with the summed constraint (P3), pipelined reload (P3), BERT attention operands (D12), and the 8 GiB/2 GiB fit check (P3).

---

## Phase P1 — Snapshot, bug fixes, benchmark (S1) ⬜

- [ ] `git add -A && git commit -m "pre-rev1 snapshot"`, `git tag pre-rev1`, `git checkout -b rev1`. **Print "tagged pre-rev1"** so the user can start S2 and S3.
- [ ] A1: fix input reuse to match Appendix A (divide by `gcd(cP·s, cR·d)`, pass stride/dilation). Unit test with s=d=1 innermost: P0+R0−1. (`milp_analytical.py:107-110`)
- [ ] A4: float energies (`ga_optimizer.py:481-485`). A5: remove the 3.98 knobs from energy.
- [ ] A6: depthwise conv (`groups`; EfficientNet's 162M "params" fall to about 5M) and transposed conv (U-Net) in `mlir_parser.py` and the generators.
- [ ] A7: delete the dead code in `mutate()` (L265-294).
- [ ] `cost_model.py` is the only place energy and latency are computed, with a breakdown `e_in, e_out, e_intra, e_mul, e_red, e_filt_once`. Wire it into `pum_milp_objective(ALL)`, `ablation_study`, `run_simulation`, and the cli JSON.
- [ ] Per-layer cap `N_PE ≤ chip subarrays` for every mapper (the whole-model sum comes in P3).
- [ ] `bench/ga_bench.py`: 32 fixed layers × 10 seeds × both substrates. Reports median/worst vs. best-known, best-of-5, % within 1%, evaluations, seconds. (Prototype: `/blue/rewetz/vkamineni/.claude_scratch/mutcmp/mut_compare4.py`)

| Metric (32 layers × 10 seeds) | Before (current code) | After P1 fixes |
|---|---|---|
| Median run vs. best-known | +6.0% (prototype, old model) | |
| Worst run | +55.6% | |
| Best of 5 seeds | +2.7% | |
| Runs within 1% | 40% | |
| Seconds per layer-run | 1.4 s (script) / ~45 s (cli) | |

## Phase P2 — GA improvements, measured one at a time (S4) ⬜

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

## Phase P3 — Weights-in-memory model (S5) ⬜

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
- [ ] BERT attention (D12): QKᵀ and A·V charge both operands as inputs.
- [ ] Input buffer (D6): host → bank/tile buffer = `unique_input_bits·E_host`; buffer → subarrays = `replicated_bits·E_local`.
- [ ] Channel contention (R2.1): `numChannels=8, banksPerChannel=32, chBW` in `dram.json`; I/O time = bits/(nch·chBW) × serialization on a channel.
- [ ] Tests: knapsack on a 3-layer toy equals brute force; the sum constraint holds; pipelined latency ≤ sequential.

| Metric (8 models × 2 substrates) | Before (per layer, max) | After (weights in memory, sum) |
|---|---|---|
| Models that fit at 2 GiB / 8 GiB | n/a | |
| Subarrays used / chip | | |
| Energy per inference vs. P2 | | |
| Latency hidden by pipelined reload | n/a | |

## Phase P4 — Collect papers (S2) ⬜

Same format as `Baseline-Papers/OptiPIM/`: `<Name>/<paper>.pdf`, `paper_text.txt` (`pdftotext`), `Figures/Figure_NN.png` (with captions), `GUIDE.md` (facts + plain-words cheat sheet).

**S2 can fetch from HiPerGator (arXiv works; ACM and IEEE are blocked):**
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

## Phase P5 — OptiPIM (S3) ⬜

**Route A (try first, about 2 h):** clone `github.com/ETHZ-DYNAMO/OptiPIM` into `ESO/Baselines/OptiPIM/`. Run `module load gcc cmake ninja python/3.11 gurobi/12.0.2`; if apt-only libraries are missing, build an Apptainer image from `ubuntu:22.04` with their apt list. Build LLVM/MLIR on a 32-core sbatch node, then `make test`, then `make fig10` on one model.
**Route B (if A fails by mid-day 1):** re-implement their ILP in Python (PuLP + Gurobi/CPLEX) from the paper's Eqs. 1–20. Their 3-level loop form and 6 indexings are the same as ours, and `milp_analytical.py` is already a port of their `DataLayoutMILP`, so most of the counting functions already exist.
- [ ] Run OptiPIM on our layers and hardware (bank level, as in their paper). Export (triples, indexing, PUs) per layer.
- [ ] `GA/baselines/import_optipim.py`: convert to our genome and score with `cost_model` (intra-subarray cost included). Record "no feasible solution" where it fails.
- [ ] Route A only: also export their ASIC (CoSA-style) mappings and pre-searched PIM-DL results (D8).

## Phase P6 — Baselines scored by our model (S6) ⬜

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

## Phase P7 — Full runs (S7) ⬜

| Run | Grid | Output |
|---|---|---|
| Factorial (R3.4) | 6 mappers × {MIP-ours, CONE} × {MAGIC, SIM-DRAM} × 8 models × 5 seeds | `Results_rev1/factorial.csv` + decomposition table |
| Hardware sweep | {2, 8} GiB × channels {4,8,16} × rows {256,512} × buffer on/off | our gain vs. the best baseline per configuration → **you pick** |
| Pipelining check (D14) | baselines with and without pipelined reload | one column |
| GA ablation (R2.6) | population {64…512} × k {2,3,5,8} × 5 seeds × 12 layers | figure data |
| Front (R3.8) | NSGA-II, all mappers, 3 models, equal budget | hypervolume table |

- [ ] One-layer smoke job before each array; shard with `--shard i/n` on `rewetz-b`. Write `Results_rev1/SUMMARY.md` with one table per run.

## Phase P8 — Optional (S8) ⬜
- [ ] ReRAM endurance: writes per row per inference; lifetime with and without rotating the freed rows.
- [ ] MIP: `z` binary + `verify_schedule()` on all stored schedules (R3.1). D16a: 16-bit decomposition re-runs for Table 1. The rule-based k/m from netlist statistics, checked against existing logs (R2.5).
- [ ] Output reuse between layers, if the layouts match (R2.2).

## Phases P9–P11 — after the code (S9–S11) ⬜
P9: one script per figure and table, plus PROVENANCE.md and release cleanup. P10: `main.tex` edits from REVISION_CHANGES_PLAN §3. P11: rebuttal.tex responses, latexdiff, build check.

---

## Cache levels — short answer
| Substrate | What the hardware has by default | Modelled as |
|---|---|---|
| SIM-DRAM | Row buffer per bank (where compute happens), in-DRAM copy (RowClone). No caches inside DRAM | input buffer level (D6) |
| MAGIC / ReRAM | Tiles with an eDRAM buffer + I/O registers (our Fig. 2a) | the same input buffer level |
| Inside crossbars | Rows are already the storage | optional output reuse between layers (P8) |
