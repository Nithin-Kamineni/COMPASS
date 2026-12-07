# COMPASS — Reviewer Comments + Response Plan

> Working copy of [REVIEWER_COMMENTS.md](REVIEWER_COMMENTS.md). The original file stays unchanged.
> The detailed, step-by-step edits (paper text, rebuttal, runs, code) are in **[REVISION_CHANGES_PLAN.md](REVISION_CHANGES_PLAN.md)**. The rebuttal template is [Overleaf/rebuttal.tex](Overleaf/rebuttal.tex).

**How to read this file**
- 💬 **Reviewer**: the comment, copied word for word, in a grey quote box.
- 🛠 **Plan**: what we will do. Each `- [ ]` is one to-do.
- 🔧 **Code / run**: present only for `[need code]` items. It says what changes in the code and what has to be re-run.
- Tags: `[effort][code][status]`. ⬆ means the code audit raised the original estimate. The reason is given in the item.

**Code audit findings that affect several comments.** These were found while reading the code for this plan. They are listed once here and referenced as **F1–F8** below.

| # | Finding | Where | Affects |
|---|---|---|---|
| F1 | The baselines (ASIC, PIM-DL, HEUR) are the same GA with a re-weighted objective (e.g. `in*1e2 + out*1e3`). They are not the CoSA, PIM-DL or HBM-PIM methods that Sec. 4.4 describes. No OptiPIM code exists. | `milp_analytical.py:280-310` | R3.3, R3.4, R3.8, R1.5 |
| F2 | The PE limit (Eq. con1) is not enforced for COMPASS. A stored result uses up to 960k PEs; the paper says 258,944. The `num_banks` attribute in the MLIR files ranges from 85,536 to 99,194,304. | `layout_metrics.py:103` | R3.2 |
| F3 | The energy objective has no filter-loading term and no intra-subarray (cross-column / cross-PE) term. The fitness uses an I/O energy of 3.98 per bit, while some evaluation paths default to 1.0. Energies are truncated to integers. | `milp_analytical.py:253-312` | R3.3 |
| F4 | The input-reuse term does not match Appendix A. It uses `gcd(P,R)` on the loop *indices* (=1) and `gcd(Q,S)` (=3), multiplies where it should divide, and ignores stride and dilation. | `milp_analytical.py:107-110` | R3.3, results |
| F5 | Depthwise convolutions are modelled as dense (the `groups` attribute is lost). U-Net's ConvTranspose is replaced by a Conv2d. | `mlir_parser.py`, `unet/single_layers_mlir_gen.py:60` | R3.5 |
| F6 | The GA in the code differs from the paper. The code uses population 256 (the paper says 512) and 1 restart (the paper says "restarted multiple times"). The "prioritized mutation" is a commented-out stub. 80% of the population is replaced by random genomes every generation. | `cli.py:110-160`, `ga_optimizer.py:263-304` | R3.6, R1.3, R2.6 |
| F7 | The paper's MIP equations differ from the code. The code is correct for R3.1 (a), (c) and (d). The coarse "look-ahead" steps are not counted in memory (they only enforce precedence). The code's k = min(200, …), not 100. | `OptimisationIterations.py` | R3.1, R2.5, R1.4 |
| F8 | No scripts or data exist for Table 4, Fig. 13, Figs. 14/15, the Ramulator validation (R² = 0.993), Fig. 11 or Table 1 rows 38/55/12/12. No 32-bit multiplier netlist exists. | — | R3.7, R2.1, R3.3 |

Because F1–F4 change every energy number, the plan is **one clean re-run of all results on one fixed code version** (see REVISION_CHANGES_PLAN §4), not patches to individual figures.

---

## Comment tracker

| ID | Tag | Reviewer's point (short) | Plan in one line |
|---|---|---|---|
| [R1.1](#r11) | [medium][no code][❌] | Name collides with [R12], [R13] | Rename the framework through the `\name` macro and regenerate the figures that contain the name |
| [R1.2](#r12) | [medium][no code][❌] | Missing citations [R1]–[R20] | New Related Work section with a positioning table |
| [R1.3](#r13) | [low][no code][❌] | Constrained GA not new | Cite R21–R23; claim the encoding, operators and PIM cost model as the contribution, not "a GA" |
| [R1.4](#r14) | [low][no code][❌] | Decomposition = rolling horizon | Agree; rename it, cite the rolling-horizon literature, describe it as the code does it |
| [R1.5](#r15) | [low][no code][❌] | [5] is ARES, not PIM-DL | Fix the citation; merge the duplicate PIM-DL bib entries |
| [R1.6](#r16) | [medium][no code][❌] | No related-work section; novelty unclear | Covered by R1.2 plus a rewritten contribution list |
| [R2.1](#r21) | [high][need code][❌] | Idealistic architecture | Add channel/bandwidth contention to the cost model and a sensitivity study |
| [R2.2](#r22) | [medium][no code][❌] | Data-flow / host round trips | Describe the layer-by-layer data-flow explicitly and add a figure |
| [R2.3](#r23) | [medium][no code][❌] | MLIR lowering | New "Compilation flow" subsection with a dialect-level figure |
| [R2.4](#r24) | [high][need code][❌] | One memory level only | Model a host/global level explicitly in the cost model |
| [R2.5](#r25) | [high][need code][❌] | k, m tuned empirically | Structure-based rule for k and m, a grid study, and the tuning cost reported |
| [R2.6](#r26) | [medium][need code][❌] | GA population / k-tournament ablation | Sweep both over several seeds and add a figure |
| [R2.7](#r27) | [low][no code][❌] | SIMDRAM ISA / banks / channels | Architecture table plus an ISA paragraph |
| [R2.8](#r28) | [low][no code][❌] | ASPLOS'24 work; existing vs. new MLIR | Cite and compare; add an "existing vs. new" table |
| [R2.9](#r29) | [low][no code][❌] | Code not open source | Release an anonymized artifact |
| [R3.1](#r31) | [high][need code][❌] | MIP formulation incorrect | Rewrite Eqs. 2–9 to match the (correct) code; add the missing constraints |
| [R3.2](#r32) | ⬆[medium][need code][❌] | 4 GB vs. 2.12 GB | Fix the capacity in the paper and the code (F2); enforce the PE limit |
| [R3.3](#r33) | [high][need code][❌] | Incomplete energy model | One complete cost model used for GA, evaluation and every baseline |
| [R3.4](#r34) | [high][need code][❌] | Mapper and scheduler confounded | Mapper × scheduler factorial table |
| [R3.5](#r35) | ⬆[high][need code][❌] | Only 2-D conv formalized | Generic loop-nest formulation, operator-coverage table, depthwise fix |
| [R3.6](#r36) | [medium][need code][❌] | GA not reproducible | Settings table, 5 seeds, median and spread |
| [R3.7](#r37) | [low][no code][❌] | Fig. 11 labels, runtime text | Fix the caption and axes; make the runtimes consistent with the logs |
| [R3.8](#r38) | [medium][need code][❌] | Pareto overstated | Call it an empirical front; add all baselines at equal budget |
| [AE](#ae) | [medium][no code][❌] | Editor's letter | Summary-of-changes letter |

---

## Referee 1

<a id="r11"></a>
### R1.1 — Name collides with existing works `[medium][no code][❌]`
> 💬 **Reviewer:** The name of the proposed framework, COMPASS, collides with two recent PIM related papers using a similar name. See [R12, R13]

🛠 **Plan**
- [ ] **You:** pick a new name. Proposals (check DBLP and Scholar first): **CAMPS** (Compiler-driven AI Mapping and Primitive Scheduling), **PRIMS** (PRImitive scheduling and Mapping for in-memory Systems), **MILAN** (MIP-and-Layout-aware mapping for In-memory Logic Accelerators).
- [ ] Change `\newcommand{\name}` and `\nameNoSpace` (main.tex:129-130), plus the literal "COMPASS" in the abstract and intro (lines 216, 220, 277, 287) and in every caption.
- [ ] Regenerate the figures whose image contains the name: `frameworkNew.png`, `MethadologyBlock.png`, and the legends of the result plots.
- [ ] Rebuttal: thank the reviewer and give the new name. Cite R12 and R13 in Related Work and state how we differ (R12: crossbar *analog* CIM partitioning; R13: processor–PIM protocol).

<a id="r12"></a>
### R1.2 — Missing citations `[medium][no code][❌]`
> 💬 **Reviewer:** The paper does not cite several closely related recent works on compiler-driven mapping and scheduling for PIM/CIM (compute-in-memory) accelerators. See [R1] to [R20].

🛠 **Plan**
- [ ] Add all 23 references plus CINM (R2.8) to `references.bib`. The DOIs are in REVIEWER_COMMENTS.md.
- [ ] New **Section 2 "Related Work"** with four short paragraphs:
  1. CIM/PIM compilers and dataflow mapping (R1, R3–R7, R12, CINM).
  2. PIM scheduling, both inter-layer and multi-task (R2, R8–R11, R13–R20).
  3. Execution-sequence scheduling for in-memory logic (SIMPLE, SIMPLER, STAR, LOGIC, CONE; moved out of Sec. 2.2).
  4. Search-based mapping, both GA and MIP (R21–R23, GAMMA, DiGamma, CoSA, OptiPIM, PIM-DL).
- [ ] Add a **positioning table** with columns: target (analog CIM / digital bit-serial PIM), granularity (bank / subarray / column), logic-level scheduling (yes/no), optimizer, objective. The point the table must make clearly: no prior work couples **logic-level intermediate-row scheduling** with **subarray/column-level layout mapping** through the row budget.

<a id="r13"></a>
### R1.3 — Usage of constrained genetic algorithm is not new `[low][no code][❌]`
> 💬 **Reviewer:** COMPASS's algorithm-level method (Sec. 3.2.2) encodes a mapping as an chromosome, discards candidates that violate the hard mapping constraints, scores the remaining legal candidates with an energy model, and evolves the population via mutation with restarts to avoid local optima. The "chromosome encoding + hard-constraint feasibility filtering + resource-aware fitness + evolutionary refinement" formulation is not new; it is standard practice in the broader constrained-GA-for-hardware-mapping literature, e.g.: [R21, R23] Extends a GA task apper specifically to minimize memory/storage requirement while keeping mappings schedulable, discarding infeasible chromosomes. [R22] Same domain as COMPASS (DNN-to-accelerator mapping): encodes the mapping as a chromosome and evaluates a multi-objective fitness (energy, latency, area) with penalty-based constraint handling. COMPASS's own multi-objective extension uses same idea. None of them are cited in the paper.

🛠 **Plan**
- [ ] Agree that a constrained GA by itself is standard. Cite R21–R23 in Sec. 3.2.2 and in Related Work.
- [ ] Restate the contribution as what is specific to PIM:
  - (i) the divisor-triple encoding, which satisfies the loop-bound constraint by construction;
  - (ii) the **product-preserving factor-move mutation** and constraint repair (new; see REVISION_CHANGES_PLAN §6-F, which has measured results);
  - (iii) the PIM cost model with the input-reuse function f(P,R,Q,S) and the row budget coupled to the scheduler.
- [ ] Rewrite the GA text to match what the code does (F6). For example, infeasible individuals are penalized, not "discarded and replaced".

<a id="r14"></a>
### R1.4 — Hierarchical MIP decomposition (Sec. 3.1.3) is not new `[low][no code][❌]`
> 💬 **Reviewer:** The scheme in Sec. 3.1.3, splitting the netlist into P subproblems, solve each with MIP, overlap consecutive subproblems by only fixing a fraction of each window, and coarsen the granularity of the unfixed look-ahead region, is a standard OR technique known as rolling horizon.

🛠 **Plan**
- [ ] Agree. Rename Sec. 3.1.3 "Rolling-Horizon MIP Scheduling". Cite the rolling-horizon and relax-and-fix literature (e.g. Sethi & Sorger 1991; Dimitriadis et al. 1997; Kopanos & Puigjaner).
- [ ] Describe it as the code does it (F7). Each window commits its first k/2 steps and re-solves the remaining netlist. The coarse tail steps only enforce precedence feasibility; they do not add to memory. Remove "solve each subproblem optimally" (subproblems stop at the time limit).
- [ ] Claim as our contribution only the *application* to peak-memory scheduling of in-memory logic netlists and the parameter rule from R2.5. Do not claim the decomposition itself.

<a id="r15"></a>
### R1.5 — (minor) Baseline mislabeled in Section 4.4 `[low][no code][❌]`
> 💬 **Reviewer:** "Search-Based Mapping [5]. The PIM-DL [5] method performs mapping by enumerating..." — ref [5] is ARES (Cui et al. 2023), not PIM-DL (which is correctly cited as [44] everywhere else in the paper). Looks like a copy-paste error.

🛠 **Plan**
- [ ] main.tex:751: change `\cite{pimdl}` ×2 to `\cite{pimdlGA}`.
- [ ] Rename the bib key `pimdl` (which is ARES) to `ares2023`, merge the two PIM-DL entries (bib lines 3442 and 3554), and cite ARES in Related Work.
- [ ] Rebuttal: thank the reviewer; corrected.

<a id="r16"></a>
### R1.6 — Novelty beyond combining methods; no related-work section `[medium][no code][❌]`
> 💬 **Reviewer (additional questions):** …The paper does not clearly explain what is new beyond applying and combining existing methods. It also lacks a dedicated related-work section and omits several relevant studies.

🛠 **Plan**
- [ ] The Related Work section from R1.2.
- [ ] Rewrite the contribution bullets (main.tex:280-288) so each names something new and measurable: the coupled two-level formulation; the rolling-horizon MIP with the parameter rule; the PIM cost model with input reuse; the factor-move GA; and the factorial result showing how much of the gain comes from each level (R3.4).

---

## Referee 2

<a id="r21"></a>
### R2.1 — Idealistic PIM architecture and topology `[high][need code][❌]`
> 💬 **Reviewer:** The authors implementation appears to be dependent on an idealistic underlying PIM architecture and topology/physical layout. For example, when determining performance objectives, the latency for data transfer from the host to the PEs and for computation does not account for back-pressure, communication traffic, and PEs with non-uniform (placement-dependent) access times.

🛠 **Plan**
- [ ] State the execution model plainly. Data is placed before compute; commands are issued by the memory controller in a static order; there is no dynamic arbitration *inside* a subarray. Contention happens on the **channels**, and we now model it.
- [ ] Add a contention-aware latency model:
  - transfers are limited by `numChannels × chBW`;
  - banks share a channel, so transfers serialize by `ceil(N_PE / (numChannels·banksPerChannel))`;
  - cross-bank and cross-channel transfers cost more than within-bank transfers (placement-dependent).
- [ ] Sensitivity study: channels ∈ {1, 2, 4, 8} and bandwidth ×{0.5, 1, 2}. Show that the mapper ranking and energy gains hold.

🔧 **Code / run**
- `dram.json`: add `numChannels`, `banksPerChannel`, `subarraysPerBank`, `chBW`, and `E/L_interBank`.
- `milp_analytical._channels_for_pe_sys`: cap at `numChannels`. Bandwidth currently grows without limit as PEs are added.
- `cost_model.latency()`: add the serialization and placement terms. Use the same function for fitness and evaluation (R3.3).
- Run: re-run the main results, plus the sensitivity array on 3 models (about 2 h of wall time).

<a id="r22"></a>
### R2.2 — Data-flow is unclear (pipelining vs. host round trips) `[medium][no code][❌]`
> 💬 **Reviewer:** The exact data-flow is unclear to me. One would reason, if there are a sequence of convolutional layers, execution would be pipelined and mapping/placing sequences of operators closer to each other would result in better performance. Isi t assumed for each operation, a round trip to the host is performed?

🛠 **Plan**
- [ ] Answer directly. Layers execute one after another, and each layer is mapped independently. A layer's outputs leave the subarrays (output transmission) and the next layer's inputs are loaded according to that layer's layout. That is **one round trip per layer**, not per operation. Inside a layer there is no host traffic between operations.
- [ ] Add a short "Execution model" paragraph and a timeline figure in Sec. 3: load filters → load inputs → bit-serial MUL/RED → write outputs.
- [ ] Present inter-layer pipelining and fusion (keeping outputs in place when the next layer's layout allows it) as a limitation and future work. Optionally, give an upper bound on the saving: the output transmission energy share, which we already compute.

<a id="r23"></a>
### R2.3 — MLIR lowering path and optimization level are unclear `[medium][no code][❌]`
> 💬 **Reviewer:** I don't get a good feel of exactly how the authors lower a PyTorch model through various MLIR dialects and at what exact level of abstraction, the optimization is performed.

🛠 **Plan**
- [ ] New subsection "Compilation Flow" with a figure: PyTorch → torch-mlir (`torch` dialect) → `linalg`-on-tensors → per-layer extraction of `linalg.conv_2d_nchw_fchw` / `matmul` / `batch_matmul` → loop bounds, stride and dilation → GA mapping + scheduling library → mapping descriptor and command sequence.
- [ ] State that the optimization happens at the **Linalg named-op level**: loop bounds and iterator types come from the op's indexing maps.
- [ ] **You:** confirm the torch-mlir version, and whether the mapping is lowered back into IR (tiling/permutation) or only emitted as a descriptor.

<a id="r24"></a>
### R2.4 — Only one memory/cache level is modeled `[high][need code][❌]`
> 💬 **Reviewer:** Along these lines, it appears the authors only model one level of cache, e.g., there is no notion of global and dis-aggregated memory in the system or different cache levels? If so, this a major oversimplification of a realistic system.

🛠 **Plan**
- [ ] Clarify the hierarchy: host memory → PIM device (channel → bank → subarray). The subarray rows are both storage and compute, so PIM has no cache levels between the bank and the compute. Name the levels explicitly in the text and in the architecture table (R2.7).
- [ ] Add a **host/global level** to the cost model:
  - unique tensor bytes are paid once at `E_host` (the host link);
  - replicated copies are paid at `E_dev` (in-device bank/row-buffer copy, e.g. RowClone for SIM-DRAM, the tile buffer for MAGIC).
  
  This also makes filter and input replication visible (it links to R3.3).
- [ ] Present disaggregated or multi-device memory as out of scope.

🔧 **Code / run**
- `cost_model.energy()`: split traffic into `unique_bytes·E_host + (total−unique)·E_dev`, with both parameters in `dram.json`. This is part of the main re-run; no separate run is needed.

<a id="r25"></a>
### R2.5 — Empirical k and m tuning; tuning cost not counted `[high][need code][❌]`
> 💬 **Reviewer:** I assume the k and m were determined empirically using a fixed problem, with a fixed number of constraints? If this is indeed the case, it is misleading to take the result of this then only consider the solving time with the optimal empirical values of k and m. I think what would make more sense is to develop a set of heuristics to tune these parameters at low cost for different problem sets, and to account for this cost.

🛠 **Plan**
- [ ] Add a **structure-based rule** that costs O(|V|+|E|), well under 1 s. Compute ASAP levels, depth D, maximum level width W and mean fan-out f̄. Then:
  - `k = clamp(4·W·⌈f̄⌉, 50, k_max)`;
  - commit fraction = 0.5;
  - `m = ⌈|V|/D⌉` (one coarse step ≈ one topological level).
- [ ] Grid study: k ∈ {50, 100, 150, 200} × fraction ∈ {0.25, 0.5, 0.75} × m ∈ {1, 3, 5, 10}, on MAJ and NOR adders (4–32 bit), mul8/16 and ISCAS c432–c5315.
- [ ] Report the rule's peak memory against the grid best, and the **total CPU-hours of the grid against one rule-based run**. This is the tuning cost the reviewer asked for. Replace Fig. 7(a–d) with the grid results.

🔧 **Code / run**
- `OptimisationIterations.py`: make the hard-coded `K//2` (fraction) and `5` (m) into arguments (`--k --frac --m --auto`). Add `netlist_stats()` and the rule. Also fix the coarse right-hand side `min(5, timeSteps-t)`, which should use the remaining nodes.
- `main.py`: `--auto` uses the rule. Today the paper says k = 100 but the code uses `min(200, …)`.
- Run: 48 grid points × about 20 netlists as one sbatch array (CPLEX, 1 h per window). This is the longest job, so **start it first**.

<a id="r26"></a>
### R2.6 — Ablations for GA population size and k-tournament `[medium][need code][❌]`
> 💬 **Reviewer:** When performing the genetic-based search optimization, the authors introduce two other hyper-parameters, the population size and the k-tournament value, which appear to be determined empirically. While understandable, ablations should be performed for each.

🛠 **Plan**
- [ ] Sweep population ∈ {64, 128, 256, 512} × k ∈ {2, 3, 5, 8} × 5 seeds, on 12 representative layers (both substrates), at equal generations. Then repeat at an **equal evaluation budget**.
- [ ] Add a figure: median energy (normalized to the best-known value) and runtime against population, one line per k. Choose the defaults from it and say so.

🔧 **Code / run**
- No GA change is needed: `--population` and `--tournament-k` already exist. Add the sweep wrapper `Ablasian_Studies/sweep_pop_k.sh` (array job) and a plot script. About 1k runs, about 12 CPU-h.

<a id="r27"></a>
### R2.7 — SIMDRAM ISA, bank organization and channels `[low][no code][❌]`
> 💬 **Reviewer:** For the SIM-DRAM architecture, the ISA and bank organization was not made clear. Were multiple independent channels considered? Where commands interleaved?

🛠 **Plan**
- [ ] Add an architecture table for both substrates: channels, ranks, banks per channel, subarrays per bank, rows × columns, reserved rows, timing and energy. The numbers must equal `dram.json` (see R3.2).
- [ ] ISA paragraph. SIMDRAM `bbop` instructions are expanded by the controller's control unit into µPrograms of AAP/AP commands (triple-row activation on the B-group rows; DCC rows for NOT). MAGIC uses NOR/INV row operations.
- [ ] State that independent channels are modeled, and that commands to different banks are interleaved by the controller (bank-level parallelism, as in SIMDRAM), while each subarray executes its own µProgram sequentially.

<a id="r28"></a>
### R2.8 — Missing related work; existing vs. new MLIR infrastructure `[low][no code][❌]`
> 💬 **Reviewer:** I do feel some related work is inadequately cited, e.g., <https://dl.acm.org/doi/abs/10.1145/3622781.3674189>, and it is unclear what of the existing MLIR infrastructure is open-sourced/existing versus developed for the paper.

🛠 **Plan**
- [ ] Cite the ASPLOS'24 paper (CINM / Cinnamon, a compilation infrastructure for CIM/CNM; confirm from the DOI). Compare: CINM lowers to device dialects at bank/crossbar granularity, while we optimize the layout at subarray/column level and the logic-level schedule.
- [ ] Add a small "existing vs. developed" table:
  - Existing: torch-mlir, MLIR Linalg, CPLEX/PuLP, the SIMDRAM/MAGIC synthesis flows.
  - Developed: single-layer extraction pass, Linalg parser, GA mapper, analytical cost model, MIP scheduler and command emission.

<a id="r29"></a>
### R2.9 — Code is not open-sourced `[low][no code][❌]`
> 💬 **Reviewer:** Is there any reason the codes are not open sourced?

🛠 **Plan**
- [ ] **You:** decide how to release: an anonymized artifact now (anonymous.4open.science or Zenodo) and the public repo on acceptance. Choose a license.
- [ ] Prepare a clean release: remove `cli copy.py`, logs and stale results; add a README with one command per figure and a `requirements.txt`. CPLEX is commercial, so document the academic license and add a CBC fallback for small runs.

---

## Referee 3

<a id="r31"></a>
### R3.1 — MIP formulation is incorrect `[high][need code][❌]`
> 💬 **Reviewer:** The stated MIP is incorrect. 1) In equation 5, the difference is written in the wrong order, causing the number of processed nodes to decrease rather than increase. 2) Decision variables are defined continuous instead of discrete 0, 1. 3) The index out of bound is not taken care of, when t = |V|. 4) Nothing prevents a node (especially a sink node) from being released before it has been processed.

🛠 **Plan.** The reviewer is right about the **paper**. The code already has (1), (3) and (4) right (F7).
- [ ] (1) Eq. 5 → `Σ_i x_{i,t} − Σ_i x_{i,t−1} = 1` (the code has it this way: `OptimisationIterations.py:130`).
- [ ] (2) `x_{i,t} ∈ {0,1}`. For z, either declare it binary or keep it continuous and add a one-line proof that integrality is implied.
- [ ] (3) `T = {0,…,|V|}` with `x_{i,0} = z_{i,0} = 0` (inputs `x_{i,0} = 1`). The forward constraints hold for t ≤ |V|−1.
- [ ] (4) Add `z_{i,t} ≤ x_{i,t}` (already in the code at `:138-140`). State the output policy.
- [ ] Also fix: the parentheses and input exclusion in Eq. 4 (`Σ_{i∈V\I}(x_{i,t} − z_{i,t−1})`); the garbled sentence at line 485; the missing comma in Eq. 1. Replace "optimal" with "best found within the time limit (gap reported)" wherever CPLEX stopped at the limit.

🔧 **Code / run**
- Make z binary in the code too (`cat="Binary"`). Today z is continuous and a non-binding fractional z is misread by `is_one()`. Re-run the 4–8-bit monolithic MIPs (minutes) to confirm M is unchanged.
- Add a `verify_schedule()` checker that replays the sequence and recomputes peak memory independently. Report "verified" in the table; this is also the best rebuttal evidence.

<a id="r32"></a>
### R3.2 — Hardware capacity is inconsistent (4GB vs. 2.12GB) `⬆[medium][need code][❌]`
> 💬 **Reviewer:** The hardware capacity is inconsistent (4GB instead of 2.12GB) : An unstated two-bit factor may exist, please mention it (Sorry if I missed it, double checked though). This must be resolved because capacity drives feasibility, utilization, and energy.

🛠 **Plan.** ⬆ The estimate went up because the code does not enforce *any* capacity (F2).
- [ ] **You:** choose the configuration. Recommended: 8192 banks × 32 subarrays × 256×256 = 2³⁴ bits = **2 GiB**. "8092" is a typo, and there is no 2-bit factor.
- [ ] Paper: correct line 650; state the usable capacity after the reserved rows (ESO 240/256 rows → 1.875 GiB; CONE fewer).
- [ ] Rebuttal: thank the reviewer. The "4 GB" was wrong; the capacity is now enforced as a hard constraint in all runs.

🔧 **Code / run**
- Add `numBanks` and `subarraysPerBank` to `dram.json`. Enforce `N_PE ≤ 262,144` in `evaluate_genome` for **every** mapper (re-enable `layout_metrics.py:103`). Ignore or regenerate the inconsistent `num_banks` MLIR attributes (85,536 … 99,194,304).
- Part of the main re-run.

<a id="r33"></a>
### R3.3 — Energy model (Eq. 25) is incomplete and not used consistently `[high][need code][❌]`
> 💬 **Reviewer:** Eq. (25) counts only input/output transfers and compute energy. It omits filter-loading and intra-subarray transfers. Yet Table 4 and Fig. 13 report both costs. Please clarify which energy model the GA optimizes, and use the same complete model for optimization, evaluation, and all baselines.

🛠 **Plan**
- [ ] One complete energy model:
  `E = (N_in + N_filt)·D·E_load + N_out·D·E_out + N_intra·D·E_intra + N_PE·(N_mult·E_mult + N_red·E_red)`,
  with N_filt and N_intra defined in Sec. 3.2.1. Replace Eq. 25 (and the latency equation) with it.
- [ ] The **same function** scores GA fitness, the evaluation tables and figures, and every baseline's final mapping. Say this in Sec. 4.4.
- [ ] Rebuttal: the reviewer is right; the model is now complete and shared everywhere. All numbers are regenerated.

🔧 **Code / run**
- New `cost_model.py` with `energy_breakdown()` and `latency()`, called from `pum_milp_objective`, `ablation_study.compute_energy*`, `run_simulation.py` and the cli JSON writer.
- Fix F3 (knob mismatch, int truncation) and F4 (the input-reuse gcd bug).
- Baselines become real methods, not re-weighted GAs (F1; see R3.4).
- Full re-run (§4 of the changes plan).

<a id="r34"></a>
### R3.4 — 30.15% gain confounds mapper and scheduler effects `[high][need code][❌]`
> 💬 **Reviewer:** The claimed 30.15% gain confounds mapper and scheduler effects. Section 4.5 fixes the COMPASS schedule for all mappers. Section 4.6 instead gives COMPASS MIP scheduling and baselines CONE scheduling. A matched factorial ablation is necessary.

🛠 **Plan**
- [ ] Full factorial, per substrate: mapper ∈ {COMPASS-GA, ASIC/CoSA, PIM-DL, HEUR, OptiPIM} × scheduler ∈ {MIP (ours), CONE}. Every cell is scored with the R3.3 model.
- [ ] New table: geometric-mean energy per cell, plus a decomposition into mapper effect (fixed scheduler), scheduler effect (fixed mapper) and interaction.
- [ ] Replace the single "30.15%" in the abstract, intro and Sec. 4.6 with the decomposed numbers.

🔧 **Code / run**
- `cli.py`: add a `--scheduler {ESO,CONE,...}` flag that sets the row budget independently of `--mapping-framework`. Today ALL→ESO and baselines→CONE are hard-wired (`cli.py:45-51`).
- Implement the baselines as described in the paper (F1): HEUR as a deterministic rule; CoSA's objective; PIM-DL's enumeration under a 1-hour cap; OptiPIM (**you:** where did the current OptiPIM numbers come from?).
- Run: about 13.7k GA runs, about 170 CPU-h, about 2 h of wall time as arrays.

<a id="r35"></a>
### R3.5 — Method formalized only for 2-D convolution `⬆[high][need code][❌]`
> 💬 **Reviewer:** The method is formally described only for 2-D convolution. Yet the paper claims end-to-end BERT and U-Net results. It does not state operator coverage, fallback execution, inter-layer traffic, numerical accuracy, or model correctness.

🛠 **Plan.** ⬆ The estimate went up because depthwise and transposed convolutions are currently mis-modeled (F5).
- [ ] Generalize Sec. 3.2.1 to a **generic loop nest**. Conv2D, GEMM/batch-GEMM (5 loops, as in the code) and depthwise conv (a groups dimension) become instances. Give the GEMM equations explicitly.
- [ ] **Operator-coverage table** per model: mapped ops (conv, matmul, batch_matmul) against host-fallback ops (softmax, LayerNorm, GELU, pool, BN, add). Give the share of MACs that is mapped (BERT: the 73 matmuls ≈ >99% of MACs; the 635 elementwise ops run on the host and are reported separately).
- [ ] Inter-layer traffic: one output write plus the next layer's input load (R2.2).
- [ ] Accuracy and correctness:
  - Mapping and scheduling only reorder exact integer (16-bit fixed-point) operations, so results are bit-identical to an INT16 reference.
  - Report INT16 vs. FP32 accuracy for the 8 models.
  - Add a functional check: simulate a few small mapped layers at bit level and compare to NumPy.

🔧 **Code / run**
- `mlir_parser`: read `linalg.depthwise_conv_2d_*` and `groups`; model a transposed conv as a conv over the zero-inserted input (fixes U-Net).
- Add a small `functional_check.py`.
- INT16 accuracy: a torchvision/HF script on HiPerGator GPUs (**you:** confirm datasets are available, e.g. ImageNet val).

<a id="r36"></a>
### R3.6 — GA is not reproducible `[medium][need code][❌]`
> 💬 **Reviewer:** The GA is not reproducible. Key settings are absent: seed count, restarts, generations, mutation rate, stopping rule, selection policy, and reporting policy.

🛠 **Plan**
- [ ] Add a table "GA settings" with: population, generations, crossover (single-point, 0.85), mutation (rate and operator), tournament k, elitism, immigration, restarts, **seeds (0–4)**, stopping rule (fixed generations, or no improvement for G generations), and reporting (best of restarts per layer; median and IQR over seeds).
- [ ] Re-run the main results with 5 seeds and show error bars or IQR in Figs. 14/15.
- [ ] Make the text match the code (F6).

🔧 **Code / run**
- Write all settings and the seed into every result JSON. Add the `--stall-generations` stopping rule. 5 seeds are included in the main re-run (×5 CPU, still under 1 day of wall time as arrays).

<a id="r37"></a>
### R3.7 — Fig. 11 labels, caption and runtime claim are inconsistent `[low][no code][❌]`
> 💬 **Reviewer:** Fig. 11 is inconsistent. Both x-axes say "Addition Resolution," while the caption claims one panel is multiplication. Its "under 10 hours" statement also conflicts with the reported 11-hour 32-bit result.

🛠 **Plan**
- [ ] Both panels are adders: (a) MAGIC and (b) SIM-DRAM. Fix the caption, and redraw with panel titles. Optionally add multipliers as a separate panel.
- [ ] Use one runtime statement everywhere (caption, line 659, line 669), taken from the logs. The 32-bit run has no completed log yet, so either finish it or state the measured value.
- [ ] Also fix the node/edge counts (logs: 96/146, 200/306, 408/626) and the "12 h / X" claim for 16-bit (a 6 h run returned M = 7). Check the "32-bit multiplication" row of Table 3: there is no 32-bit multiplier netlist.

<a id="r38"></a>
### R3.8 — Pareto dominance is overstated `[medium][need code][❌]`
> 💬 **Reviewer:** The claimed Pareto dominance is overstated. Fig. 16 omits PIM-DL and OptiPIM. A weighted-sum GA gives an empirical frontier, not a proven Pareto-optimal boundary.

🛠 **Plan**
- [ ] Agree. Rephrase as an "empirical non-dominated front obtained by a weighted-sum sweep" and remove "Pareto-optimal boundary" and "dominates".
- [ ] Add PIM-DL and OptiPIM. Give every method the **same evaluation budget**: today COMPASS gets 100 generations × 3 restarts while the baselines get 25 × 1. Score all of them with the R3.3 model.
- [ ] Show it for 3 models (not only ResNet50). Report hypervolume relative to a common reference point.

🔧 **Code / run**
- `aggregate_pareto.py` / `aggregate_other_frameworks.py`: equal budgets, add the PIM-DL/OptiPIM series, compute non-dominated filtering and hypervolume. Small runs (about 1 h of wall time).

---

<a id="ae"></a>
## Editor's letter `[medium][no code][❌]`
> 💬 **Editor:** …The paper appears to be missing several related works. Please position the works wrt to several of the works suggested by reviewer R1. Please take a look at the concrete questions and errors raised by all reviewers, in particular R2 and R3.

🛠 **Plan**
- [ ] Cover letter in `rebuttal.tex` with a numbered summary of major changes: Related Work; corrected MIP; one cost model; real baselines plus the factorial; capacity fix; GA settings, seeds and ablations; operator coverage; new name.
- [ ] Marked-up PDF: `latexdiff` of the original vs. the revised `main.tex`.
