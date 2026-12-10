# paper.md — material for the COMPASS revision write-up

Notes and reasoning that can go into the paper or the rebuttal. Not manuscript text yet; session D
(P9–P11) picks from here. Started 2026-12-07.

Sources:
- Plan page (private artifact): https://claude.ai/artifact/X8VXTMjCfNv4Byd7gbXUui — a copy of the
  page is kept in the repo at [docs/weight_passes_plan.html](docs/weight_passes_plan.html) (open it in a browser).
- Prior-art search with quotes and links: [research_weight_passes_prior_art.md](research_weight_passes_prior_art.md).
- Estimate script and numbers: `GA-Mapping/tools/passes_estimate.py`, `GA-Mapping/results_rev1/passes_estimate.json`
  (branch `rev1-A`), current fit report `GA-Mapping/results_rev1/fit_report_v2.md`.
- Hardware values and citations: `GA-Mapping/data_config/dram.sources.md`.

**Decision (2026-12-07): option B, weight-stationary passes, is adopted.** Implemented in Phase P3b
(branch `rev1-A2`). The §7 table is now measured (2026-12-08). Other option-B numbers in §3, §8 and §9 are the
estimates written before the implementation unless marked "measured".

---

## 1. What the passes are (wording)

Each crossbar is **time-multiplexed over output positions while its weights stay resident
(weight-stationary)**: in every pass it receives new inputs and produces a new set of outputs.
The current model (and OptiPIM) cover those output positions in *space*, by more crossbars, each
with its own copy of the weights.

| | Weights | Inputs and outputs | Output positions covered by |
|---|---|---|---|
| Today / OptiPIM | written once, copied | written and read once | **space**: more crossbars, more copies |
| Option B | written once, fewer copies | new data each pass | **time**: T passes on the same crossbar |
| Layer groups (option A's fallback) | **rewritten** every inference | written and read once | crossbars time-shared **between layers** |

Caution for the text: in analog ReRAM papers "time-multiplexing a crossbar" usually means the
third row (reprogramming it with different weights over time), which is exactly what option B
avoids. Always add "over output positions while its weights stay resident".

Mapping levels (Table 1 of the paper gets a fourth factor for N, P, Q):

| Factor | Where it lives | Space or time? | Operands stored at the same time? |
|---|---|---|---|
| L2 | across crossbars (PEs) | space | yes, each crossbar has its own copy |
| L1 | across the 256 columns of a crossbar | space | yes, each column has its own copy |
| L0 | inside one column, one operation after another (Eq. 20: N_mult = N0·K0·P0·Q0·C0·R0·S0) | time | yes: all L0 operands sit in the column's rows before the first step |
| L3 (new) | passes of a whole crossbar, one after another | time | no: inputs and outputs are replaced between passes, weights stay (at L3 = 1 there is a single pass, so nothing is replaced; this is today's model) |

The current model does have time steps (L0, Eq. 20). What it lacks is time steps that *reuse
rows*: every L0 step needs its inputs, weights and output already stored in the column, so more
L0 steps need more rows, and the column has only 15 free 16-bit slots (256 − 16 reserved rows = 240).

## 2. Option A is option B with T = 1

With a single pass there is nothing "between passes": every input is written once, every output
is read once, and no row is overwritten. Every equation of option B then reduces to today's.
Because T = 1 is one of B's options, B can always choose A for any layer. The GA and the
whole-model knapsack pick T > 1 only where fewer crossbars and copies (so fewer reloads) are worth
the longer time. One example is the SIM-DRAM case in §3, where T = 7 cuts copies 7× without adding
latency.

Equations (current → proposed):

```
Bound  = L3 · L2 · L1 · L0      for N, P, Q   (L3 = passes, outermost)      [new]
Bound  =      L2 · L1 · L0      for K, C, R, S (unchanged)
T      = N3 · P3 · Q3                                       passes per layer [new]
N_PE   = prod L2                                            (T times fewer for the same work)
N_mult, N_red, rows per column                              unchanged (one pass at a time)
N_in   = T · N_PE · N_PE^col · N_col^in · D                 input bits written: same total
N_out  = T · N_PE · N_PE^col · N_col^out · D                output bits read:   same total
N_filt = N_PE · N_PE^col · N_col^filt · D                   weight copies: T times fewer
Energy = (N_in + N_out) · E_data + T · N_PE · lanes · (N_mult · E_mult + N_red · E_red)
         lanes = 256 on SIM-DRAM (every bitline is activated), columns used on MAGIC
Latency = T · (compute of one pass) + I/O time
copies of each weight = (N·P·Q) / (N0·P0·Q0)        current
copies of each weight = (N·P·Q) / (N0·P0·Q0·T)      proposed
```

## 3. The number of passes is a choice, not a fixed setting (strong argument for searching T)

Running example: ResNet50 layer 9 on SIM-DRAM (56 × 56 outputs, 74 KB of weights). The GA's best
current mapping has N0·P0·Q0 = 1, so each weight is stored 56 × 56 = 3,136 times: 56 groups of
1,008 crossbars = 56,448 crossbars, 231 MB for 74 KB of weights (5.4% of the 8 GiB chip). L0 can
share a weight between output positions only until the 15 slots are full, about a factor of 2 here.

> **The number of passes is a choice, not a fixed setting.** T = 56 is the extreme. With T = 7
> (Q split 7 × 8 between passes and crossbars) the layer uses 8,064 crossbars, which SIM-DRAM still
> runs in one wave per pass: 7 passes take as long as today's 7 waves, so SIM-DRAM latency is
> unchanged while the copies drop 7×. This is why T should be searched per layer, together with the
> other factors, and not fixed.

Supporting facts: SIM-DRAM runs at most 8,192 crossbars at once (8 channels × 32 banks × 32
concurrent PEs per bank, `concurrentPEsPerBank` in dram.json, SIMDRAM/SALP sources in
dram.sources.md). So 56,448 crossbars run in 7 waves today; at T = 56 (1,008 crossbars, one wave per
pass) the layer takes 56 passes, 8× longer; at T = 7 (8,064 crossbars) it takes 7 passes, the same
time. On MAGIC all crossbars run at once, so every pass adds time there.

## 4. Why passes only over N, P and Q

> **Why only N, P and Q.** The weights do not depend on these dimensions, so passes over them reuse
> exactly the same weights and nothing is reloaded inside a layer. Passes over K or C would need new
> weights each pass, or partial sums kept between passes. We leave those out so the model stays
> simple and the claim stays clean ("weight-stationary").

(For matrix multiplications in the code, the weight-free dimensions are K and P of the problem
`[N, K=1, P, Q, R]`.)

## 5. What the GA and allocator do with T

> **What the GA and allocator do with T.** T does not change energy per inference; it trades
> crossbars for compute time. Each layer's archive keeps its non-dominated (energy, crossbars,
> latency) points. The allocator minimises the model's energy subject to the whole-model capacity,
> then the latency at that energy. So T is raised only where it is needed to fit.

## 6. Passes do not add data movement

> **Passes do not add data movement.** The input and output bits stay the same. Each pass writes
> only its own share of the inputs and reads only its own outputs, so across all passes each value
> still moves once. Any overlap between neighbouring input windows is already duplicated today when
> P or Q is split across crossbars, so the total does not change. The planned unit test checks
> exactly this: moving a factor from L2 to L3 keeps the energy.

## 7. Worked example: what previous work cannot do

Figure files: [docs/figures/worked_example_passes.svg](docs/figures/worked_example_passes.svg)
(vector, light colours) and [docs/figures/worked_example_passes.png](docs/figures/worked_example_passes.png)
(rendered at 2×). The themed original is Figure 4 of the plan page.

![Worked example](docs/figures/worked_example_passes.png)

**Intro text.** A toy model with four layers on a chip of 12 crossbars shows the difference. Early
layers have many output positions, so without passes they need many crossbars, each holding its own
copy of the weights. Together the four layers need 16 crossbars.

**Specification to recreate the figure (e.g. in TikZ):**
- Toy model: L1 needs 8 crossbars (W1 stored 8×), L2 4 (W2 × 4), L3 2, L4 2 → 16 crossbars. Chip = 12 crossbars, one box = one crossbar. Weights amber; reload/overflow red dashed; our chosen pass in blue (accent).
- Left: three rows, each a chip outline of 12 boxes. Right: a timeline of passes (one box = one pass of one layer, drawn as on MAGIC where all crossbars run at once).
- Row 1, "Previous work — OptiPIM, PIM-DL and our current model: no passes": L1 (8) and L2 (4) fill the chip; L3 and L4 overflow ("4 over → 2nd group"). Timeline: L1, L2, **W** (rewrite weights), L3, L4, **W**. Text: "Does not fit. The layers run as two groups that take turns on the chip, so the weights (all copies) are written again every inference (W). Only 4 passes, but extra energy and array writes every inference."
- Row 2, "Fixed passes — the same T = 2 for every layer (Neural Cache: count set by the hardware)": L1 4, L2 2, L3 1, L4 1, 4 idle. Timeline: L1 L1 L2 L2 L3 L3 L4 L4. Text: "Fits, no reloads. But every layer is slowed, including the small ones that did not need it: 8 passes, and 4 crossbars sit idle."
- Row 3, "Ours (option B) — T searched per layer by the GA, chosen for the whole model by the knapsack": L1 4 (T = 2, highlighted), L2 4, L3 2, L4 2 = 12. Timeline: L1 L1 (highlighted) L2 L3 L4. Text: "Fits exactly, no reloads, and only L1 is slowed: 5 passes. One extra pass on L1 frees 4 crossbars, more than any other layer could free, so the knapsack spends the latency there and nowhere else."
- Bottom line: "Result: 1 = 4 passes + weight rewrites every inference; 2 = 8 passes; 3 = 5 passes, no rewrites, same energy as 2."

**Caption.** Toy example (illustrative numbers). Passes are drawn as they cost on MAGIC, where all
crossbars run at once. On SIM-DRAM a pass is often free (a layer with more than 8,192 crossbars
already runs in waves); a searched T puts passes there first, a fixed T applies them everywhere.
The real models show the same pattern.

**What each approach lacks.**
- **Previous work (OptiPIM, PIM-DL; our current model):** a weight is reused over time only inside one column (L0), and every L0 step's operands must already be stored. Reuse stops when the column's 15 slots are full; past that, the only way to cover more output positions is another copy of the weights. When the copies exceed the chip, the model is split into groups whose weights are written again every inference (OptiPIM Sec. 7.6.2).
- **Fixed passes (Neural Cache):** rows are reused across passes, but the number of passes follows from the hardware and the layer size. It is not optimised and not traded against the other layers, so latency is spent where it buys nothing.
- **Ours:** T is a decision variable per layer. The GA gives each layer mappings with different T, and the knapsack decides for the whole model which layers take passes. Latency is spent only where it frees the most crossbars.

**Measured (2026-12-08, 8 GiB).** Source: `GA-Mapping/results_rev1/p3b_tables.md`. Archives
`results_rev1/archives_p3b_ga1024` (GA population 1024, 200 generations, 2 runs per budget, passes
on). A = the same cost model with passes off (layer groups, pipelined reload, now including the
cited time to write the weight copies into the arrays). B = the allocator default: least model
latency within 0.1% of the minimum energy (D21). Fixed T = the smallest uniform T that fits. All
8 models fit at 8 GiB and at 2 GiB under B (A: 3 of 8 at 8 GiB, 2 of 8 at 2 GiB; VGG16 and U-Net
cannot run at 2 GiB under A). Every model's energy under B is within 0.1% of its per-layer optimum.

| Model | Substrate | Energy B/A | Latency B/A, fixed T → searched T | EDP B/A, fixed T → searched T | Layers with T > 1, max T |
|---|---|---|---|---|---|
| AlexNet | MAGIC / SIM-DRAM | 1.000 / 1.001 | 1.00 / 0.99 (T = 1) | 1.00 / 0.99 | 0/8 |
| MobileNetV2 | MAGIC / SIM-DRAM | 1.001 / 1.001 | 0.88 / 0.89 → 0.88 / 0.90 (T = 1) | 0.89 / 0.90 | 0–1/53, max 2 |
| EfficientNet-B0 | MAGIC / SIM-DRAM | 1.001 / 1.001 | 0.96 / 0.92 → 0.96 / 0.94 (T = 1) | 0.96 / 0.94 | 0–1/50, max 2 |
| ResNet50 | SIM-DRAM | 0.793 | 0.98 (T = 4) → 0.97 | 0.80 → 0.77 | 47/54, max 7 |
| ResNet50 | MAGIC | 0.742 | 1.38 (T = 4) → 1.11 | 1.02 → 0.82 | 45/54, max 7 |
| U-Net | SIM-DRAM | 0.870 | 2.02 (T = 49) → 0.98 | 1.76 → 0.86 | 21/23, max 56 |
| U-Net | MAGIC | 0.832 | 0.99 (T = 7) → 0.87 | 0.82 → 0.72 | 21/23, max 8 |
| VGG16 | SIM-DRAM | 0.871 | 1.14 (T = 49) → 1.00 | 1.04 → 0.87 | 13/16, max 112 |
| VGG16 | MAGIC | 0.835 | 0.80 (T = 8) → 0.79 | 0.67 → 0.66 | 13/16, max 8 |
| ResNet152 | SIM-DRAM | 0.803 | 1.32 (T = 7) → 1.00 | 1.06 → 0.80 | 155/156, max 14 |
| ResNet152 | MAGIC | 0.753 | 2.08 (T = 7) → 1.72 | 1.56 → 1.30 | 155/156, max 8 |
| BERT-base | SIM-DRAM | 0.758 | 1.63 (T = 8) → 1.54 | 1.24 → 1.17 | 96/97, max 16 |
| BERT-base | MAGIC | 0.701 | 2.02 (T = 8) → 1.82 | 1.42 → 1.27 | 96/97, max 16 |

Weight-reload writes into ReRAM drop from 5.6–21.7 GB per inference (A) to 0. At 2 GiB, B
needs larger T and pays latency on the deep models (searched T vs A: ResNet50 1.39× SIM-DRAM,
2.21× MAGIC; ResNet152 4.17× and 5.19×; BERT 2.32× and 3.53×); AlexNet, which reloads at 2 GiB under A, saves 23–28%
energy.

**Where the measurements differ from the estimates.**
- Energy B/A matches the estimate within 0.01 on every model (estimate 0.71–0.87, measured
  0.700–0.871).
- The searched T is faster than the estimate on SIM-DRAM (ResNet152 1.00× vs 1.09× estimated,
  ResNet50 0.97× vs 0.98×) and about the same on MAGIC (ResNet152 1.72× vs 1.79×, ResNet50 1.11×
  vs 1.12×). The GA now offers mappings with other T, not only divisions of today's mapping.
- The fixed-T column is worse than estimated on SIM-DRAM for U-Net (2.02×, T = 49) and VGG16
  (1.14×), because the smallest uniform T that fits is larger with the measured archives.
- AlexNet, MobileNetV2 and EfficientNet-B0 get up to 12% *faster* under B at equal energy: the new archives keep
  latency as an axis, so the allocator picks the fastest of equal-energy mappings (A's archives
  kept only energy and crossbars).
- BERT: under the strict energy-first rule the attention GEMMs take T up to 128 (their
  stationary activation is stored T times fewer, so energy drops 0.1%), and latency is 6.31×
  (MAGIC) / 5.56× (SIM-DRAM) A's. With the 0.1% tolerance (D21) the maximum T is 16 and latency
  is 1.82× / 1.54× A's, below the fixed T (2.02× / 1.63×), for 0.1% more energy than strict. This
  is slower than estimated (1.69× / 1.33×): the estimate kept each layer's old mapping and did not
  include BERT's attention layers trading energy for passes. BERT's two-constraint selection was
  solved with a 2-minute solver cap per case; the chosen latency is within 0.38–0.65% of the LP
  lower bound (ResNet152, 10-minute cap: within 0.01–0.20%).
- The searched T is never slower than the fixed T except on MobileNetV2 and EfficientNet-B0 on
  SIM-DRAM (0.90 vs 0.89, 0.94 vs 0.92), where the fixed-T choice uses more than 0.1% extra energy.

## 8. ReRAM (MAGIC) wear and endurance

- Weight reloads under option A write 5.6–21.7 GB into the arrays per inference; option B removes them (0 at 8 GiB).
- MAGIC computation writes far more cells than any weight load: each NOR/NOT step writes one output cell per lane. ResNet50 = 4.09 GMAC × 16 adds per multiply × 162 operations per 16-bit add ≈ **1.06 × 10¹³ cell writes per inference** (upper bound: counts every output cell as written). Weight reloads under A were 4.6 × 10¹⁰. The same computation writes happen in A and B.
- **Load balancing (wear-levelling).** Rotating which rows hold intermediates, and which crossbars hold which layer, spreads writes over the chip. The rotation can be infrequent (e.g. hourly), so its own writes are negligible. Spread evenly over the 8 GiB chip (6.87 × 10¹⁰ cells) the load is **≈ 154 writes per cell per inference**.
- Endurance: 10¹² cycles demonstrated for TaOx ReRAM (M.-J. Lee et al., "A fast, high-endurance and scalable non-volatile memory device made from asymmetric Ta2O5−x/TaO2−x bilayer structures", Nature Materials 10, 625–630, 2011).
- Lifetime with wear-levelling, ResNet50 on MAGIC (option B latency ≈ 8.3 ms):

| Endurance (cycles) | Inferences per cell lifetime | Back to back (≈120/s) | 10 inferences/s | 1 inference/s |
|---|---|---|---|---|
| 10¹² | 6.5 × 10⁹ | 1.7 years | 20.6 years | 206 years |
| 10¹¹ | 6.5 × 10⁸ | 63 days | 2.1 years | 20.6 years |
| 10¹⁰ | 6.5 × 10⁷ | 6.3 days | 75 days | 2.1 years |

- Suggested sentence: "Because MAGIC writes cells while it computes, endurance is set by the computation, not by weight loading, which option B removes. With wear-levelling across the chip, a ResNet50 inference writes about 154 times per cell; at 10¹² cycles [Lee 2011] the chip sustains 10 inferences per second for about 20 years."
- Without wear-levelling the writes concentrate in the rows that hold intermediates (the 16 scheduler rows and the output slots) of the active crossbars, at least 16× (256/16) more per cell, so the statement needs the levelling. P8 in CODE_IMPLEMENTATION_PLAN.md (lifetime with and without rotating freed rows) is the place to compute it exactly.

## 9. Compute energy and option B

- Corrected compute energies (accepted 2026-12-07): SIM-DRAM 3.15 pJ and MAGIC 1.97 pJ per 16-bit add per column, multiply = 16 adds, E_data = 3.97 pJ/bit. Compute is 63–65% of a model's energy on SIM-DRAM and 52–54% on MAGIC, so data movement and compute are of the same order.
- Passes do not change a layer's compute energy: the compute term is T · (N_PE / T) · lanes · (…), the same for every T. A pass keeps L1 (columns used per crossbar), so on SIM-DRAM, which pays for all 256 columns of an active crossbar, no extra columns are wasted.
- What the correction changes is the size of B's gain: the reload penalty B removes is +15–41% over the per-layer optimum (it was +28–61% with the old energies), so B saves 13–29% energy on the 5 models that reload today.

## 10. What we build on, and what is ours (claims)

| Element | We build on (cite) | What ours adds |
|---|---|---|
| Coupling logic-level scheduling with mapping | Logic schedulers (SIMPLER, CONE, STAR) and DNN mappers (OptiPIM, PIM-DL) treat the two separately in the works we compare against | **Main claim.** The MIP scheduler's peak intermediate memory sets the row budget every mapping must respect, so fewer reserved rows directly allow better layouts. |
| Layout representation (L2/L1/L0, column-size constraint) | OptiPIM (bank level, latency ILP) | Subarray-level (256 × 256) layouts; input-reuse function with stride and dilation (Appendix A); depthwise, transposed-conv and attention layers; energy per inference as the objective. |
| Copies vs time steps inside a column (L0) | OptiPIM (Fig. 2), PIM-DL, Fast-OverlaPIM | Nothing new. |
| Passes that reuse rows | Neural Cache: number of passes fixed by the hardware, layer by layer, weights reloaded every layer | T is a **searched** decision variable per layer, chosen by the GA with the spatial factors and loop order; restricted to N, P, Q so weights never change between passes; a column's row footprint does not grow with T (unlike in-column folding in OptiPIM and PIM-DL). |
| Fitting the whole model into the chip | OptiPIM Sec. 5.6, PIM-DL (DP + GA), NicePIM (knapsack over copies); OptiPIM Sec. 7.6.2 (groups + weight loading) | Exact multiple-choice knapsack over each layer's GA archive of (energy, crossbars, latency) mappings; with B, the pass count of every layer is chosen jointly for the whole model. |
| Genetic search | GA mapping is not new (PIM-DL; reviewer R1.3) | Measured operators: default GA +0.18% above the best known mapping on average (worst run +8.0%, 96% within 1%) vs pre-revision +2.7% (worst +34.4%, 72%). Constraint-directed repair gives most of the gain. |
| Energy and hardware model | HBM2 access energy (O'Connor MICRO'17), Ambit/SIMDRAM, MAGIC/FloatPIM | Per-column compute energies from cited sources, scaled to 256-row bitlines; bank/tile input buffer; channel-limited I/O; realistic PE concurrency; every value with its source. |

Suggested claim wording: "We extend the layout-aware representation of OptiPIM with an outer pass
level over N, P and Q whose input and output rows are reused between passes, and let the genetic
search choose the number of passes per layer jointly with the spatial factors. An exact knapsack
over the per-layer mappings then fits the whole model into the chip [cf. OptiPIM, PIM-DL, NicePIM];
Neural Cache uses a fixed number of such passes." This is a modest extension, not a new concept;
the main contribution stays the coupling of logic-level scheduling and mapping through the row budget.

## 11. Scheduler (MIP): what we can show reviewers R3.1, R2.5, R3.7 (session D, 2026-12-08)

Status: 16-bit adders only (MAJ = SIM-DRAM, NOR = MAGIC). Other netlists wait for the author's go-ahead (P8b D-7).
Evidence files are in `MILP-Scheduling/Results_rev1/mip/` (branch `rev1-D`; merged into `main` at the end of session D).

**R3.1, MIP formulation incorrect.**
- Corrected equations, all implemented in `MILP-Scheduling/code/mipmodel.py`, one code line per equation (listed in the file header):
  - Eq. 5 with the right sign: Σ_i x_{i,t} − Σ_i x_{i,t−1} = 1.
  - x and z declared binary.
  - T = {0..|V|}, with x_{i,0} = z_{i,0} = 0 and inputs set to 1 at t = 0.
  - z_{i,t} ≤ x_{i,t}: a node cannot be released before it is processed.
  - Inputs excluded from the memory sum.
  - Output policy stated: an output is copied out when computed, so it holds an intermediate row only while later gates still read it.
- Independent checker (`code/checker.py`, plain Python, no solver): replays any sequence and recomputes the peak memory.
  - It re-checked every stored pre-rev1 schedule: 35 of 36 give the reported peak. The 36th log contains an empty schedule.
  - Mutation tests show it catches a swapped pair, a missing gate and a wrong peak.
- Optimality proofs (`code/exact.py`, `Results_rev1/mip/certificates_4_8_16.json`). An exhaustive search over the sets of processed gates gives, for each adder, a sequence with peak B and a proof that no sequence has peak B − 1:

  | Adder | 4-bit | 8-bit | 16-bit |
  |---|---|---|---|
  | MAJ | 5 | 5 | 5 |
  | NOR | 6 | 6 | 7 |

  The MIP solved to gap 0 gives the same numbers with CPLEX and with CP-SAT.
- Functional replay (`code/replay.py`): each schedule is turned into row commands (SIMDRAM AAP/AP, MAGIC INIT/NOR) and executed bit by bit on 4,096 random operand pairs.
  - With exactly B intermediate rows, all sums are correct.
  - With B − 1 rows, the program cannot be allocated.
  - This shows the schedule computes the adder correctly inside the stated memory.
- Paper text: replace "optimal" with "optimal (gap 0)" or "best found in the time limit (gap g)" wherever a run did not prove optimality.

**R2.5, k and m tuned on one problem; a cheap rule is needed, with its cost.** (updated 2026-12-09; replaces the 2026-12-08 rule and the k/m texts)
- Decision (author, 2026-12-09): **k = 100 stays** (the original value), fraction kept 0.5, and the **coarse-grained look-ahead is removed**: every window uses single-gate steps (m = 1), and the memory of the part of the window that is not kept is a tie-break.
- Evidence: one factor at a time on six designs (16- and 32-bit adders, MAJ and NOR; 8-bit MAJ multiplier, 711 gates; c6288, 1,970 gates), CP-SAT, 5-min windows, same start in every run. Table: `MILP-Scheduling/Results_rev1/mip/r25_k_m.md` (`tools/r25_table.py`).
  - k with m = 1, peak rows (adders: proven optimum 5 / 7 / 5 / 7; mul8 best known 21; c6288 best known 59):

    | k | MAJ16 | NOR16 | MAJ32 | NOR32 | mul8 | c6288 |
    |---|---|---|---|---|---|---|
    | 50 | 5 | 7 | 5 | 7 | 21 | 59 |
    | **100** | **5** | **7** | **5** | **7** | **21** | **61** |
    | 200 | 5 | 7 | 5 | 7 | 21 | 62 |
    | 400 | 5 | 7 | 5 | 7 | 22 | 62 |

  - Coarse steps against single-gate steps at the same k (50, 100, 200, 400, 25 % of gates): single-gate steps give an equal or lower peak in every pair and are faster in every pair.
  - Settings relative to circuit size give no gain: k = 25 % of gates (m = 1) equals k = 100 on five designs and is 1 row higher on c6288; k = 10 % of gates misses on all six; m = 1 % / 2 % of gates miss on three designs each. An adaptive k (grow after a proven window, shrink otherwise) gives no gain over fixed k = 100.
  - Fraction kept: 0.75 misses on three designs; 0.25 matches 0.5 but is slower (first sweep, with coarse steps). The finer fraction sweep with m = 1 is Y-S2 (Fig. 10).
- Cost: no tuning per circuit. One run at k = 100 costs 0.09–1.0 CPU-h on the adders, 3.1 CPU-h on mul8 and 5.2 CPU-h on c6288. The one-off sensitivity study cost 262 CPU-h (126 runs).
- Text for rebuttal.tex / main paper (proposed 2026-12-09, replaces the 2026-12-08 k and m wording):
  - k: "We keep the window at k = 100 steps. Across six designs, adders in both logic families and two multipliers of up to 1,970 gates, every k from 50 to 200 reaches the proven optimum on all four adders and stays within 5 % of the best known peak on both multipliers (Fig. 10). The result therefore does not depend on the exact value of k."
  - m: "Each window schedules one gate per step. Grouping the look-ahead into coarse steps of several gates never lowered the peak and was slower at every window size we tested, so the method no longer uses a coarse-grained look-ahead."

**R3.7, Fig. 11 and runtimes inconsistent.**
- Every runtime now comes from a time-stamped log (`MILP-Scheduling/logs_rev1/`).
- Runs show progress and resume after a stop (author decision DD-4).
- The text "16- and 32-bit are intractable" must change: the single-window MIP over all gates now solves the 16-bit adders to proven optimality (Table below).

**Measured improvements (16-bit adders, peak intermediate rows / wall time):**

| | Paper | Now | How |
|---|---|---|---|
| MAJ, full MIP | X (no solution in 12 h) | 5, proven optimal, 38 min | CP-SAT, MIP start from a depth-first order |
| NOR, full MIP | X | 7, proven optimal, 5.6 min | same |
| MAJ, hierarchical | 7, ~2 h | 5 (optimal), 92 s | overlapping windows, CP-SAT, depth-first start |
| NOR, hierarchical | 7 | 7 (optimal), 3.4 min | same |

Open decisions for the author (explained in the session D summary): Table 2 rows and the look-ahead, CP-SAT vs CPLEX as the reported solver, how to present the exact search.

## 12. MAPSIM on general logic: NOT is a real operation (Table A1, user 2026-12-10)

MAPSIM reads a circuit into an XOR-majority graph in which every NOT becomes a free complemented edge, so it schedules fewer operations than the NOR/NOT netlist the substrate executes, and needs no row for any NOT result. On ISCAS-85 this made MAPSIM look better than an exact optimum (c432: 24 rows vs the proven minimum of 25). For a fair comparison on general logic (Table A1: ISCAS-85 and RevLib), MAPSIM's own scheduler is run on our gate graph: one operation per gate, NOT included, same inputs and outputs (`Baselines/MAPSIM` with `MAPSIM_NETLIST`, `MILP-Scheduling/tools/y_mapsim_gates.py`; results `Results_rev1/mapsim_gates/`). Same measure as before: the smallest row count on one array that completes, minus the inputs, best of MAPSIM's three modes.

Text for the paper: "For fairness, MAPSIM schedules the same NOR/NOT netlist as our method, with every NOT executed as an operation that occupies a row, rather than as a free inverted wire."

Adders (Fig. 9, Table 8) keep MAPSIM's own free-NOT runs (`Results_rev1/mapsim/raw.csv`); MAPSIM is already worse than ours there.

## 13. Other schedulers on general logic: SIMPLER, STAR, Greedy, CONE (Table A1, user 2026-12-10)

Table A1 compares ours with five schedulers on 5 ISCAS-85 and 23 RevLib circuits. Every scheduler orders the same NOR/NOT netlist, and every order is scored by the same independent checker (peak live intermediate values, inputs not counted; `MILP-Scheduling/code/checker.py`). Code: `MILP-Scheduling/tools/y_baselines.py`; results `Results_rev1/y/baselines/`.

| Scheduler | Source | Setting |
|---|---|---|
| SIMPLER | the authors' code, github.com/RotemBenHur/SIMPLER-MAGIC (commit e480713), unmodified | run on our netlist (ABC synthesis skipped) |
| STAR | Wang et al., TCAD 2021, Algorithm 1 (erasePre scheduling) | inputs never erased (coverInput = false); ties in netlist order |
| CONE | Rashed et al., TODAES 2025 (LOGIC), Algorithm 2 (cone look-ahead) | cones up to k = 25 nodes, best of M = 100 runs (the paper's comparison setting) |
| Greedy | same paper, Algorithm 1 (node look-ahead) at k = 1 | best of M = 100 runs |

Geometric mean of each scheduler's rows divided by ours (28 circuits): MAPSIM 1.97x, SIMPLER 1.34x, STAR 1.18x, Greedy 1.47x, CONE 1.35x. Ours has the fewest rows on every circuit except c6288 (STAR 54, ours 59, the user's value) and ties on a few small RevLib circuits.

Text for the paper: "All schedulers order the same NOR/NOT netlist and are evaluated with the same memory model. SIMPLER uses the authors' public implementation; STAR, CONE and Greedy are implemented from their published algorithms with the settings reported in those papers."

Notes: STAR's result depends on tie-breaking, which its paper does not specify. Our CONE (k = 25) gives fewer rows on adders than the curve in the submitted paper's adder figure (that curve matches k of about 2 to 6). Fig. 9 and Table 8 keep their published values.
