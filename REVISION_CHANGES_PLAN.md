# COMPASS Revision — Exact Changes Plan

> Companion to [REVIEWER_RESPONSE_PLAN.md](REVIEWER_RESPONSE_PLAN.md), which has the per-comment summary. This file has the **exact** edits: `main.tex`, `rebuttal.tex`, the runs, and (at the end) the code.
> Deadline **2026-12-21**. Line numbers refer to `Overleaf/main.tex` as of 2026-12-07.

**Contents**
1. [Order of work](#1-order-of-work)
2. [Who does what](#2-who-does-what)
3. [Paper edits (main.tex)](#3-paper-edits-maintex)
4. [Runs to do](#4-runs-to-do)
5. [rebuttal.tex — response skeletons](#5-rebuttaltex--response-skeletons)
6. [Code changes (detailed)](#6-code-changes-detailed), including the [GA improvements](#6f-ga-improvements)

---

## 1. Order of work

Each step depends on the one before it. Steps marked ∥ can run alongside others.

| # | Step | Depends on | Time | Owner |
|---|---|---|---|---|
| 0 | **Decisions D1–D6** (§2) | — | ½ day | **You** |
| 1 | ∥ Start the MIP grid for R2.5 (§4-R1). It is the longest job. | the `--k --frac --m` flags (6-E) | 1 day of code, 2–3 days of cluster time | Claude |
| 2 | ∥ Paper edits that need no new numbers (§3-A) | D1 (name) | 1–2 days | Claude, then your review |
| 3 | Code fixes 6-A to 6-D and 6-F (bugs, cost model, baselines, factorial flag, GA) | D2, D3, D4 | 3–4 days | Claude |
| 4 | **Smoke test:** one layer × every mapper × both schedulers, checked against hand-computed values | 3 | 1 h | Claude |
| 5 | Main re-run (§4-R2…R6) as sharded arrays | 4 | about 1 day of wall time | Claude submits |
| 6 | Regenerate every figure and table from scripts (§4-R7) | 5 | 1–2 days | Claude |
| 7 | Paper edits that need numbers (§3-B), then write rebuttal.tex (§5) | 6 | 2 days | Claude drafts, you edit |
| 8 | latexdiff marked-up PDF, anonymity check, submit | 7 | ½ day | **You** submit |

The total fits before Dec 21 with about 3 days of slack, provided steps 1 and 3 start this week.

---

## 2. Who does what

### Decisions only you can make (needed before step 3)

| ID | Decision | My recommendation |
|---|---|---|
| D1 | New framework name (R1.1) | CAMPS, PRIMS or MILAN (check DBLP first) |
| D2 | Hardware configuration (R3.2) | 8192 banks × 32 subarrays × 256×256 = **2 GiB**. Add 8 channels × 1024 banks per channel for R2.1/R2.7 |
| D3 | OK to replace the current re-weighted baselines with real implementations, and to re-run **all** results? (F1–F4 in the plan; the numbers *will* change, possibly including the 30.15%) | Yes. The current numbers cannot be defended against R3.3/R3.4 |
| D4 | Source of the current OptiPIM numbers, the Ramulator R²=0.993 validation, and the Fig. 11/13/14/15 and Table 4 plots (none are in the repo) | Point me to them. If they are missing, I rebuild them (OptiPIM: re-implement their MIP at bank level with PuLP/CPLEX) |
| D5 | Open-source policy and license (R2.9) | Anonymous artifact now (anonymous.4open.science), GitHub + MIT on acceptance |
| D6 | INT16 accuracy (R3.5): is ImageNet val / GLUE available on HiPerGator? | If not, cite published INT16 PTQ accuracy instead |

### Things I can do by myself (you only review the diff)
- All text-only edits in §3-A: MIP equations, rolling-horizon rewrite, citations, bib cleanup, Fig. 11 caption, capacity sentence, Pareto wording, data-flow/execution-model text, MLIR flow text, ISA/architecture table, operator-coverage table, GA settings table.
- The Related Work section plus all 24 bib entries from the DOIs. You review the framing.
- All code in §6, the smoke test, sharding and submitting the sbatch arrays on `rewetz-b`, collecting results, regenerating figures and tables from scripts (with a provenance note per figure), and filling in the numbers.
- rebuttal.tex responses, drafted in full for your edit.
- latexdiff, the build check, and the anonymity grep.

### Things that need you (beyond D1–D6)
- Final read of the Related Work positioning and the new contribution bullets (author voice).
- Approval before the large sbatch arrays (about 170 CPU-h for the factorial; about 1–2k CPU-h for the MIP grid).
- Redrawing `frameworkNew.png` and `MethadologyBlock.png` if they were made by hand (new name, compilation-flow figure).
- Submitting on ManuscriptCentral.

---

## 3. Paper edits (main.tex)

Notation: **REPLACE** `old` → `new`; **ADD after Lxxx**; **DELETE**.

### 3-A. Edits that need no new numbers

**A1 · R1.1 name.** L129–130: change the `\name` / `\nameNoSpace` macros to the new name (D1). Then replace the literal "COMPASS" at L216 (the acronym underline must be rebuilt for the new name), L220, L277, L287, L849, L858 and in figures. `grep -n COMPASS main.tex` lists 30+ occurrences; replace every one that is not inside a macro with `\nameNoSpace`.

**A2 · R1.5 citation.** L751: `Search-Based Mapping~\cite{pimdl}. The PIM-DL~\cite{pimdl}` → `Search-Based Mapping~\cite{pimdlGA}. The PIM-DL~\cite{pimdlGA}`. In `references.bib`: rename key `pimdl`→`ares2023` (ARES), and merge the duplicate PIM-DL entries at bib L3442 and L3554 into one key `pimdlGA`.

**A3 · R3.1 MIP.** REPLACE L473–485 (from "We discretize time…" to the end of the constraint explanation) with:
```latex
We discretize time into steps $t\in T=\{0,1,\dots,|V|\}$ and process exactly one node per step.
Let $x_{i,t}\in\{0,1\}$ equal 1 iff node $i$ has been processed by the end of step $t$, and
$z_{i,t}\in\{0,1\}$ equal 1 iff node $i$ has been released from memory by the end of step $t$.
Primary inputs $I\subseteq V$ are resident before execution ($x_{i,0}=1,\ i\in I$); all other
nodes start unprocessed and unreleased ($x_{i,0}=z_{i,0}=0,\ i\in V\setminus I$).
\begin{align}
  \min\quad & M \\
  \text{s.t.}\quad & M_t \le M, && \forall t\in T\setminus\{0\},\\
  & \textstyle\sum_{i\in V\setminus I}\big(x_{i,t}-z_{i,t-1}\big) \le M_t, && \forall t\in T\setminus\{0\},\\
  & \textstyle\sum_{i\in V} x_{i,t}-\sum_{i\in V} x_{i,t-1} = 1, && \forall t\in T\setminus\{0\}, \label{eq:limit}\\
  & x_{j,t}\le x_{i,t}, && \forall (i,j)\in E,\ \forall t\in T,\\
  & z_{i,t}\le x_{j,t}, && \forall (i,j)\in E,\ \forall t\in T,\\
  & z_{i,t}\le x_{i,t}, && \forall i\in V,\ \forall t\in T,\\
  & x_{i,t}\le x_{i,t+1},\quad z_{i,t}\le z_{i,t+1}, && \forall i\in V,\ \forall t\in T\setminus\{|V|\},
\end{align}
where $M_t\ge 0$ is the intermediate memory in use at step $t$. The first constraint bounds the peak $M$
by the memory at every step. The second counts the nodes that are processed but not yet released; a cell
is freed one step after its release, so the release at $t-1$ is subtracted. The third processes exactly one
node per step. The fourth enforces precedence. The fifth allows a node to be released only after all of its
successors are processed, and the sixth only after the node itself is processed, which also covers sink nodes.
The last pair makes processing and release irreversible. Output nodes are released immediately after they are
written back, as their values leave the intermediate region.
```
*Check:* the last sentence states the output policy, and it matches the code (`OptimisationIterations.py:138-145`). If outputs must stay resident, use `z_{i,t}=0, i∈O` instead (D-question, low impact).

Also: in Eq. 1 at L461, `i \in \{0, \cdots |V|\}` → `i \in \{0, \dots, |V|\}`. At L471, remove "can be solved optimally" and use "can be solved to proven optimality for netlists up to 8-bit adders".

**A4 · R1.4 rolling horizon.**
- L498 heading → `\subsubsection{Rolling-Horizon MIP Scheduling}`.
- REPLACE L500 "We decompose … overlapping region." with: "For large netlists we adopt a *rolling-horizon* decomposition~\cite{sethi1991rolling,dimitriadis1997rh}, a standard technique in operations research. A window of $k$ time steps is optimized, only the first fraction $\phi$ of its decisions is committed, the window advances, and the remaining netlist is re-optimized. Beyond the window, a coarsened tail with $m$ nodes per step keeps the committed prefix precedence-feasible for the remaining netlist (relax-and-fix). Our contribution is not the decomposition itself but its application to peak-memory scheduling of in-memory logic netlists, together with a structure-based rule for $(k,\phi,m)$ (Section~\ref{sec:sheduleConf})."
- L515–523: rename "Subproblem Size / Overlapping Subproblems / Coarse-Grained Look-Ahead" to "Window size $k$ / Commit fraction $\phi$ / Coarsened tail $m$". Correct the example: the code commits $k/2{+}1$ steps and runs the tail to the end of the netlist, so "look-ahead from 100 to 300" is not what the code does. Rewrite from the code (6-E), or after 6-E changes the code to match the text.
- Add 2 bib entries (Sethi & Sorger 1991, *Oper. Res.*; Dimitriadis, Shah & Pantelides 1997, *Comput. Chem. Eng.*).

**A5 · R3.7 Fig. 11.** L694 caption → "Peak intermediate memory of COMPASS versus CONE~\cite{ConeAlgo} for adders of increasing bit-width on (a) MAGIC (NOR/INV) and (b) SIM-DRAM (MAJ/INV). Scheduling is a one-time, offline characterization per logic family; runtimes are reported in Figure~\ref{fig:mip_runtime}." Remove the runtime sentence from the caption entirely, so it can no longer conflict. Re-plot with panel titles "MAGIC" and "SIM-DRAM" (script 6-G).
- Runtimes: L659 "(within 12 hours)" and L669 "approximately 11 hours" must equal the logs. Measured: monolithic 16-bit M=7 in 6 h; the 32-bit rolling horizon is still unfinished. **Re-run 32-bit to completion (§4-R1)** and write the measured value. Also fix the node/edge counts at L669: 8-bit 96/146, 16-bit 200/306, 32-bit 408/626.
- L681 "Baseline (full MIP) 16-bit X": the log shows the full MIP returned M=7 in 6 h. Replace X with "7 (6 h)" or define X as "no solution within 2 h". Rows 38/55/12/12 have no logs; regenerate them in §4-R1.
- Table 3 (L719–720) "32-bit multiplication": there is no 32-bit multiplier netlist in `data/`. Generate one, or drop the row.

**A6 · R3.2 capacity (D2).** L650 → "The PIM architecture has 8 channels with 1024 banks each (8192 banks), each with 32 subarrays (PEs) of $256\times256$ cells, for a total of $2^{34}$ bits (2\,GiB). Of the 256 rows of each subarray, $N^{inter}_{col}$ rows are reserved for intermediate results (Section~\ref{sec:scheduling}); the remaining rows bound the data layout (Eq.~\ref{eq:con3}). The constraint $N_{PE}\le 262{,}144$ (Eq.~\ref{eq:con1}) is enforced for all mapping methods." Also L650: "experiments are run on an 8-core i9" → add "MIP scheduling and the mapping sweeps run on the HiPerGator cluster (AMD EPYC nodes, CPLEX 22.1)". Confirm the CPLEX version.

**A7 · R3.8 Pareto wording.** REPLACE L893 "where sweeping … underscoring that" with: "where sweeping $\alpha$ yields a set of mappings whose non-dominated subset forms an *empirical* energy–latency front. Because a weighted-sum scalarization with a heuristic solver cannot certify Pareto optimality, we compare fronts by their hypervolume with respect to a common reference point. Figure~\ref{fig:pareto} shows the fronts of all mapping methods under an equal evaluation budget for three networks. [numbers from §4-R6]". Remove "dominates the competing methods" and "defining the Pareto-optimal boundary".

**A8 · R1.3 GA text.** REPLACE L639 "Individuals not satisfying … replaced by new individuals." with the true mechanism (after 6-F): "Infeasible individuals are repaired by moving loop factors toward the scheduling level (Section~X); individuals that remain infeasible receive a penalty fitness and are eliminated by selection." Also REPLACE the "Mutation prioritizes…" sentence (L641) with a description of the factor-move mutation (6-F). The current text describes a stub that is not implemented. Add "\cite{still2018memory,russo2022medea,kim2023energy,kao2020gamma}" after "genetic search-based algorithm" (L630), with the sentence: "Constrained genetic search is established for hardware mapping~[R21–R23]; our contribution lies in the PIM-specific encoding, operators and cost model."
- L553 "28 ($7\cdot4$) parameters": in the code, the order parameter only affects P, Q, R and S (Appendix A says so too), so there are **25** effective parameters. Write "21 factorization parameters and 4 loop-order parameters".

**A9 · R2.2, R2.3, R2.4, R2.7 text** (ADD after L415, a new `\subsection{Compilation Flow and Execution Model}`, about 0.75 page):
1. *Flow:* PyTorch → torch-mlir → `linalg` named ops → per-layer extraction (loop bounds, stride, dilation, groups) → mapper → descriptor plus command sequence. Optimization happens at the Linalg named-op level. Add a new figure (I draw it in TikZ).
2. *Execution model:* layer by layer. Filters and inputs are loaded per layout, compute is bit-serial SIMD, outputs are written back. One round trip per layer, none per operation. No inter-layer fusion (future work).
3. *Memory hierarchy:* host memory → channel → bank → subarray rows. The subarray is both storage and compute. Unique data crosses the host link once; replicated copies are made in the device.
4. *Architecture table* (both substrates): channels, banks per channel, subarrays per bank, rows × columns, reserved rows, timing, energy. SIMDRAM `bbop` → µProgram (AAP/AP), bank-level interleaving by the controller.

**A10 · R1.2 / R1.6 / R2.8 Related Work.** ADD a new `\section{Related Work}` after Preliminaries (after L407), about 1 page plus the positioning table. Its content is given in REVIEWER_RESPONSE_PLAN §R1.2. Move L362 (heuristic schedulers) into it. Add the existing-vs-new MLIR table (R2.8). REPLACE the contribution bullets L280–288 with 5 bullets: coupled two-level formulation; rolling-horizon MIP plus parameter rule; PIM cost model with input reuse (single model, all methods); factor-move constrained GA; factorial evaluation (numbers from §4).

**A11 · R3.5 formalization.** Generalize L553 to a generic loop nest $\mathcal{L}=\{(L,\text{role})\}$, with conv2d, depthwise and (batch-)GEMM as instances. ADD the GEMM equations next to Eqs. 11–21. ADD the operator-coverage table to Sec. 4.

**A12 · Typos found along the way.** L619 $C_{util}$ needs `\frac{…}{N_{PE}^{max} N_{cols}^{max} N_{rows}^{max}}` (operator precedence). L613 "form the host" → "from the host". L362 "LOGIC … \cite{ben2019simpler}" → `\cite{rashed2022logic}`. L651 has a duplicated energy-parameters sentence.

### 3-B. Edits that need new numbers (after §4)
- **Abstract L220, intro L287, Sec. 4.6 L843:** replace "30.15%" with the factorial decomposition: "X% over the best baseline at equal scheduling, of which Y pp come from mapping and Z pp from scheduling".
- **Eq. 25 / latency (L606–616):** the complete model (6-B). Rename `eq:energy`.
- **Table 4 / Fig. 13:** regenerate. The "Intra" column is now in the shared model for every method.
- **Figs. 14/15:** regenerate with 5-seed error bars and the matched scheduler.
- **New:** factorial table (R3.4), GA ablation figure (R2.6), GA settings table (R3.6), k/m rule table plus tuning cost (R2.5), contention sensitivity (R2.1), operator coverage (R3.5).

---

## 4. Runs to do

All runs use one code version (git tag `rev1-runs`), are sharded with `--shard` arrays on `rewetz-b`, and start with a 1-layer smoke run.

| ID | Run | Size | Wall time (est.) | For |
|---|---|---|---|---|
| R1 | MIP grid: k{50,100,150,200} × φ{.25,.5,.75} × m{1,3,5,10} on adders 4–32 bit (NOR+MAJ), mul8/16, ISCAS. Plus rule-based runs. Plus finish the 32-bit rolling horizon. | about 1k jobs, 1 h per window | 2–3 days | R2.5, R3.7, A5 |
| R2 | Main factorial: 5 mappers × 2 schedulers × 2 substrates × 429 layers × 5 seeds | about 43k GA runs (about 2 s each after 6-F) | under 1 day | R3.3, R3.4, R3.6 |
| R3 | GA ablation: population{64,128,256,512} × k{2,3,5,8} × 5 seeds × 12 layers × 2 substrates | about 2k | 1 h | R2.6 |
| R4 | Contention sensitivity: channels{1,2,4,8} × bandwidth{.5,1,2} on 3 models | about 15k | 2 h | R2.1 |
| R5 | Mutation/GA-variant comparison (6-F), all layers | about 9k | 1 h | R1.3, internal |
| R6 | Pareto: α ∈ 21 values × 5 mappers × 3 models, equal budget | about 10k | 2 h | R3.8 |
| R7 | Plot/table scripts for every figure, plus a provenance list | — | — | all |
| R8 | INT16 accuracy (8 models) and the functional check (3 small layers) | GPU, a few hours | — | R3.5 |

---

## 5. rebuttal.tex — response skeletons

The template is at `Overleaf/rebuttal.tex`, with every comment boxed. Each response follows the same structure: **thank the reviewer → state what changed (section, figure, equation) → quote the new text with `\revised{}`**. Key points per comment:

| ID | Response gist |
|---|---|
| R1.1 | Renamed to <D1>; cite R12/R13 and the difference in one sentence. |
| R1.2/R1.6 | New Sec. 2 plus the positioning table. The novelty is the coupling through the row budget, which none of R1–R20 do. |
| R1.3 | Agree; cited. Contribution narrowed to encoding, factor-move operators and cost model. Show the operator-comparison numbers (R5). |
| R1.4 | Agree; renamed and cited. The contribution is the application and the parameter rule. |
| R1.5 | Fixed. |
| R2.1 | New contention-aware latency and placement terms; sensitivity table shows the conclusions hold. |
| R2.2 | Layer-by-layer execution, one round trip per layer, not per operation. New execution-model text and figure. Fusion is future work. |
| R2.3 | New compilation-flow subsection and figure. Optimization happens at Linalg named-op level. |
| R2.4 | Hierarchy made explicit; host level added to the cost model; disaggregated memory out of scope. |
| R2.5 | Structure-based rule, grid study, tuning cost reported (grid X CPU-h vs. rule < 1 s, quality within Y%). |
| R2.6 | Ablation figure added; defaults justified. |
| R2.7 | Architecture table and ISA paragraph. |
| R2.8 | CINM cited and compared; existing-vs-new table. |
| R2.9 | Anonymized artifact link (D5). |
| R3.1 | Thank the reviewer. Corrected Eqs. 2–9 quoted in full. The implementation already used the correct form, and an independent verifier confirms all reported schedules. |
| R3.2 | Corrected to 2 GiB; the constraint is enforced in all runs. |
| R3.3 | Single complete model (filter loading, intra-subarray, host level) used for fitness, evaluation and all baselines. Results regenerated. |
| R3.4 | Factorial table; decomposed gains replace the single 30.15%. |
| R3.5 | Generic loop-nest formulation; coverage table; depthwise and transposed conv handled; bit-exactness argument plus INT16 accuracy plus functional check. |
| R3.6 | Settings table; 5 seeds; median and IQR. |
| R3.7 | Caption, axes and runtimes corrected. |
| R3.8 | Wording corrected; all baselines at equal budget; hypervolume. |

---

## 6. Code changes (detailed)

Paths: `GA/` = `GA-Mapping/Genetic_Algorithm/`, `MS/` = `MILP-Scheduling/code/`. Do not edit the result folders in place; write new results to `Results_rev1/`.

### 6-A. Correctness bugs (fix first; each changes numbers)
| # | Bug | File:line | Fix |
|---|---|---|---|
| A1 | Input reuse ≠ Appendix A: `gcd(P,R)` uses the loop *indices* (gcd(2,5)=1, gcd(3,6)=3), multiplies instead of dividing, and ignores stride and dilation | `GA/milp_analytical.py:107-110` | `g=gcd(cP*s_h, cR*d_h); term2=min(P0*R0, (cP*s_h*(P0-1)+cR*d_h*(R0-1))//g + 1)`; the same for Q/S. Pass stride and dilation in from `spec`. Unit test against the appendix's sanity case (s=d=1, innermost → P0+R0−1) |
| A2 | The PE cap is not enforced (COMPASS, HEUR) | `GA/layout_metrics.py:103`, `GA/milp_analytical.py:285,290` | One check `N_PE ≤ arch.num_pe` in `evaluate_genome` for all mappers. Delete the `262144*16` constants |
| A3 | `num_banks` in the MLIR files is inconsistent (85,536 … 99,194,304) | `nn_models/*/single_layers/*.mlir` | Ignore it; take capacity from `dram.json` only |
| A4 | Energies truncated to int (3013.34→3013) | `GA/ga_optimizer.py:481-485`, `ArchAnalytical` | Make them `float` |
| A5 | The I/O energy per bit (3.98) is used by the fitness, but some evaluation paths default to 1.0 | `knobs.json`, `ablation_study.py:91-150` | Keep 3.98 as the physical `E_data` (pJ/bit) in `dram.json` with a source, and use it everywhere |
| A6 | Depthwise conv modelled as dense; ConvTranspose replaced by Conv2d | `GA/mlir_parser.py:86-102`, `unet/single_layers_mlir_gen.py:60` | Parse `linalg.depthwise_conv_2d_nchw_chw` (or `groups`), with C=1 per group. Transposed conv = conv over the zero-inserted input (stride→dilation of the input) |
| A7 | `mutate()` builds a full trace and analytics for every child and never uses them (dead code, about 2× slower) | `GA/ga_optimizer.py:265-294` | Delete lines 265–294 |
| A8 | MIP: `z` is continuous, and a fractional non-binding `z` is misread by `is_one` | `MS/OptimisationIterations.py:69,73,80` | `cat="Binary"` |

### 6-B. One cost model (R3.3, R2.1, R2.4)
New `GA/cost_model.py`. It is the **only** place energy and latency are computed.
```python
@dataclass
class Breakdown: e_in, e_filt, e_out, e_intra, e_host, e_mul, e_red, total

def counts(snap, arch) -> dict           # N_in, N_filt, N_out, N_intra, unique_in, unique_filt
def energy_breakdown(snap, arch) -> Breakdown
def latency(snap, arch) -> float         # with channel cap + serialization
```
- `N_filt = N_PE · N_PE^col · tmpnum_fil_col` (filter copies loaded).
- `N_intra` = cross-column reduction partials `(l1[C]·l1[R]·l1[S]−1)·tmpnum_out_col·N_PE` times `E_col`, plus cross-PE partials `(l2[C]·l2[R]·l2[S]−1)·tmpnum_out_col` times `E_pe`. Use `interColTransLat`/`interPETransLat` and the new `E_interCol`/`E_interPE`.
- Host level: unique input and filter bits × `E_host`; replicated copies × `E_dev`.
- Latency: `nchan = min(numChannels, ceil(N_PE/banksPerChannel))`. I/O time = `bits / (nchan·chBW) · ceil(N_PE/(nchan·banksPerChannel))`. Compute time = `N_mult·L_mult + N_red·L_red` (subarrays run in parallel).
- `MilpAnalyticalSnapshot` gains `tmpnum_fil_col`-based totals and the l1/l2 C/R/S products.
- Wire it into `pum_milp_objective` (ALL), `ablation_study.compute_energy*`, `Simulation/run_simulation.py` and `cli.py` JSON (store the full breakdown).
- `dram.json` new keys: `numChannels, banksPerChannel, subarraysPerBank, chBW, E_load, E_out, E_host, E_dev, E_interCol, E_interPE`. Every value gets a citation comment in a sibling `dram.sources.md`.
- Tests: `tests/test_cost_model.py`: a hand-computed 1-layer example, the appendix reuse case, and monotonicity checks. For example, adding PEs at fixed work must not lower I/O time below the channel cap.

### 6-C. Real baselines (F1; R3.3, R3.4, R3.8)
Delete the re-weighted branches in `pum_milp_objective`. Every baseline produces a **mapping**, and that mapping is scored by `cost_model`.
| Baseline | Implementation | File |
|---|---|---|
| HEUR (HBM-PIM weight-parallel) | Deterministic: tile K across SIMD lanes (columns) → banks → rows, inputs broadcast. No search. | `GA/baselines/heur.py` |
| ASIC (CoSA) | CoSA objective (utilization + traffic with ASIC buffer levels, **no** PIM layout or reuse terms), optimized with the same GA budget. Alternative: CoSA's MIP via PuLP. | `GA/baselines/cosa.py` |
| PIM-DL | Enumerate tiling factors and loop orders in PIM-DL's order, scored with **its latency model**; keep the minimum latency; 1 h cap per operator | `GA/baselines/pimdl.py` |
| OptiPIM | Bank-level MIP from the OptiPIM paper (PuLP/CPLEX). Report "no feasible solution" honestly where it fails | `GA/baselines/optipim.py` (D4) |
| RANDOM | Uniform feasible sampling at equal evaluations | existing |

### 6-D. Factorial flag (R3.4)
`cli.py`: add `--scheduler {ESO,CONE,SIMPLEX,STAR,LOGIC}`, which sets `numRow = 256 − offset`, separately from `--mapping-framework`. Remove the hard-wired map at `cli.py:45-51`. The output path becomes `Results_rev1/<substrate>/<mapper>__<scheduler>/seed<k>.json`. Add `--shard i/n` and `submit_factorial.sh`.

### 6-E. MIP scheduler (R3.1, R2.5, R1.4)
- `--k --frac --m --auto` arguments. Replace the hard-coded `K//2` (`OptimisationIterations.py:67,128,223`) and `5` (`:74,133`). Fix the coarse right-hand side `min(m, remaining_nodes)`, not `timeSteps−t`.
- `netlist_stats()` (ASAP levels, D, W, f̄) and `auto_params()` (the rule from REVIEWER_RESPONSE_PLAN §R2.5). Log stats, params and wall time.
- `verify_schedule(seq, G)`: replays the sequence, checks precedence, and recomputes the peak memory independently. Assert it equals the reported M. This is the strongest evidence for R3.1.
- Optional, worth testing: count memory in the coarse steps as well (add `M_t ≤ M` for coarse t with an aggregated count). That makes the "look-ahead" actually look ahead at memory, as the paper describes. Compare M with and without it in R1.
- `sweep_grid.sh` (array over the grid) and `plot_runtime.py` / `plot_fig11.py` (the plots currently have no scripts).

### 6-F. GA improvements
**What was measured (prototype, 2026-12-07).** The repo code was not modified. A scratch script reused `evaluate_genome`, `crossover` and `tournament_select` and swapped only the operators. Setup: 32 layers from all 8 models, 10 seeds each, MAGIC, current cost model, production settings (population 256, 50 generations, elite 10, tournament k=3, crossover 0.85, mutation 0.12). "Best" is the best value any run found for that layer. Script and data: `/blue/rewetz/vkamineni/.claude_scratch/mutcmp/` (`mut_compare3.py`, `mut_compare4.py`, `mut_res{3,4}.json`).

| Variant | Median run vs. best | Worst run | Best of 5 seeds | Runs within 1% of best | Evaluations | s/run |
|---|---|---|---|---|---|---|
| **A** current code (immigration 0.8, uniform mutation) | +6.0% | +55.6% | +2.7% | 40% | 12.3k | 1.4 |
| B factor-move *replacing* uniform mutation (p=0.5), immigration 0.8 | +6.1% | +27.5% | +1.8% | — | 12.3k | 1.4 |
| C immigration 0.8 → **0.1** | +3.2% | +36.2% | +0.9% | 51% | 8.7k | 1.0 |
| G C + factor-move as an **extra** operator (30% of children) | +2.8% | +28.6% | +0.7% | 53% | 10.0k | 1.2 |
| H C + pairwise factor-move local search on the best individual | +2.7% | +15.1% | +0.5% | 51% | 8.8k | 1.1 |
| I C + feasibility-seeded initial population | +1.8% | +11.1% | +0.3% | 65% | 23.7k | 2.7 |
| J C + annealed mutation 0.3→0.05 | +2.5% | +41.8% | +0.3% | 57% | 9.9k | 1.1 |
| **K = C+G+H+I+J (proposed)** | **+1.6%** | **+10.6%** | **+0.03%** | **69%** | 26.2k | 3.0 |
| R C run for 500 generations (reference) | +1.3% | +10.6% | +0.5% | 70% | 59.1k | 7.3 |

**What this shows**
- **Your factor-move mutation:** used *instead of* the random reset (B, and an earlier test at p=0.8 with elite 2), it does **not** improve the median. It mainly cuts the worst case (+55.6% → +27.5%). Used **as an extra operator** next to the random reset (G), it helps a little (+3.2% → +2.8%). The biggest benefit of factor moves comes from local search on the best individual (H: worst case +36% → +15%). The likely reason: a random reset can jump between distant factorizations, which factor moves cannot, so the two operators complement each other. We keep both.
- **The largest single problem is the 80% immigration.** Each generation, 80% of the population is replaced by random genomes, and only about 0.26% of random genomes are feasible (measured on an EfficientNet layer: 16k evaluations/s, 0.26% feasible). The GA is therefore close to random search plus 10 elites. Setting it to 0.1 halves the gap.
- **The combined GA (K)** comes within 1.6% of best on the median run and within 0.03% on best-of-5. It is better than or equal to plain C run 10× longer (R), at less than half of R's evaluations. Its worst case improves 5×, which is what makes seed-to-seed results tight enough for R3.6.
- These numbers use the **current** (buggy, F3/F4) cost model. Re-confirm on the fixed model as run R5. The direction should hold, because the operators do not depend on the model.

**The changes, in priority order** (all in `GA/ga_optimizer.py` unless noted):

| # | Change | Exact edit | Why / evidence |
|---|---|---|---|
| F1 | Lower the immigration rate | `cli.py` `--immigration` default `0.80` → `0.1` | Variant C: median +6.0% → +3.2% |
| F2 | **Factor-move mutation** (your idea), as an extra operator | `mutate()`: after the per-gene reset, with probability `p_factor=0.3` pick a dimension; pick a source level with value > 1, a prime factor p (or a product of 1–2 source levels' factors, as in your (4,6,2)→(2,2,12) example), and a target level; move it. Look up the new index with `spec.triple_index[i][triple]` (a dict built in `ProblemSpec.__post_init__`). The product is preserved, so the gene is always valid. | G, H. Turns the stub at L263 into the "prioritized mutation" the paper describes |
| F3 | **Feasibility-aware repair** (factor moves aimed at the violated constraint) | New `repair(spec, g)`: if rows exceed the limit, move factors L0 → L1 → L2; if columns exceed it, L1 → L2/L0; if PEs exceed it, L2 → L0. Up to 8 moves, then penalty. Call it after mutation. | Only 0.26% of random genomes are feasible. Matches the paper's "constraint-aware" claim |
| F4 | Feasibility-seeded initial population | `run_ga`: sample, apply `repair`, keep only feasible genomes, up to the population size (limit of 50·population tries) | Variant I: the largest single gain after F1 |
| F5 | Memetic local search on the best individual | Each generation (or every 5), hill-climb the best genome with single and pairwise factor moves plus loop-order changes (≤ 400 evaluations) | Variant H: worst case +36% → +15% |
| F6 | Mutation annealing | Defaults `--mutation-start 0.3 --mutation 0.05` (the code already supports this) | Variant J |
| F7 | Fitness cache | Memoize `evaluate_genome` by `tuple(genome)` (an LRU dict per run). Elites and duplicates are no longer re-evaluated | Free speed-up |
| F8 | Delete the dead code in `mutate()` (L265–294) | It builds a trace and analytics per child and never uses them | About 2× faster |
| F9 | Reuse results across layers with the same shape | Cache by `(kernel, problem, stride, dilation, arch hash, mapper, scheduler, seed)`. **430 layers but only 115 unique shapes** | 3.7× fewer runs for R2 |
| F10 | Stall-based stopping rule | `--stall-generations 15`: stop when the best has not improved by more than 1e-6 relative for 15 generations, with a cap of `--generations` | Answers R3.6's "stopping rule". Saves time |
| F11 | Graded penalty | Replace the flat `1e18` with `1e15·(1 + Σ relative violation)`, so tournaments prefer near-feasible genomes | Makes selection informative when the population is mostly infeasible |
| F12 | Per-dimension uniform crossover | Swap each dimension's (triple, order) gene with probability 0.5, instead of a single cut point that depends on the order N,K,P,Q,C,R,S | Removes positional bias. Test in R5 |
| F13 | NSGA-II mode for R3.8 | `--multiobjective`: non-dominated sorting plus crowding distance on (energy, latency) gives the front in **one** run instead of a 21-point α sweep, and answers "weighted sum ≠ Pareto" | Simplifies R3.8 |
| F14 | Search the loop order for GEMM too | Currently fixed to comb 3 (`coefficients.py:53-60`). Harmless today because GEMM has no reuse term, but needed once A6 adds depthwise and transposed conv | Correctness |

**Approach changes that make comments easier to answer**
- F2–F5 give a concrete, measurable answer to **R1.3** ("constrained GA is not new"): what we add are product-preserving operators and repair for divisor-triple encodings. The ablation table above (re-run as R5) becomes evidence in the paper.
- F10 and the 5 seeds make **R3.6** a settings table plus IQR bars. The tight best-of-5 (+0.03%) lets us report "best of 5 restarts" honestly.
- F13 (NSGA-II) replaces the weighted-sum argument in **R3.8** with true non-dominated sorting, at the same cost.
- F9 plus the 2–3 s runs make the full **R3.4** factorial with 5 seeds affordable: about 43k runs become about 12k unique runs, under 1 day on `rewetz-b`.
- Moving the baselines to "produce a mapping, score with the shared model" (6-C) answers **R3.3** in one sentence, and stops the GA's weights from deciding the baselines' quality.

### 6-G. Scripts and reproducibility
- One script per figure and table under `GA/figures/` and `MS/figures/`, each reading `Results_rev1/` only. `make_all.sh` regenerates everything. Add a `PROVENANCE.md` table (figure → script → data → git hash).
- Every result JSON records: git hash, all GA settings, seed, dram.json hash, cost breakdown, wall time and number of evaluations.
- Release cleanup (R2.9): remove `cli copy.py`, `jsonfile-saving.py` (duplicate) and `_patch_milp.py` if unused. Add `requirements.txt`, a README with run commands, and a CBC fallback.
