# GUIDE — PIM-DL (PACT 2021)

*Per-paper cheat sheet. The general rules for explaining are in the root `CLAUDE.md`.*

## Paper facts
- **PDF:** `PIM-DL-PACT21/PIM-DL-PACT21.pdf`
- **Title:** *PIM-DL: Boosting DNN Inference on Digital Processing In-Memory Architectures via Data Layout Optimizations.*
- **Authors:** Minxuan Zhou, Guoyang Chen, Mohsen Imani, Saransh Gupta, Weifeng Zhang, Tajana Rosing. UC San Diego, Alibaba Group, UC Irvine.
- **Venue:** PACT 2021 (30th International Conference on Parallel Architectures and Compilation Techniques). DOI [10.1109/PACT52795.2021.00021](https://doi.org/10.1109/PACT52795.2021.00021). IEEE copy (University of Florida license). No code link in the paper.
- **COMPASS bib key:** `pimdlGA`. This is the paper OptiPIM (ISCA'25) cites as [65] and uses as its `PIMDL` baseline.
- **Text copy:** `PIM-DL-PACT21/paper_text.txt` (PyMuPDF `page.get_text()`). Ligatures come out as `ﬁ`/`ﬂ`. Algorithms 1–2 (italic math, subscripts), the Fig 2 full-adder equations and Table I (Greek letters, subscripts) are garbled. Tables I–IV come out one cell per line. Check the PDF for these.
- **Page numbers:** printed pages 186–198 (13 pages). Body 186–196, references 197–198. PDF page 1 = printed page 186 (printed = PDF page + 185).
- **Figures:** `PIM-DL-PACT21/Figures/Figure_01.png` … `Figure_17.png` (each image includes its caption). Algorithms 1–2 and Tables I–IV are not saved as images; use the text copy or the PDF.

## Warning: what the genetic algorithm in this paper actually does
- The paper's **layout search is not a genetic algorithm.** Per-layer layouts are picked by a **two-level dynamic program** (Algorithms 1 and 2, §IV-A–B, p.191–192).
- The **genetic algorithm only does block allocation** (§IV-C, p.192–193): it decides *which physical memory blocks* in a tile each layer's work goes to, after the layouts are fixed. It only matters when the in-tile network is non-uniform (mesh, broadcast). On a uniform bus "the block allocation would not impact the overall performance" (§IV-C).
- OptiPIM §6.4.2 says it "implement[s] the method used by PIM-DL [65] based on a genetic algorithm", capped "at 1 hour for each operator". OptiPIM §7.2.1 and §7.3.2 call it "PIM-DL's random search". So OptiPIM's PIMDL is a per-operator search; this paper does not describe a per-operator GA. How OptiPIM adapted it is not in this paper.

## The paper in plain words (cheat sheet)

**The problem.** Digital PIM (DPIM) computes inside ordinary memory (ReRAM, DRAM, SRAM). It works **row-parallel, bit-serial**: one bit-line step acts on every row of a memory block at once. So the data must be laid out just right: operands of one computation side by side in one row, and computations that run together in different rows of the same bit-lines. State-of-the-art DPIM DNN accelerators (FloatPIM, DRISA, NeuralCache) use one fixed **output-parallel** layout: one row per output element. That copies shared inputs and filters many times (§I, §II-B). NeuralCache reports input and filter loading as up to 61% of latency (§I).

**The key idea.** Treat data layout as a mapping problem with three parts (§III):
1. **Operation layout** (§III-A): inside one convolution, which loops are `parallel_for` (spread over rows) and which are `for` (packed side by side in one row, run one after another). More parallel = more rows and more copies; more folded = fewer rows, more bit-lines, more serial steps (Figs 5–6).
2. **Layer layout** (§III-B): across channels. **Output-parallel** (outer `parallel_for` over output channels; partial sums reduced inside a block in log2 N steps) or **input-parallel** (outer `parallel_for` over input channels; partial sums must be moved between rows or blocks). Loops can be split into more levels to "fold" or "split" (Fig 7).
3. **Memory allocation** (§III-C): an ordered set of memory blocks per layer (`#alloc(memory_set = [3,1,2])`). The layer's parallel work is split evenly into segments, one per block, in that order (Fig 8a).

**The search (§IV), three steps:**
```
 DNN layers + hardware config
        |
        v
 [1] Tile-level DP (Alg. 1)   for every run of consecutive layers (N(N+1)/2 groups):
        |                     f[i][j] = min cost of first i layers using j blocks,
        |                     trying every layout t per layer (rb = blocks it needs)
        v
 [2] Global DP (Alg. 2)       split the layer chain into nT tiles:
        |                     f[t][i] = min over j of f[t-1][j] + Cost(group j+1..i)
        v
 [3] Block allocation (GA)    per tile: which physical block gets which segment,
        |                     fitness = simulated execution time, 3000 generations
        v
 layout + tile + block placement  ->  Glow DPIM back-end -> operation trace -> simulator
```

**Hardware (Table II, §V, p.193):**
```
 DPIM system: 32 tiles, linked 1*32 as a chain; inter-tile SerDes 160 GB/s, 8-cycle latency
   Tile: 256 memory blocks (16*16 by default), inter-block network (bus / mesh / broadcast)
     Block: 1024 bit-lines (columns) x 1024 word-lines (rows) = 1 Mb
 Total 32 * 256 * 1 Mb = 8 Gb
```

**Key ideas by section:**
- **§II-A, Figs 1–2:** Tile-based DPIM model. ReRAM NOR in memory; a 1-bit full adder takes 12 NOR steps; an n-bit vector add takes 12n + 1 steps for all rows at once, with 12 reserved intermediate bit-lines.
- **§II-B, Fig 3:** Dynamic accelerators (all memory for one layer at a time, reload weights per layer) vs. static (weights of all layers stay in memory, layers pipelined). Dynamic is a special case of static. The paper focuses on static.
- **§III, Fig 4:** Design-space size: S^n global layouts for n layers; Nm(Nm−1)…(Nm−k+1) memory allocations per layout (Nm = memory resources, k = resources needed). Granularity of allocation = memory block.
- **§III-A, Figs 5–6:** Four 1D-conv mappings with area and compute cost, e.g. fully parallel = 3·n bit-lines, 4 word-lines, 1 vector MAC + 2 data movements + 1 vector add; fully serial = 7·n bit-lines, 1 word-line, 4 vector MACs + 1 vector add. A second tiling level adds more choices.
- **§III-B, Fig 7:** Output-parallel needs N·M·O rows; input-parallel needs N·O rows but M·F·b bit-lines (b = bit width). Example: 3×3 filter at 8 bit = 72 bit-lines, so a 1024-bit-line block fits only 13 filters.
- **§III-C, Fig 8:** Four data movement types: intra-layer intra-block, intra-layer inter-block, inter-layer inter-block, inter-layer inter-tile.
- **§IV, Algs 1–2, Figs 9–10:** The DP and the GA (details in "Facts the baselines need").
- **§V:** Implemented in the Glow compiler (new DPIM back-end emits an operation trace), evaluated on an in-house cycle-accurate simulator. Circuit numbers: ReRAM VTEAM model in HSPICE (Table I), DRAM from a Micron DDR3 datasheet, CMOS parts in CACTI at 32 nm, interconnect in Orion 3.0 at 45 nm scaled to 32 nm.

**Results (§VI, numbers from the paper):**
- **Uniform bus (Fig 12, §VI-A2):** layout optimization gives **18.8%** average speedup over Out-Max; **41.0%** and **13.6%** over the worst and best fixed heuristic; **30.5%** less memory than Out-Max.
- **Non-uniform (Fig 13, §VI-A3):** **1.20×** (Mesh) and **1.94×** (Broadcast) over Out-Max. With PIM-DL, Broadcast is **1.61×** faster than Mesh and needs **81.1%** less interconnect area.
- **FloatPIM (Fig 14, §VI-B):** >95% of layers pick a fine-tuned layout; only 1% keep FloatPIM's fully output-parallel one; **2.5×** speedup.
- **NeuralCache (Figs 15–16, §VI-B):** **2.6×** speedup and **1.5×** energy efficiency (vgg19 speedup 9.85×). No InceptionV2 layer keeps NeuralCache's OUT-1.
- **Co-design (Table IV, Fig 17, §VI-C), 8-bit fixed point:** SysR vs FloatPIM **3.7×** faster, **2.0×** more energy-efficient; SysD vs DRISA **2.7×** / **4.3×**; SysS vs NeuralCache **2.0×** / **2.8×**. The abstract's "3.7× and 4.3×" takes the speed from SysR and the energy from SysD.

**Limitations / what's left out (be honest):**
- **All simulated** with an in-house simulator; no code release named in the paper.
- **No optimizer runtime** is reported anywhere (not for the DP, not for the GA).
- The candidate layout set per layer ("foreach layout t") is never listed. Experiments name only fixed families (In/Out × Max/Mid/Min, §VI-A1; IN-1…5 / OUT-1…5, Fig 16; Original Input/Output, Input w/ Split, Output w/ Fold, Fig 14a).
- The cost equations for compute, loading and movement are not written out; costs come from "hardware simulation" (§IV-A).
- Small inconsistencies: §IV-B text says f[t−1][j−1] + cost(j, i), Algorithm 2 says f[t−1][j] + Cost(Layout[j+1][i]). §IV-A says the GA allocates blocks "for a specific layer", §IV-C says for a layer group in a tile. §VI-C says Fig 17 is normalized to SysR, the caption and axis say FP. Table IV lists "8Gb/tile" for 32 tiles, §V says 8 Gb total.
- CNN only (8 ImageNet models, Table III). Only convolution is worked through; fully connected is "also … a nested loop" (§III).

## Facts the baselines need

### 1. Search space: what one candidate encodes
- **Per layer i, a layout strategy l_i** (§III): a loop nest over M (output channels), N (input channels), F (filter), O (outputs) for the 1D-conv example (Fig 4b). Each loop is `parallel_for` (spatial over rows) or `for` (sequential, packed in one row). Loops may be split into more levels (Fig 6: f = f1·F0 + f0, o = o1·O0 + o0). Loop order matters only through **whether input- or output-channel loop is outer** (§III-B3).
- **Per layer i, a memory allocation m_i** (§III-C): an *ordered* set of memory blocks; parallel work is split evenly over them in order.
- **Global:** L = {l_1…l_n}, M = {m_1…m_n} (§III). Plus the tile each layer group lands on (§IV-B).
- **Layout cost facts used by the search (§III-A, §III-B):** row (word-line) count and bit-line count of each layout set how many blocks it needs (rb = MemoryCost(i, t), Alg. 1). Output-parallel: N·M·O rows. Input-parallel: N·O rows, M·F·b bit-lines.
- **What the GA candidate encodes (§IV-C, Fig 10):** only the block placement inside one tile (see §3 below). Layouts are fixed before the GA runs.

### 2. Layout search = two dynamic programs (not GA)
- **Algorithm 1, tile-level (p.191, §IV-A):** `optimizeLayerGroup(group: layer[n], nBlk)`. Init f[:N][:N] = inf, f[0, :N] = 0. For i = 1..n, for each layout t of layer i: rb = MemoryCost(i, t); for j = req_blk..nBlk: if f[i−1][j−rb] + PerfCost(i, t) < f[i][j], update and record decision[i][j] = t. Run on every group of consecutive layers (N(N+1)/2 groups). Only consecutive layers share a tile, because intra-tile bandwidth is much higher than inter-tile.
- **PerfCost(i, t) (§IV-A)** = data loading + computation + intra-layer data movement + inter-layer data movement.
  - Loading and compute: "accurately calculated" per layer and layout from the layer's dimensions.
  - Intra-layer movement: approximated with a **uniform in-tile bus**, cost = function of moved data size (block positions unknown at this point).
  - Inter-layer movement: average inter-block bandwidth if the producer is in the same group, else average inter-tile bandwidth.
  - "Our cost estimation is based on hardware simulation" (§IV-A). No equations given.
- **Algorithm 2, global (p.192, §IV-B):** f[0][0] = 0, else inf. For t = 1..nT, i = 1..N, j = 0..i−1: f[t][i] = min f[t−1][j] + Cost(Layout[j+1][i]). Backtrack from f[nT][N]. Layers taken in topological order.
- **Hybrid static/dynamic (§VI-C):** when a model does not fit, "removing the cross-tile cost in the global optimization". Dynamic accelerators (NeuralCache): per-layer layout choice using the whole memory (§VI-B).

### 3. The genetic algorithm (block allocation, §IV-C, Fig 10, p.192–193)
| Item | What the paper says |
|---|---|
| Purpose | Place each layer's allocated blocks on physical block positions in one tile, for non-uniform networks (Fig 9: same allocation costs 1–2 hops vs. 3–4 hops on a mesh) |
| Scope | One tile / layer group ("tile usually contains hundreds of memory blocks"); §IV-A says "for a specific layer" |
| Chromosome | A vector over all blocks of the tile; each entry is a layer's block label (A1…A4, B1…B4). Unused blocks are encoded as empty blocks (E1) so the vector length = number of blocks in a tile. A permutation |
| Initialization | Group each layer's blocks together (contiguous), then shuffle the order between layers (Fig 10a) |
| Fitness | Execution time from hardware simulation; the simulator takes the block allocation, the layout strategy and the hardware configuration (Fig 10b) |
| Selection | "Fitness-based selection" (Fig 10b caption). Method not given |
| Mutation | Randomly swap two blocks **of the same layer** (Fig 10c: A1 ↔ A3) |
| Crossover | "swaps the same position in two allocations" (§IV-C). Fig 10d: parents `A1 A2 A3 A4 B1 B2 B3 B4 E1` and `B1 B2 B3 B4 A1 A2 A3 A4 E1`, position 2 swapped, child `A1 B2 A3 A4 B1 A2 B3 B4 E1`. So the child takes parent 2's gene at that position, and the displaced gene (A2) moves to where that gene (B2) sat in parent 1. The child stays a valid permutation |
| Generations | **3000** ("to find the near-optimal block allocation within reasonable time") |
| Reference | Whitley, "A genetic algorithm tutorial", 1994 [39] |
| Population, rates, elitism, seed, runtime | Not stated |

### 4. Objective
- **Performance (execution time) only.** DP minimizes summed PerfCost (§IV-A–B). GA fitness = simulated execution time (§IV-C). Energy is reported in results (§VI-B, §VI-C) but is **not** in any objective.
- Memory usage is a constraint through block counts (j ≤ nBlk in Alg. 1), not an objective term.

### 5. Hardware targets and parameters
- **Default (Table II, §V):** 32 tiles (1×32 chain), 256 blocks/tile (16×16), block = 1024 × 1024, total 8 Gb. Inter-tile SerDes 160 GB/s average, 8-cycle latency (HMC-style). Inter-block NoC: 128-bit channels, 3 cycles router + 1 cycle wire zero-load delay (§V).
- **In-tile networks (Fig 11, §VI-A1):** Bus = global bus, each 8 blocks share a channel, 512 GB/s total (like a 32-vault HMC). Mesh. Broadcast = blocks in 16 columns of 16, one-direction 1-to-N transfer between two columns (modified FloatPIM chain). Inter-tile always mesh-like in §VI-A (mesh, chain, bus give similar results).
- **ReRAM device (Table I):** VTEAM, R_ON 10 kΩ, R_OFF 10 MΩ, E_set 23.8 fJ, E_reset 0.32 fJ, E_NOR 0.29 fJ, E_search 5.34 pJ, T_NOR 1.1 ns, T_search 1.5 ns, T_switch 1 ns, V_RESET 1 V, V_SET 2 V, k_on −216.2 m/s, k_off 0.091 m/s, α 4, V_T,ON −1.5 V, V_T,OFF 0.3 V, x_on 0, x_off 3 nm. I_ON/I_OFF = 10^3 (§V).
- **Compute primitive (§II-A):** NOR; full adder = 12 NOR steps; n-bit add = 12n + 1 steps, 12 intermediate bit-lines reserved.
- **Co-design systems (Table IV):** SysR ReRAM static broadcast, 32 tiles, 40.9 mm²; SysD DRAM dynamic broadcast 8 Gb, 31.0 mm²; SysS SRAM dynamic broadcast 35 MB, 210.3 mm²; FloatPIM 30.6, DRISA 28.5, NeuralCache 189.8 mm².
- **Precision:** 8-bit fixed point in §VI-C. Not stated for §VI-A/B.

### 6. Operators and workloads
- Convolution worked through (1D-conv example); fully connected "can also be represented as a nested loop" (§III). No GEMM/attention results.
- 8 ImageNet CNNs (Table III): AlexNet (depth 7, 7.27 G MACs), DenseNet (120, 4.87 G), GoogleNet (21, 16.04 G), InceptionV2 (33, 12.27 G), MobileNet (53, 573.78 M), ResNet50 (49, 3.87 G), Vgg19 (18, 196.32 G), SqueezeNet (17, 861.34 M).

### 7. Results and runtimes
- Results in §VI (listed above). **No search runtime** for DP or GA is given; only "within reasonable time" for 3000 generations.
- Baselines in §VI-A use **sequential block allocation** (each layer's blocks placed in order).

### How to re-implement it (for our per-operator digital-PIM baseline)
1. **Candidate layouts per operator.** Enumerate the paper's layout families for the layer: output-parallel vs. input-parallel outer channel loop (§III-B), each loop `parallel_for` or `for` (§III-A), optional extra split level (Fig 6). Express each candidate in our mapping form (loop splits over subarrays/rows vs. sequential).
2. **Resource need.** For each candidate compute rows and bit-lines (§III-A/B rules) and so rb = number of subarrays (our "blocks") it needs. Drop candidates that need more than the subarrays available.
3. **Pick the layout.** For one operator alone, Algorithm 1 with n = 1 is just: take the candidate with the lowest PerfCost among those with rb ≤ nBlk. PerfCost = loading + compute + intra-layer movement + inter-layer movement, here scored by **our** cost model (the paper's own costs come from its simulator).
4. **For a whole network (if needed),** run Algorithm 1 on all consecutive layer groups and Algorithm 2 across tiles (§IV-A–B).
5. **Place blocks with the GA (§IV-C)** when the in-tile network is non-uniform: chromosome = permutation of the tile's block slots with layer labels and empty blocks; init = layers grouped and layer order shuffled; mutation = swap two blocks of the same layer; crossover = position swap with displaced-gene relocation (Fig 10d); fitness = our latency for that placement; run 3000 generations.
6. **Per-operator GA as in OptiPIM (if we follow OptiPIM's baseline instead):** OptiPIM ran a GA per operator with a 1-hour cap (OptiPIM §6.4.2). The genome over loop factors and the operators for it are **not** in this paper; they would be our own choices and must be documented as such.
7. Report the mapping, its cost under our model, and search time per operator.

### Not stated in the paper (a re-implementation must choose and document)
- GA population size, selection method (only "fitness-based"), crossover rate, mutation rate, elitism, random seed, number of crossover positions per child.
- GA stopping rule other than the fixed 3000 generations; no time cap (OptiPIM's 1-hour cap is OptiPIM's).
- Any GA over loop factors / per-operator mapping (the paper's GA searches block placement only).
- The full list of candidate layouts per layer ("foreach layout t") and the degrees behind Max/Mid/Min and IN/OUT-1…5.
- Equations for computation, data loading, intra- and inter-layer movement costs; the simulator; clock frequency.
- How PerfCost combines layers in a pipelined static accelerator (Alg. 1–2 simply add costs).
- How MemoryCost rounds partial blocks, how reserved intermediate bit-lines count, and req_blk in Alg. 1.
- Handling of non-chain graphs (branches in GoogleNet/DenseNet) beyond "topologically sorted order".
- Whether Alg. 2 allows empty tiles (j ranges 0..i−1, so each tile gets at least one layer).
- Precision for §VI-A/B; batch size; how FC layers and stride/padding are mapped.
- Optimizer runtimes; code.

### Compare: the ASPLOS'24 PIM-DL (`../PIM-DL/GUIDE.md`)
- Different paper, same name: Li et al., ASPLOS 2024, turns GEMMs into lookup tables (LUT-NN) on commodity DRAM-PIMs (UPMEM, HBM-PIM, AiM) and tunes mappings by **exhaustive traversal with an analytical latency model**. No GA.
- This PACT'21 paper (Zhou et al.) maps CNN layers onto bit-serial DPIM memory blocks with **two DPs + a block-placement GA**. It is the one OptiPIM and COMPASS (`pimdlGA`) cite.

## Figure / table guide
Figure images: `Figures/Figure_NN.png`. Tables and algorithms: text copy / PDF.

| Item | Where | What it shows |
|---|---|---|
| Fig 1 | §II-A, p.187 | (a) Tile-based DPIM: host, unified interface, tiles, inter-tile interconnect. (b) Array of memory blocks in a tile on an inter-block interconnect |
| Fig 2 | §II-A, p.187 | ReRAM DPIM: (a) word-line/bit-line drivers; (b) in-memory NOR; (c) NOR-based full adder equations; (d) bit-serial row-parallel vector add with 12 intermediate bit-lines |
| Fig 3 | §II-B, p.188 | (a) Dynamic vs. (b) static DPIM acceleration over blocks and steps; (c) output-parallel layout with heavy duplication; (d) folding two outputs per row: ~2× less data, 2× more computation |
| Fig 4 | §II-B, p.189 | (a) DPIM accelerator abstraction: memory blocks with computing rows, non-uniform communication. (b) 1D-conv loop nest over m, n, f, o |
| Fig 5 | §III-A, p.189 | Four 1D-conv mappings (parallel/sequential f and o): layout rows, area cost (3n–7n bit-lines, 1–4 word-lines) and compute cost (vector MACs, moves, adds) |
| Fig 6 | §III-A, p.189 | Two-level tiling of the 1D conv (f1, o1 parallel; o0 parallel; f0 sequential): 5n bit-lines, 4 word-lines, 2 vector MACs + 1 add |
| Fig 7 | §III-B, p.190 | (a) Output-parallel layout over two blocks with in-block reduce. (b) Input-parallel layout in one block, partial sums moved to rows for O[2], O[3] |
| Fig 8 | §III-C, p.191 | (a) `#alloc(memory_set=[3,1,2])` splitting outputs over blocks 3, 1, 2. (b) Global layout of 4 layers (out/in/in/out-parallel) with the 4 movement types |
| Alg 1 | §IV-A, p.191 | Tile-level DP f[i][j] over layers and blocks |
| Alg 2 | §IV-B, p.192 | Global DP f[t][i] over tiles and layers |
| Fig 9 | §IV-C, p.192 | (a) Layers A and B with 4 blocks each and their transfers. (b) Two placements on a 3×3 mesh: 1–2 hops vs. 3–4 hops |
| Fig 10 | §IV-C, p.193 | The GA: (a) init (layers grouped, order shuffled, E1 = empty); (b) fitness = simulated execution time from allocation + mapping + arch config; (c) mutation = swap within a layer; (d) crossover = position swap |
| Table I | §V, p.193 | ReRAM VTEAM device parameters (energy, timing, voltages) |
| Table II | §V, p.193 | Block 1024×1024; 256 blocks/tile (16×16); 32 tiles chained; SerDes 160 GB/s, 8-cycle |
| Table III | §V, p.194 | 8 CNNs: depth, width, #MACs, #parameters |
| Fig 11 | §VI-A1, p.194 | In-tile networks: (a) multi-channel bus, (b) mesh, (c) forward broadcast with routers |
| Fig 12 | §VI-A2, p.194 | Speedup (top) and memory usage (bottom) of Out/In × Max/Mid/Min and Proposed on Bus, normalized to Out-Max |
| Fig 13 | §VI-A3, p.195 | Out-Max vs. PIM-DL on Bus, Mesh, Broadcast, normalized to Bus Out-Max (squeeze Broadcast PIM-DL = 12.68) |
| Fig 14 | §VI-B, p.195 | FloatPIM: (a) share of layers per layout scheme; (b) time breakdown compute / intra-layer / inter-layer movement, Fp vs. FpDL |
| Fig 15 | §VI-B, p.195 | NeuralCache: speedup and energy-efficiency gain per CNN (vgg19 speedup 9.85) |
| Fig 16 | §VI-B, p.195 | Layout chosen per InceptionV2 conv layer (IN-1…5, OUT-1…5); red line = NeuralCache's OUT-1 |
| Table IV | §VI-C, p.196 | SysR/SysD/SysS vs. FloatPIM/DRISA/NeuralCache: technology, mode, interconnect, size, area |
| Fig 17 | §VI-C, p.196 | Performance/area and energy-efficiency/area averaged over CNNs, normalized to FP |

**Method names in results:** `Out`/`In` = fully output-/input-parallel layouts; `Max`/`Mid`/`Min` = three fine-tuned degrees of parallelism (§VI-A1). `Proposed`/`PIM-DL` = this paper's optimization. `Fp`/`FpDL` = FloatPIM original / with PIM-DL. `OUT-1` … `OUT-5`, `IN-1` … `IN-5` = fine-tuned output-/input-parallel layouts; OUT-1 = fully output-parallel (Fig 16). `SysR/SysD/SysS` = the authors' ReRAM/DRAM/SRAM co-designs; `FP`, `DR`, `NC` = FloatPIM, DRISA, NeuralCache.

## Plain-language glossary
- **DPIM (digital processing in-memory):** computing with digital logic steps inside ordinary memory arrays, no analog-to-digital conversion.
- **Analog PIM:** crossbars doing multiply-add with currents; needs costly converters (ISAAC, PRIME, PipeLayer).
- **Row-parallel bit-serial:** one bit-line operation hits every row of a block at once, one bit at a time.
- **NOR / universal operation:** a logic gate from which any function can be built.
- **Full adder:** adds two bits plus a carry. Here 12 NOR steps.
- **Bit-line / word-line:** column wire / row wire of a memory array.
- **Memory block:** one 1024 × 1024 array; the unit of allocation here.
- **Tile:** a group of 256 blocks sharing an inter-block network.
- **Data layout:** where each operand sits (which row, which bit-lines).
- **Output-parallel layout:** one row per output element; outputs computed in parallel; inputs and filters copied.
- **Input-parallel layout:** rows grouped by input channel; partial sums must be gathered across rows/blocks.
- **Fold / split:** put several computations in one row (fewer rows, more serial steps) / break a loop into more levels.
- **parallel_for / for:** spatial loop across rows / sequential loop within a row.
- **Partial sum / reduction:** a not-yet-finished output piece / adding the pieces up.
- **Static vs. dynamic accelerator:** all layers' weights kept in memory and pipelined / whole memory reused one layer at a time.
- **Memory set / allocation:** ordered list of blocks given to a layer.
- **Global layout:** layouts and block sets for all layers together.
- **Dynamic programming (DP):** solving a big optimization by building it from best answers to smaller pieces.
- **Genetic algorithm (GA):** search that keeps a population of candidates, recombines (crossover) and perturbs (mutation) them, and keeps the fitter ones.
- **Chromosome / fitness:** the encoded candidate / its score (here execution time).
- **Mesh / bus / broadcast:** grid network with hops / shared wire / one-to-many transfer between block columns.
- **Hop:** one router-to-router step in a network.
- **SerDes / HMC:** serializer-deserializer link / Hybrid Memory Cube stacked memory.
- **Glow:** an open-source machine-learning graph compiler used to implement PIM-DL.
- **VTEAM / HSPICE / CACTI / Orion:** memristor model / circuit simulator / memory area-power model / network-on-chip power model.
- **Fixed point:** integer-style number format with a fixed binary point (8-bit here).
