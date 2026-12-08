# GUIDE — OptiPIM

*Per-paper cheat sheet. The general rules for explaining are in the root `CLAUDE.md`.*

## Paper facts
- **PDF:** `OptiPIM/OptiPIM.pdf`
- **Title:** *OptiPIM: Optimizing Processing-in-Memory Acceleration Using Integer Linear Programming.*
- **Authors:** Jiantao Liu and Minxuan Zhou (equal contribution), Yue Pan, Chien-Yi Yang, Lana Josipović, Tajana Rosing. ETH Zürich, Illinois Institute of Technology, UC San Diego.
- **Venue:** ISCA '25 (52nd International Symposium on Computer Architecture), Tokyo, June 2025. DOI [10.1145/3695053.3731041](https://doi.org/10.1145/3695053.3731041). Open access (CC BY 4.0). Code: [github.com/ETHZ-DYNAMO/OptiPIM](https://github.com/ETHZ-DYNAMO/OptiPIM), archive [10.5281/zenodo.15103915](https://doi.org/10.5281/zenodo.15103915).
- **Text copy:** `OptiPIM/paper_text.txt` (from `pdftotext`, no `-layout`). Math is badly garbled: Greek letters, italic variable names (𝑥, 𝑜, 𝑓, Num…), subscripts, ∏/∑ signs and Θ() mostly vanish or become `�`, so Equations 1–20 and Table 1 are hard to read in text. Table 2's timing names (tRCD etc.) are lost; only the numbers remain. Check the PDF for any formula.
- **Page numbers:** printed pages 867–883 (17 pages). Body 867–879, references 879–881, artifact appendix 881–883. PDF page 1 = printed page 867 (printed = PDF page + 866).
- **Figures:** `OptiPIM/Figures/Figure_01.png` … `Figure_15.png` (each image includes its caption). Figs 3, 5, 6 and 12 are loop-code listings and are included. Fig 6(b) contains a small table of coefficients; it is part of the figure. Tables 1–2 are not saved as images; use the text copy.

## The paper in plain words (cheat sheet)

**The problem.** Processing-in-memory (PIM) chips do math inside the memory, so data doesn't have to travel to the CPU. But a PIM chip is picky: the data must sit in memory in *exactly* the arrangement the computation needs (which row, which column, which bit). So for every operation (e.g., a convolution) you must choose a **mapping**: how to split the loops, which bank does what, and how the data is laid out. There are a huge number of choices. Today's PIM chips pick one with hand-made rules (**heuristics**) or slow trial-and-error search. Both leave speed on the table.

**Why existing tools don't fit.** Mapping tools for normal AI accelerators ("ASIC" tools like Timeloop and COSA) assume the chip can fetch any data from its buffers. They ignore the in-memory layout. They also over-count data: COSA's way of estimating how many input values are needed is off by **70% on average**; OptiPIM's is off by **~3%** (§3.2.2, Fig 7).

**The key idea.** Write the mapping problem as an **integer linear program (ILP)**, a math puzzle with whole-number unknowns, a cost to minimize, and rules (constraints). Then let an off-the-shelf solver (Gurobi) find the *provably best* answer under the cost model. Three ingredients make this possible:
1. A **layout-aware loop form** with exactly three levels: which PIM unit, which memory column, and what order in time (§4.2, Fig 5).
2. **Flexible indexing**: the paper proves only **6** ways (3! for 3 levels) to number elements across the three levels are valid, so they can all be included cheaply (§4.3, Fig 6).
3. An **accurate cost model**: compute + input loading + output gathering, matched to each chip (§5.5).

**The two PIM chips used (both simulated, built on HBM2E memory):**
| | HBM-PIM (Samsung) | SIMDRAM |
|---|---|---|
| Type | Near-bank processing (NBP): small SIMD math unit (NBU) beside each pair of banks | Processing-using-memory (PuM): DRAM cells themselves compute by opening several rows at once |
| Analogy | A calculator bolted to the end of each warehouse aisle | The shelves themselves do sums, one bit at a time |
| Data layout | Horizontal: a value's bits sit side by side in a row | Vertical: a value's bits are stacked down a column (bit-serial) |
| What's stored in memory | Weights only; inputs/outputs go in registers | All operands (inputs, weights, outputs) |
| Bottleneck in results | Moving inputs in (input loading) | The bit-serial compute itself |
| Can sum inside memory? | Yes (multiply-accumulate in the NBU) | No: partial products go to the host to be added |

**The flow (Figure 8):** blue = existing MLIR parts, red = new parts added by OptiPIM.
```
 PyTorch model
      |  Torch-MLIR (existing)
      v
   linalg            (MLIR's "math on arrays" layer)
      |
      v
 [ MILP optimization pass ]  <-- Gurobi solves the ILP: loop sizes per level,
      |                          indexing choice, PUs per operator
      v
 [ linalg -> OptiPIM representation ]  (3-level loop nest, Fig 5/12)
      |
      v
 [ Codegen ] --> instructions for HBM-PIM or SIMDRAM
                 (AAP row operations for SIMDRAM; register/memory
                  allocation + reads/writes for HBM-PIM)
```

**The 3-level loop form (Fig 5), with each original loop variable split into three pieces:**
```
Level 2  PU allocation         spatial  -> which PIM unit (bank) gets the work
Level 1  Column allocation     spatial  -> which columns inside one memory row
Level 0  Computation schedule  temporal -> what happens step by step, row by row
index  x = d*x2 + e*x1 + g*x0     (d, e, g = one of 6 valid combos, Fig 6b)
```

**Key ideas by section:**
- **§2.1–2.2, Fig 1:** HBM stack, an HBM-PIM bank (row → sense amps → registers → SIMD NBU) and a SIMDRAM bank (bits in a column, "activate-activate-precharge" (AAP) operations do bit-serial logic). Explains why each forces a specific data layout.
- **§3.1, Fig 2:** A tiny 1D convolution (8 outputs, 6-tap filter) mapped two ways. Mapping 1 = weight-stationary, 8 time steps. Mapping 2 = 6 time steps but must copy filter values 4 times. Shows the reads/writes and rows/columns each one needs on HBM-PIM (1 row/6P columns vs. 3 rows/8P columns) and SIMDRAM (17P rows/6 columns vs. 11P rows/8 columns). Point: layout decides most of the cost.
- **§3.2, Fig 3:** Four problems with ASIC-style mappings on PIM: unknown layout inside a bank, useless loop reorderings that describe the same mapping, only stride-1 indexing, and inaccurate cost estimates.
- **§3.3:** HBM-PIM's own heuristic (spread the weight matrix across SIMD lanes and banks) was designed for matrix-vector multiply. It may not use all lanes and ignores the parallelism-vs-copying trade-off. Exhaustive search is too slow.
- **§4.1, Fig 4:** One general hardware model: PIM units (each with rows × columns of local memory and a compute speed) joined by a hierarchical interconnect to the host. HBM-PIM and SIMDRAM are just different parameter settings. Four cost types: data layout, compute, data loading, output gathering.
- **§4.2–4.3, Figs 5–6:** The 3-level loop form and the 6 valid indexing combinations, with a short proof (for L levels: L! combinations).
- **§5, Table 1:** The ILP. Loop sizes are chosen from the divisors of each original loop bound with one-hot (yes/no) variables. Constraints: PUs ≤ available, columns ≤ row size, stored data ≤ column height. Objective = compute + output + input cost (Eq. 20).
- **§5.3, Fig 7:** New formula for "how many distinct input values does a column need?" (Eq. 11). ~3.2% average error vs. COSA's >70%.
- **§5.6:** Multi-operator mode: the ILP also splits the PUs between several layers at once.
- **§6:** Setup. Gurobi v11.03. HBM2E, 32 banks/channel, 16 channels/stack, 1 kB rows, 256-bit data path, 500 GB/s to host (Table 2). HBM-PIM uses 16-bit floating point; SIMDRAM 16-bit fixed point. Performance comes from an **analytical model** checked against Ramulator 2 with PIM extensions (not from real hardware).
- **§7.1, Fig 9:** On 12,000 random mappings, the analytical model matches the simulator with R² = 0.993 (HBM-PIM) and 1.000 (SIMDRAM).

**Results (§7, numbers from the paper):**
- **SIMDRAM (Fig 10a,b):** OptiPIM is **2.3×** faster than the heuristic, **2.0×** faster than PIM-DL's genetic search, **1.1×** faster than the ASIC (COSA) method (averages). Compute dominates SIMDRAM, so layout costs matter less here.
- **HBM-PIM (Fig 10c,d):** OptiPIM is **72.8×** faster than the HBM-PIM heuristic, **1.8×** faster than PIM-DL, **25.4×** faster than ASIC. Input loading dominates HBM-PIM. On BERT (mostly matrix-vector) the heuristic is only 2.4× slower.
- **Per-operator (Fig 11) and one example layer (Fig 12, ResNet-50 Conv12 on HBM-PIM):** heuristic input-loading cost 3,784,704 vs. OptiPIM 18,432. ASIC has the lowest compute cost (936) but high input loading (1,806,336).
- **Ablation (Fig 13):** Accurate cost estimation gives 4.8× (UNet) / 3.5× (VGG16) on HBM-PIM with base indexing, and 6.6× / 3.5× with OptiPIM indexing. On SIMDRAM only 2.4–4.4%. Flexible indexing gives 1.2× (base estimate) / 1.6× (OptiPIM estimate) on UNet and almost nothing on VGG16 (its loop sizes share no common factor >1).
- **Optimality and speed (§7.5.3):** optimal answer in **1–209 s per operator** on a 16-core laptop CPU (the abstract says "within 4 minutes"). Exhaustive search on 70 server cores needed **9,800 s (2.7 h)** per operator on average.
- **Memory scaling (Fig 14):** vs. splitting memory evenly between layers, OptiPIM is 43.6% / 30.6% / 28.7% faster on SIMDRAM and 18.5% / 7.3% / 1.4% on HBM-PIM at 8 / 16 / 32 GB. The X marks VGG16 at 8 GB-Even (no result shown).
- **LLMs (Fig 15):** Llama-3 8B and "14B" prefill on a 128 GB, 8-stack HBM-PIM. Latency grows with sequence length (about 0.13–0.9 s for 8B, 0.24–1.6 s for 14B, read off the bars, at 1 GHz). The 14B model is split into groups that run one after another.

**Limitations / what's left out (be honest):**
- **All simulated.** No real HBM-PIM or SIMDRAM chip. Results come from an analytical model checked against Ramulator 2.
- **"Optimal" means optimal under its own cost model** and its 3-level loop form, with perfect factorization (loop sizes must divide evenly).
- **Static shapes only.** LLM decode (shapes change each step) isn't handled. Only the prefill stage is tested (§7.7).
- **Performance only.** No energy numbers.
- **Digital PIM only.** Analog crossbars (CimLoop's area) are out of scope.
- **Headline mismatch:** the abstract says "at least 1.9×" faster than heuristics/search, but §7.2.2 reports 1.8× over PIM-DL on HBM-PIM, and the ASIC gap on SIMDRAM is only 1.1×.
- **Codegen is partly outside MLIR:** the artifact appendix (A.1) says instruction generation from the loop nest is done in their Ramulator-based simulator and "can be integrated" into MLIR later.
- Models are taken as convolution and fully-connected layers only (A.3.3). Attention/other ops beyond matrix shapes aren't detailed.

**Link to CINM:** OptiPIM is also built on MLIR (Torch-MLIR → linalg), but it is not a dialect stack like CINM. It is one optimization pass that picks the mapping. It is exactly the kind of cost model CINM leaves empty (CINM §3.3).

## Figure / table guide
Figure images: `Figures/Figure_NN.png`. Tables: text copy only.

| Item | Where | What it shows |
|---|---|---|
| Fig 1 | §2.1, p.868 | (a) HBM stack: DRAM dies on a logic die, banks around TSV/IO logic. (b) HBM-PIM bank: row → local sense amp → registers → SIMD NBU, 256-bit path. (c) SIMDRAM bank: bits stored down a column, AAP bit-serial compute |
| Fig 2 | §3.1, p.869 | 1D convolution example: (a) the loop; (b) time-step schedules of Mapping 1 vs. 2; (c) layouts and reads/writes on HBM-PIM (RFA/RFB registers, NBU); (d) layouts on SIMDRAM (17P vs. 11P rows) |
| Fig 3 | §3.2, p.870 | An ASIC-style (COSA) loop nest for the same conv, with four orange labels: Ineffective Permutation, Inflexible Indexing, Unknown Layout, Inaccurate Modeling |
| Fig 4 | §4.1, p.871 | (a) General PIM model: PIM units (data layout + compute), hierarchical interconnect, host (data loading, output gathering), with row size/#rows/throughput/bandwidth parameters. (b) HBM-PIM: physical vs. abstract model (2× bank per NBU). (c) SIMDRAM: bank-level and subarray-level versions |
| Fig 5 | §4.2, p.871 | (a) OptiPIM's 3-level loop nest (PU allocation / column allocation / computation scheduling) for the conv, with coefficients in pink. (b) How it lands on hardware: filter/input/output blocks in each bank, compute below, interconnect |
| Fig 6 | §4.3, p.872 | (a) Splitting one loop x into x2, x1, x0 with index x = d·x2 + e·x1 + g·x0. (b) Table of the 6 valid (d, e, g) combinations |
| Table 1 | §5, p.873 | ILP variables: output variables (loop bounds, coefficients), internal binary variables, application constants (divisors, loop sets), architecture constants (bandwidth, precision, SIMD throughput, component counts) |
| Fig 7 | §5.3.3, p.874 | Scatter plots, estimated (x) vs. exact (y) number of inputs per column, red line = perfect. (a) COSA: many points far below the line. (b) OptiPIM: tight to the line (~3% error) |
| Fig 8 | §6.1, p.875 | The flow: PyTorch → linalg (existing, blue) → MILP pass → OptiPIM representation → Codegen → instructions (new, red) |
| Table 2 | §6.2, p.875 | HBM2E settings: 8-high, 8 Gb/channel, 32 banks/channel, 16 channels/stack, 32 MB banks, 1 kB rows, 256-bit DQ, four timing values (19, 17, 7, 15 cycles; names garbled in text) |
| Fig 9 | §7.1, p.876 | Log-log scatter, analytical model (y) vs. Ramulator 2 simulation (x): (a) HBM-PIM R² = 0.993, (b) SIMDRAM R² = 1.000. (The SIMDRAM x-axis tick labels repeat; a plotting glitch) |
| Fig 10 | §7.2, p.876 | Speedup normalized to the heuristic (Heur = 1). Bars: OptiPIM (dark blue), Heur (orange), PIMDL (green), ASIC (lavender) for 7 workloads. (a) SIMDRAM linear axis up to ~3.6×. (c) HBM-PIM log axis, OptiPIM up to ~10²×. (b)(d) Stacked cost shares: compute (blue), input loading (green), output reduction (orange). SIMDRAM is mostly compute; HBM-PIM heuristic is almost all input loading |
| Fig 11 | §7.3, p.877 | Same four methods per operator: ResNet-50 conv layers + FC0 and BERT ops (Q/K/V_proj, QxK, AxV, O_proj, up_proj, dn_proj) on SIMDRAM (top, linear) and HBM-PIM (bottom; ResNet log axis) |
| Fig 12 | §7.4, p.877 | Text boxes for ResNet-50 Conv12: (a) the layer's loop sizes; (b–d) loop bounds per level, coefficients, and the three costs chosen by OptiPIM, the heuristic and ASIC on HBM-PIM |
| Fig 13 | §7.5, p.878 | Ablation on UNet and VGG16: Base/OptiPIM Index × Base/OptiPIM Estimate. (a) HBM-PIM up to ~7.7×. (b) SIMDRAM, y-axis 0.80–1.05, gains only a few percent |
| Fig 14 | §7.6.1, p.878 | Multi-operator memory split vs. "Even" split at 8/16/32 GB, 6 workloads. (a) SIMDRAM up to ~6.4×. (b) HBM-PIM, y-axis 0.8–1.5. Red X = VGG16 8GB-Even has no bar |
| Fig 15 | §7.6.2, p.879 | Prefill latency (s at 1 GHz) vs. sequence length 128–1024, Llama-3 8B (blue) and 14B (orange) on HBM-PIM |

**Method names in results:** `OptiPIM` = this paper's ILP. `Heur` = HBM-PIM's weight-parallel heuristic, extended by the authors to convolution (§6.4.1). `PIMDL` = PIM-DL's genetic-algorithm search, capped at 1 h per operator (§6.4.2). `ASIC` = COSA's ILP without layout costs (§6.4.3). In Fig 13, `Base Index` = stride-1 indexing, `Base Estimate` = COSA's product-of-loop-bounds estimate. In Fig 14, `NGB-Even` = memory split evenly between layers, `NGB-OptiPIM` = ILP split. Workloads: AlexNet, ResNet-50, ResNet-152, UNet, VGG16, BERT-base, Stencil, Llama-3 8B/14B; all 16-bit.

## Plain-language glossary
- **PIM (processing-in-memory):** doing computation inside or right next to memory instead of in the CPU.
- **Memory wall:** the CPU waits on slow, narrow memory transfers. Moving data costs more than computing on it.
- **NBP (near-bank processing):** a small compute unit sits next to each DRAM bank (e.g., HBM-PIM).
- **PuM (processing-using-memory):** the DRAM cells and their circuitry themselves perform logic (e.g., SIMDRAM).
- **HBM / HBM2E:** High Bandwidth Memory, stacked DRAM dies joined by vertical wires (TSVs); HBM2E is one generation.
- **HBM-PIM:** Samsung's HBM with SIMD floating-point units near the banks.
- **SIMDRAM:** an academic PuM design that does bit-serial math with DRAM row operations.
- **Bank / row / column / subarray:** DRAM's internal pieces: an independent block, a horizontal line of cells read all at once, a position within a row, and a smaller slice of a bank.
- **Sense amplifier / row buffer:** circuit that reads an opened row and holds it for access.
- **Activate / precharge / AAP:** open a row / close it / SIMDRAM's activate-activate-precharge sequence that computes logic (MAJ, NOT) across rows (~50 ns each).
- **Bit-serial:** processing one bit position at a time across many values in parallel. Addition costs Θ(P) steps, multiply Θ(P²) for P-bit numbers.
- **SIMD / SIMD lanes:** one instruction applied to many data items at once / the parallel slots.
- **NBU (near-bank unit):** HBM-PIM's SIMD compute unit. **RFA/RFB:** its register files for the two operands.
- **PU (PIM unit):** OptiPIM's basic compute block with its own memory slice (e.g., a bank).
- **Mapping:** the full plan for running an operator on hardware: loop splits, which unit does what, order, and data layout.
- **Data layout:** exactly which rows and columns hold which data elements.
- **Layout enforcement:** PIM's rule that data must already sit where the computation needs it. This often forces copying.
- **Weight-stationary:** keep the weights fixed in place and stream inputs past them.
- **Nested loop / loop tiling / loop bound:** loops inside loops / splitting a loop into chunks / how many times a loop runs.
- **Spatial vs. temporal loop:** iterations spread across hardware at the same time vs. done one after another.
- **Indexing function / coefficients:** formula turning the split loop counters back into one array index (x = d·x2 + e·x1 + g·x0).
- **Bijective:** one-to-one and covers everything. Every original index is hit exactly once.
- **ILP / MILP:** (mixed) integer linear programming. An optimization puzzle with whole-number unknowns, linear rules and a cost to minimize. Solvers can prove the answer is optimal.
- **Gurobi:** a commercial ILP solver (free academic license).
- **One-hot encoding:** a list of yes/no variables where exactly one is "yes", used here to pick a divisor.
- **Linear Diophantine equation / gcd:** an equation needing whole-number solutions / greatest common divisor. Both are used in the 6-combination proof.
- **Heuristic:** a hand-made rule of thumb. Fast but not guaranteed best.
- **Genetic algorithm:** a search that "breeds" and mutates candidate solutions (used by PIM-DL).
- **Exhaustive search:** trying every option.
- **ASIC accelerator:** a custom AI chip (e.g., a systolic array) with its own buffers.
- **Timeloop / COSA / LEMON:** mapping tools for ASIC accelerators. COSA and LEMON use ILP.
- **Input loading / output gathering (reduction):** cost of bringing non-stationary data into the PIM units / cost of sending results (or partial products) back to the host.
- **Partial product / reduction:** one multiply's result before summing / adding them up.
- **Analytical model:** cost formulas instead of a step-by-step simulation.
- **Ramulator 2:** a widely used cycle-accurate DRAM simulator. The authors extended it for PIM.
- **R² (coefficient of determination):** how well two sets of numbers line up. 1.0 = perfect.
- **MLIR / linalg / Torch-MLIR / affine loops:** compiler toolkit / its linear-algebra layer / bridge from PyTorch into MLIR / simple loops whose bounds and indices are linear.
- **Codegen:** the final step that produces actual instructions.
- **Prefill vs. decode (LLM):** processing the whole prompt at once vs. generating one token at a time.
- **Stencil:** a computation where each point is updated from its neighbors (used in physics simulations).

## Running OptiPIM as our baseline (session B, P5)

**Tool.** OptiPIM's own code (GPL-3.0, commit `9be8f9a`) is cloned at `ESO/Baselines/OptiPIM/` (git-ignored, never copied into our package) and built on HiPerGator with `ESO/Baselines/optipim_build.sbatch` (pinned LLVM `39048b6`, system gcc 11, Gurobi 12.0.2). Our code only calls the `pim-opt` binary and reads its stdout:
- `GA-Mapping/Genetic_Algorithm/baselines/optipim_run.py`: runs `pim-opt --data-layout-pass` on our single-layer MLIR files (`nn_models/<model>/single_layers/65536banks/`), one log per layer. `submit_optipim.sh` shards it as an sbatch array.
- `GA-Mapping/Genetic_Algorithm/baselines/import_optipim.py`: parses the logs, converts to our genome, scores with our model. Tests: `GA-Mapping/tests/test_import_optipim.py`.

**Settings, as published (their `test.sh`).** `--trans-coeff-method 4` (flexible indexing), `--target-device-type 0` (processing-using-memory, i.e. SIMDRAM), `--number-counting-method 0` (their input estimate), `--obj-method 0` (their cost), their `data/knobs.json` (all weights 1.0). One change: `--storage-method 2` (inputs, filters and outputs all stored in the column). That is the paper's SIMDRAM storage rule (§2.2) and our row constraint; their `test.sh` uses 0 (outputs not stored). Gurobi's 400 s time limit is theirs; a run that ends without a proven optimum is reported by `pim-opt` as "Skipping this run" and is recorded as **no optimal solution** (status `no_optimal`), never dropped; a layer with no log at all is recorded as `missing`.

**ASIC (COSA) mode.** The paper's ASIC baseline (§6.4.3) is the same ILP with COSA's input counting and COSA's objective: `--number-counting-method 1 --obj-method 1` (`optipim_run --mode asic`).

**HEUR mappings.** The repo ships its weight-parallel heuristic mappings as traces: `baseline_mappings/heuristic_{1,2}/{simdram,hbm}_baseline/<id>-32_banks-<net>-<layer>/0.trace` (368 layers each: AlexNet, VGG16, ResNet-50/152, UNet, BERT, ResNeXt-50; 32 banks; no MobileNet-V2 or EfficientNet-B0). `heuristic_2` differs from `heuristic_1` only in the loop order inside level 1. `import_optipim.trace_to_result` reads them (FC traces call K "H"). All 736 parse and all are expressible in our genome.

**PIM-DL.** The repo has no PIM-DL (genetic algorithm) results or scripts (no `experiments_scripts/Fig_10`). Session C uses its own PIM-DL re-implementation (P6).

**Two configurations.**
| | `bank` (as evaluated in the paper) | `subarray` (paper Fig. 4c, right) |
|---|---|---|
| PIM unit | one bank | one 256-column subarray tile (our PE) |
| Geometry given to OptiPIM | their `data/dram.json`: 8192 rows × 8192 columns | our `dram.json`: `numRow` × `numCol` (240 × 256 today) |
| PUs per layer | banks on our chip (D2: 8 × 32 = 256) | subarrays on our chip (D2: 1,048,576) |
| Conversion | needed (rule below) | none: OptiPIM's 3-level loop form is our genome |
| Caveat | rows beyond one subarray need copies OptiPIM does not model | OptiPIM's channel model hard-codes 16 PUs per channel (`DataLayoutConv2D.cpp:503`, `DataLayoutFC.cpp:361`), so it over-estimates bandwidth when a PU is a subarray |

**Bank → subarray conversion rule (for scoring bank-level mappings).** OptiPIM allocates banks; we model subarray tiles (256 × 256, D19).
1. *Columns.* A bank-level PU uses `numColPE = ∏ L1` columns of a bank row. Split every level-1 factor `L1_d = a_d · b_d` so that `∏ a_d ≤ 256` with as many columns as possible (ties: first split in dimension order N, K, P, Q, C, R, S), and move `b_d` to level 2. The tiles of one subarray row run the same row command in lockstep (D19), so this moves no data: one bank-level PU becomes `∏ b_d` PEs.
2. *Rows.* A bank-level column holds `H = (in + fil + out) · dataWidth` rows (up to 8192). Bit-serial compute needs both operands and the accumulator of every multiply in the subarray that computes (R_s usable rows = 15 values of 16 bits). If `H > R_s`, the column spans `v = ⌈H / R_s⌉` stacked subarrays (capacity used = compute PEs · v), and the computation pulls data in by inter-subarray row copies (LISA):
   - the compute subarray keeps the values with the most uses; 2 value slots stay free as copy buffers;
   - every use of any other value copies its 16 rows in; every update of a non-resident output copies it in and back (2 copies);
   - uses per value: a filter value `n_mult / fil_col`, an input value `n_mult / in_col` (average), an output `n_mult / out_col` updates;
   - the other values are placed in the stacked subarrays by decreasing use, 15 per subarray, so the most used are the fewest hops away;
   - a row copy moves one full row of the PE (all 256 columns in lockstep) and costs LISA's published energy and latency for its hop distance (`dram.json` `substrates.majority.LISA_copy`: 0.09 / 0.12 / 0.17 µJ and 148.5 / 196.5 / 260.5 ns per 8 KB row for 1 / 7 / 15 hops, interpolated linearly, scaled per bit);
   - copies of different PEs run concurrently up to the chip's concurrency, in waves beyond it, as for compute.
   Example (ResNet-50 conv12, `bank`): 28 inputs, 4 filters, 28 outputs, 56 multiplies per column; 4 filters + 9 outputs resident; row copies per PE by hop 960 / 608 / 480 / 64; `e_intra` = 6.26 mJ of the layer's 13.3 mJ on SIM-DRAM; copy time 0.33 ms next to 3.06 ms of compute and I/O. Copying each overflow row only once (`e_intra_once_lower_bound`) would give 2.04 mJ. On MAGIC no published copy model exists; the per-bit cell write (0.0238 pJ) is charged as a lower bound and the copy latency is not reported.
3. The temporal level (L0) and the comb index are kept; loop bounds of every dimension are preserved (tested). H is computed on OptiPIM's own bank-level triples and indexing. Combs 1 and 5 have a level-0 coefficient that depends on L2 or L1, so for them the converted genome's indexing differs slightly from OptiPIM's; such rows carry `indexing_preserved = false`.

All but one OptiPIM-repo HEUR mapping need `v > 1` at R_s = 240, so rule 2 applies to them.

**Comb order.** OptiPIM prints the indexing choice as `Conv2D_P, Conv2D_R, Conv2D_Q, Conv2D_S`. Our genome's four comb genes are applied by `coefficients.conv2d_coeff_triples` to P, Q, R, S in that order (the docstrings there say "P, R, Q, S", which is wrong). The importer maps by name and checks the printed level-0 coefficients.
