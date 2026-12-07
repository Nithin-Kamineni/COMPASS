# GUIDE — Fast-OverlaPIM

*Per-paper cheat sheet. The general rules for explaining are in the root `CLAUDE.md`.*

## Paper facts
- **PDF:** `Fast-OverlaPIM/Fast-OverlaPIM.pdf`
- **Title:** *Fast-OverlaPIM: A Fast Overlap-driven Mapping Framework for Processing In-Memory Neural Network Acceleration.*
- **Authors:** Xuan Wang and Minxuan Zhou (equal contribution), Tajana Rosing. UC San Diego (affiliation from the biographies, p. 14; Zhou and Rosing are also authors of PIM-DL and OptiPIM).
- **Venue:** IEEE TCAD (Transactions on Computer-Aided Design of Integrated Circuits and Systems), 2025. The arXiv copy carries the TCAD running header but no volume/DOI: [arXiv 2407.00604v1](https://arxiv.org/abs/2407.00604), 30 Jun 2024. Journal extension of their earlier **OverlaPIM** (ref [29]). Implemented on top of Timeloop; no code link in the paper.
- **Text copy:** `Fast-OverlaPIM/paper_text.txt` (PyMuPDF extraction). Superscripts are flattened: "over 107" in §IV-H means **10⁷**. Equations 1–6 lose their layout (sub/superscripts on separate lines). Fig 9's subscripts (t₀…t₃, l_max) become odd glyphs. The arch config listings of Figs 6–7 are readable.
- **Page numbers:** 14 PDF pages, printed page numbers 1–14 in the header. Body pp. 1–13, references pp. 13–14, author biographies p. 14.
- **Figures:** `Fast-OverlaPIM/Figures/Figure_01.png` … `Figure_17.png` (each image includes its caption). Figs 6–7 are configuration listings and Fig 8(a) is a loop-code listing; they are included. Table I is not saved as an image; use the text copy.

## The paper in plain words (cheat sheet)

**The problem.** In a big PIM memory, each DNN layer gets its own memory region (e.g. its own banks/channels), so all layers can sit in memory at once. That means layer n+1 does not have to wait for layer n to finish. It can start as soon as the part of its input it needs is ready. The paper calls this **computational overlap**. Normal mapping tools (Timeloop, CoSA) and earlier PIM mappers (PIM-DL) pick each layer's mapping for its *own* latency, one layer at a time. That mapping may produce outputs in an order that lets the next layer overlap very little.

**Analogy.** An assembly line where station 2 can start on a part as soon as station 1 has finished the pieces it needs. If station 1 happens to finish pieces in a scattered order, station 2 waits until almost the end. Choosing the *order* in which station 1 works can let station 2 start much earlier, even if station 1 itself is not faster.

**Motivation numbers (§III-D, Fig 4).** Timeloop's best per-layer mappings, then checked for overlap: in ResNet-18, 10 of 20 layers overlap ≤ 30%, the rest 31–68%. In VGG-16, 5 of 13 layers cannot overlap at all, 4 of 13 overlap ≤ 10%, the rest 11–37%.

**Why OverlaPIM (their earlier work) was not enough.** It compared every output data space of layer n with every input data space of layer n+1: O(N·M) work. With over 10⁷ data spaces per bank level in some cases, this limited how many mappings could be searched (§II-3, §IV-H).

**The key ideas (Fast-OverlaPIM):**
1. **Fast fine-grained data-space generation (§IV-F, Fig 8).** Instead of Timeloop's recursive calls, compute every spatial/temporal data space analytically from the loop nest (Eq 1–2), in O(n). About 600 s → under 60 s per mapping.
2. **Analytical overlap analysis (§IV-H, Eq 3–6).** Walk layer n's loop nest top-down once to find, for each input tile of layer n+1, the time step when it becomes ready. No pairwise comparison.
3. **Overlap-driven transformation (§IV-I, Fig 9).** Take an analyzed mapping, sort its data spaces by ready time, and reassign them round-robin to banks so tiles that are ready early run early. This creates new mappings without re-analysis, cost O(log N).
4. **Search order (§IV-K).** The whole network is optimized one layer at a time, each conditioned on its neighbor's fixed mapping (N·k mappings instead of kᴺ). Options: **Forward** (start at layer 1), **Backward** (start at the last layer), **Middle** (start at the layer with the largest P·Q·K, "mid", or largest P·Q·C·K, "mid2").

**The flow (Fig 5):**
```
 DNN model --> DNN interface --> whole-network description
 user per-layer mapping constraints + customized PIM arch config (Figs 6-7)
                 |
        Global mapper for the whole network  <-- search method
                 |                                (forward / backward / middle)
   +-------------+---------------+
   |                             |
 Fine-grained data-space     PIM performance model
 generation (Eq 1-2)         (AAP-based bit-serial cost)
   |                             |
   +-------------+---------------+
                 |
   Analytical computational overlap analysis (Eq 3-6)
                 |
   Transformation (re-order tiles by input ready time)
                 |
   keep best overlapped-latency mapping; stop after a fixed
   number of valid mappings (Timeloop-style termination)
```

**Hardware model (§III-A/B, §IV-C, §V-A3).**
- Digital bit-serial, row-parallel PIM on **HBM2 DRAM** with majority-based addition (SIMDRAM-style "activate-activate-precharge", AAP). Each full addition = 4n+1 AAPs for n-bit values (n = 16). Multiplication = a sequence of additions.
- Each MAC in a bank = (1) element-wise multiply for partial products, (2) memory read/write to transpose, (3) serial additions to reduce.
- Data layout in rows/columns follows from the mapping (Fig 1: which input/filter/output rows and columns each mapping uses).
- **A fixed amount of memory per layer** (a fixed number of HBM channels; 2 channels is the default in Fig 10, 1/2/4 in Fig 13). Filters of all layers and the first layer's input are placed up front; after a layer finishes, its output is moved to the next layer's input location.
- System: 4 HBM2 stacks × 8 GB, 128 channels total, 8 banks/channel, 32 MB banks, 256 GB/s host bus. Table I gives timing (tRC = 45 ns, tRCD = 16, tRAS = 29, tCL = 16, tRRD = 2, tWR = 16, tCCDs = 2, tCCDL = 4) and energy (eACT = 909 pJ, e_pre-GSA = 1.51, e_post-GSA = 1.17, e_I/O = 0.80 pJ).
- Also shown for a **ReRAM digital PIM** (FloatPIM; Fig 7: 32 tiles, 8192 blocks, 524,288 columns, add 442 / mul 696 cycles). Analog PIM is discussed as a possible extension only (§IV-D).

**Key ideas by section:**
- **§I, Fig 1:** Two mappings of a small 1D conv in one PIM block: Mapping 1 = 4 outputs in parallel in 1 step; Mapping 2 = 2 outputs in parallel over 2 steps. Different layout, latency and output order.
- **§II:** Related work: ASIC mappers (Eyeriss, Timeloop, CoSA-style solvers) are single-layer. PUMA and PIM-DL handle PIM but assume one layer at a time. OverlaPIM was 2.1×–4.1× faster than Timeloop but slow to analyze.
- **§III-C, Fig 3:** Sequential vs. overlapped execution of two layers: smaller per-layer memory makes layer 1 slower (done at step 1.5 instead of 1) but layer 2 can start early, so both finish before step 3.
- **§IV-B, Figs 6–7:** User config: per memory level, instances, word bits, read/write bandwidth, and the PIM ops supported (add/mul latency at 1-bit word size for bit-serial columns).
- **§IV-E, Fig 8:** 7-D loop view of conv (R, S, P, Q, C, K, N). Output space [N, K, P, Q], input space [N, C, P+R−1, Q+S−1]. Spatial loops (parallel_for) split across instances; temporal loops split into steps.
- **§IV-G:** Overlap definition: input tile t of layer n+1 is ready at the latest time step of any layer-n output tile that intersects it. Analysis is done at **bank level** (channel too coarse, column too many instances).
- **§IV-J:** Whole-network search is greedy layer-by-layer; skip connections in ResNets are assumed to finish in parallel with other layers and are not on the critical path.
- **§VI, Fig 17:** Case study on one BERT encoder: matrix multiplies expressed by setting R, S, P, Q (and N) to 1.

**Results (§V, numbers from the paper):**
- **Overall (Fig 10, normalized to Best Original = Timeloop-based per-layer mapping):**
  - ResNet-18: Best Overlap **1.6×**; Best Transform a further **2.9×** over Best Overlap (Fig 10 bar ≈ 4.6×).
  - VGG-16: Best Overlap **1.17×**; Best Transform **5.0×**.
  - ResNet-50: Best Overlap **1.3×**; Best Transform **18.1×**.
  - Same mapping series: Best Transform vs. Original Transform = 6.5× (ResNet-18), 22.0× (VGG-16), 24.5× (ResNet-50).
- **vs. OverlaPIM at equal runtime (Fig 11):** 7.6× / 15.1× better on original cycles (ResNet-18 / VGG-16) from the larger search; Best Transform is **49.3×–76.1×** faster than OverlaPIM Original. OverlaPIM could not run ResNet-50.
- **Per layer (Fig 12, log scale):** ResNet-50: Best Overlap > 2× on only 10 of 49 layers; Best Transform 4.8×–369.2×. ResNet-18 (layers 2–20): Best Transform 2.3×–474.3×. VGG-16: 4 of 13 layers find no better overlap mapping; Best Transform 3.8×–74.7×. Original/Overlap Transform can be *slower* than Best Original.
- **Memory per layer (Fig 13, 1/2/4 channels):** ResNet-18 4-channel: Best Transform 6.5× over Original Transform, 1.6× over Overlap Transform. ResNet-50 Best Transform 14.6× (1 ch), 31.0× (2 ch), 29.9× (4 ch). Overlap Transform on ResNet-50: 1.3×, 1.5×, 2.2×.
- **Analysis runtime (Fig 14, ResNet-18 layer pairs):** **3.4×–323.1×** faster than OverlaPIM's pairwise comparison; speedup grows faster than quadratic with the number of data spaces.
- **Search order (Fig 15, normalized to Best Original-Backward):** Backward + transform is 1.1× (ResNet-18) and 2.3× (VGG-16) better than Forward. ResNet-50: Middle up to 1.2× better than Forward with transform; Forward 2.9× better than Backward. Gap between the two Middle heuristics up to 41.9×. Starting layers: ResNet-18 L4/L18, VGG-16 L2/L9, ResNet-50 L10/L41.
- **ReRAM (Fig 16, ResNet-18):** Best Overlap **1.16×**, Best Transform **2.42×** overall.
- **BERT encoder (Fig 17):** **1.3×–12.0×** over Best Original (QKᵀ ≈ 12×); transform rarely beats plain overlap here.

**Limitations / what's left out (be honest):**
- **Latency only.** Table I lists energies, but no energy result is reported.
- **Greedy whole-network search.** Each layer is chosen given its neighbor's fixed mapping; global optimization is left to future work (§IV-J).
- **Fixed memory per layer** (a set number of channels), chosen by the user, not optimized. The whole network is assumed resident across 4 HBM stacks; the sentence about replacing finished layers in deeper networks (§III-B) is not modelled or evaluated.
- **Transformation is not free:** it can move partial sums that then need reduction (§IV-I).
- **Model tuning:** the authors "add approximation and adjustment functions in the PIM performance model" (§V-A3). Not validated against a cycle simulator or hardware.
- **Speedups are normalized to their own Timeloop-based baseline**; the abstract's "4.6× to 18.1×" are the Best Transform bars of Fig 10.
- **Text glitches:** Fig 3 caption says "conventional overlap-friendly" (it compares sequential vs. overlap); Table I row reads "HMB Energy"; Table I says Channels/die = 32 while §V-A3 says 128 channels over 4 stacks.

## Figure / table guide
Figure images: `Figures/Figure_NN.png`. Table I: text copy only.

| Item | Where | What it shows |
|---|---|---|
| Fig 1 | §I, p.1 | Two mappings of a 1D conv on one PIM block: loop code + row/column layout of Input/Filter/Output between wordline driver and sense amps. Mapping 1: 4 outputs in parallel (1 step); Mapping 2: 2 outputs in parallel (2 steps) |
| Fig 2 | §III-B, p.3 | HBM-style PIM: channels with controllers, banks; three layers each assigned their own channel region |
| Fig 3 | §III-C, p.3 | (a) Sequential: Layer 1 outputs all, then moves to Layer 2 memory, finishes at time 3. (b) Overlap: smaller per-layer memory, Layer 2 starts on Out0/Out1 early, finishes before time 3 ("Overlap Optimization" band) |
| Fig 4 | §III-D, p.4 | Normalized overlapped latency per conv layer for Timeloop's best mappings: (a) ResNet-18 CONV1–20 (0 to ~0.68), (b) VGG-16 CONV1–13 (0 to ~0.36). Higher = more overlap |
| Fig 5 | §IV-A, p.5 | Framework: DNN interface, user constraints + arch config, global mapper, search method, fine-grained data-space generation, PIM performance model, analytical overlap analysis, transformation (feedback loop) |
| Fig 6 | §IV-B, p.5 | Arch config listing, DRAM PIM: DRAM → Channel (2) → Bank (16) → Column (131,072 instances, 1024 entries; add 196, mul 980 latency at 1-bit) |
| Fig 7 | §IV-D, p.5 | Arch config listing, ReRAM PIM (FloatPIM): ReRAM → Tile (32, 1024 B/W) → Block (8192) → Column (524,288; add 442, mul 696) |
| Fig 8 | §IV-E/F, p.7 | (a) Example 2-level mapping loop nest. (b) Channel-level data spaces over T0–T4. (c) Bank-level data spaces in channel 0; blue boxes mark the 4 and 4·(PQ−2) data spaces Timeloop never generates and the new algorithm fills in |
| Fig 9 | §IV-I, p.8 | (a) Original mapping: every bank row holds Out0–Out3 with ready times t0–t3, so each layer-2 step waits for t3 (no overlap). (b) Transformed: tiles regrouped by ready time, so step i ends at t_i + l_max |
| Table I | §V-A3, p.10 | HBM organization, timing (ns), energy (pJ) |
| Fig 10 | §V-B, p.10 | Overall speedup (x-axis 0–20) for ResNet-50, VGG-16, ResNet-18: Best Original, Best Overlap, Best Original Overlap, Original Transform, Overlap Transform, Best Transform (≈18.1 / 5.0 / 4.6) |
| Fig 11 | §V-C, p.10 | Fast-OverlaPIM vs. OverlaPIM variants for VGG-16 and ResNet-18 (x-axis 0–80; Best Transform ≈76 / ≈49) |
| Fig 12 | §V-D, p.11 | Per-layer speedup over Best Original (log scale): (a) ResNet-50 CONV1–49, (b) ResNet-18 CONV1–20, (c) VGG-16 CONV1–13 |
| Fig 13 | §V-E, p.11 | Original/Overlap/Best Transform at 1/2/4 channels per layer for ResNet-50, ResNet-18, VGG-16, normalized to Best Original at 1 channel |
| Fig 14 | §V-F, p.12 | Analysis runtime speedup over OverlaPIM per ResNet-18 layer pair (log scale), labels give data-space counts A×B (e.g. CONV17 25088×784 ≈ 323×) |
| Fig 15 | §V-G, p.12 | Search methods forward/backward/mid/mid2 × Best Original/Overlap/Transform for VGG16, ResNet-18, ResNet-50 (log scale), normalized to Best Original-backward |
| Fig 16 | §V-H, p.12 | ReRAM PIM, ResNet-18 per-layer speedup (Best Transform up to ~16× on CONV7/8/14/15) |
| Fig 17 | §VI, p.13 | One BERT encoder: FC1, QKᵀ, SV, FFN, FC2; Best Overlap/Transform up to 12× (QKᵀ) |

**Method names in results:** `Best Original` = best per-layer mapping found without overlap (Timeloop-based, the PIM-DL-style baseline [16][17]). `Best Original Overlap` = same mapping, latency re-counted with overlap. `Best Overlap` = search that uses overlapped latency (no transform). `Best Transform` = Fast-OverlaPIM (overlap search + transformation). `Original Transform` / `Overlap Transform` = transformation applied to mappings analyzed without / with overlap. `OverlaPIM *` = same four from the earlier OverlaPIM [29]. `-forward/-backward/-mid/-mid2` = search start point. `N-Channel` = memory per layer.

## Plain-language glossary
- **PIM (processing-in-memory):** computing inside memory instead of moving data to a processor.
- **Digital PIM / bit-serial row-parallel:** values stored as normal bits; logic is done one bit position at a time but on all columns of a row at once.
- **AAP (activate-activate-precharge):** DRAM command sequence that computes a logic function (e.g. majority) across rows.
- **MAJ (majority):** a 3-input logic gate whose output is the value held by at least two inputs; used to build adders in DRAM.
- **HBM2:** stacked high-bandwidth DRAM; organized as stacks → channels → banks.
- **Bank / channel:** independent DRAM blocks / groups of banks with their own controller.
- **FloatPIM:** a ReRAM-based digital PIM design for DNN training/inference.
- **Analog PIM:** weights stored as cell conductances; inputs applied as voltages; needs DACs/ADCs.
- **Mapping:** loop tiling, ordering and parallel assignment of a layer, which also fixes the data layout.
- **Data space:** the block of input/output/weight elements one hardware unit handles in one time step.
- **Spatial vs. temporal loop:** parallel across units vs. step-by-step in time.
- **Computational overlap:** starting the next layer on tiles whose inputs are already finished, before the previous layer completes.
- **Ready time:** the time step when all inputs a tile needs have been produced.
- **Transformation:** re-ordering which tiles each bank processes, by ready time, to increase overlap.
- **Timeloop:** a widely used DNN-accelerator mapping/evaluation tool; Fast-OverlaPIM is built on it.
- **OverlaPIM:** the authors' earlier, slower version (pairwise overlap analysis).
- **PIM-DL:** earlier PIM mapper from the same group that optimizes data layout per layer.
- **Partial sums / reduction:** unfinished outputs and the step that adds them together.
- **Skip connection:** a ResNet link that adds an earlier layer's output to a later one.
- **Forward / Backward / Middle search:** which layer the greedy layer-by-layer search starts from.
- **Speedup (X):** baseline latency ÷ new latency.

## How it relates to our paper
- **Objective:** minimize end-to-end latency with overlap between consecutive layers (overlapped latency). No energy objective or energy results.
- **Decision variables:** each layer's mapping (Timeloop loop tiling, ordering and spatial/temporal assignment, which fixes row/column layout), plus the transformation that re-assigns tiles to banks by ready time, plus the search start layer.
- **Method:** Timeloop-style sampled mapping search (stops after a fixed number of valid mappings), run greedily layer by layer conditioned on the neighbor's mapping; analytical overlap analysis and a sorting/round-robin transformation heuristic. No ILP/MIP/GA.
- **Hardware target:** digital bit-serial row-parallel PIM in HBM2 DRAM (majority/AAP); also a ReRAM digital PIM (FloatPIM) configuration. Analog PIM only discussed.
- **Data layout inside arrays:** yes, implicitly: the mapping decides which rows/columns hold input, filter and output bits (Fig 1), and the cost model counts transposition reads/writes. In-array arithmetic is a fixed cost per add (4n+1 AAPs), not scheduled.
- **Weight residency / reloads / partitioning:** each layer gets a fixed, user-chosen amount of memory (1/2/4 channels) and all layers stay resident across 4 × 8 GB HBM2 stacks. No weight reloads modelled; replacing finished layers in deeper networks is mentioned (§III-B) but not evaluated.
- **Inter-layer pipelining / overlap:** yes, this is the main contribution (overlap of consecutive layers at bank level).
- **Compared against:** Timeloop-based per-layer mappings without overlap ("Best Original", their PIM-DL-style baseline) and their own OverlaPIM; ResNet-18, VGG-16, ResNet-50, one BERT encoder.

**Difference from our work (raw text for related work).** Fast-OverlaPIM (Wang et al., TCAD'25) maps DNN layers onto digital bit-serial DRAM PIM with Timeloop-style loop mappings and chooses them to maximize the overlap between consecutive layers, using an analytical ready-time analysis and a tile-reordering transformation; it optimizes latency only, gives each layer a fixed memory region, and keeps the whole network resident. It treats each in-memory addition as a fixed sequence of row operations. Our work instead schedules the in-memory arithmetic netlist itself into the limited rows of a subarray with a MIP, and selects per-layer tiling and in-array data layout with a GA under an energy objective, with layer groups and weight reloads when the network does not fit.
