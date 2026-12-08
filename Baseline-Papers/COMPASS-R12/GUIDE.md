# GUIDE — COMPASS-R12

*Per-paper cheat sheet. The general rules for explaining are in the root `CLAUDE.md`.*

*Folder name: "R12" = reference [12] in the reviewer comments. Reviewer 1.1 pointed out that this paper has the same name as ours (our COMPASS, to be renamed PIMWeave).*

## Paper facts
- **PDF:** `COMPASS-R12/COMPASS-R12.pdf`
- **Title:** *COMPASS: A Compiler Framework for Resource-Constrained Crossbar-Array Based In-Memory Deep Learning Accelerators.*
- **Authors:** Jihoon Park and Jeongin Choe (equal contribution), Dohyun Kim, Jae-Joon Kim. Seoul National University.
- **Venue:** DATE '25 (Design, Automation and Test in Europe 2025). The arXiv copy has no venue line: [arXiv 2501.06780v1](https://arxiv.org/abs/2501.06780), 12 Jan 2025. No code link in the paper. The framework is built by extending the open-source PIMCOMP compiler (§IV-A2).
- **Text copy:** `COMPASS-R12/paper_text.txt` (PyMuPDF extraction). Algorithm 1 is split into one token per line (line numbers on their own lines). The partition-score formula in §III-C2 (m(x), F[p,q], R) is garbled; use the PDF. Figure labels are scattered through the text. Tables I and II are readable but one cell per line.
- **Page numbers:** 7 PDF pages, no printed page numbers. Body pp. 1–6 (§VI Conclusion ends p. 6), references p. 7.
- **Figures:** `COMPASS-R12/Figures/Figure_01.png` … `Figure_10.png` (each image includes its caption). Tables I–II and Algorithm 1 are not saved as images; use the text copy.

## The paper in plain words (cheat sheet)

**The problem.** Crossbar in-memory accelerators keep the DNN weights inside the crossbars and do matrix-vector multiplies (MVM) there. Real chips hold only a few hundred KB to a few MB of weights (§I). Existing PIM compilers (PUMA, PIMCOMP) assume *all* weights fit on chip. So a big network (VGG16, 66 MB) simply cannot be compiled for a small chip.

**The key idea.** Cut the network into **partitions** that each fit on chip. Run one partition at a time. Between partitions, **replace the weights** (load the next partition's weights from DRAM and write them into the crossbars) and park the intermediate activations in DRAM. Inside a partition, run the layers as a **pipeline** and **replicate** weights of slow layers to balance it, as earlier compilers do for a whole on-chip model. Choose the cut points with a **genetic algorithm (GA)**.

**Analogy.** A small kitchen that can only lay out the tools for a few recipe steps at a time. You set up steps 1–3, run a batch of dishes through, store the half-made dishes in the fridge, clear the counter, set up steps 4–6, and continue. Where you cut the recipe decides how often you clear the counter and how well each counter setup flows.

**Hardware template (§II-A, Fig 1).** Macro–core–chip hierarchy taken from PIMCOMP: many PIM cores on a bus plus a global memory (DRAM). Each core has an MVM unit (crossbar CIM macros), a vector functional unit (VFU), local memory (SRAM), instruction cache and register file. New: a **weight replace phase** where weights come from global memory and are broadcast to the crossbars for writing.

**The flow (Fig 3):**
```
 h/w config + DNN model
        |
 (i) Partition generator
        decompose: split each weight matrix along the OUTPUT dimension
                   into "partition units" x_i, each fits one core
        reassemble: a partition = a span of consecutive units
                   {x_i | pos0 <= i < pos1}; a list of partitions
                   covering the model = a "partition group" PG
        (validity map: for each start pos, which end pos is still legal)
        |
 (ii) Partition optimizer = COMPASS GA
        for each PG: optimize each partition on chip
             (core mapping + weight replication, modified PIMCOMP)
             fitness(PG) = sum of partition fitness (throughput or power)
        keep top n_sel PGs, mutate n_mut of them:
             merge / split / move / fixed-random
        repeat for G generations -> best PG
        |
 (iii) Scheduler: emits per-core instructions per partition
        LOAD WEIGHT, WRITE WEIGHT, LOAD DATA, MVMUL,
        SEND/RECV DATA, STORE DATA
        Chip@T0 runs P0, Chip@T1 runs P1, ...
```

**How a network that does not fit is partitioned (§II-B, §III-B, Fig 2, Fig 4):**
- **Partition unit.** Each Conv/Linear weight matrix is cut along the output dimension into units sized to fit one core's in-memory footprint. These are the smallest pieces. A big layer can therefore span several partitions; small early layers can share one partition.
- **Partition.** A contiguous span of units (start, end positions). Three validity rules: (1) a unit is not bigger than one core; (2) units from the same kernel share one replication count; (3) total size *after replication* fits the chip.
- **Validity map (Fig 5).** Pre-computed table of legal (start, end) pairs so random generation always gives legal partitions. Bigger model or smaller chip → more of the map is invalid.
- **Non-crossbar layers** (batch norm, activations): placed in the same partition as their producer Conv/Linear, found by walking back the layer DAG.
- **Memory access management.** Entry nodes of a partition load from DRAM; exit nodes store to DRAM. A partition can have several entries/exits (e.g. a ResNet skip that crosses a partition boundary).
- **Execution.** Partitions run one after another. Weights are replaced between them. Cores that finish early layers start their weight replacement earlier (better use of DRAM bandwidth).
- **Batching.** Each partition processes a whole batch before its weights are replaced, so weight writes are amortized. Larger batch = higher throughput and lower energy per inference, but longer end-to-end latency, so batch should stay small (§II-B).

**Key ideas by section:**
- **§I:** Motivation. Prototype CIM chips have a few hundred KB to a few MB (refs to ISSCC/VLSI chips). Digital NPU compilers ignore MVM parallelism; PIM compilers assume all weights fit.
- **§II-A, Fig 1:** Weight reuse phase vs. weight replace phase.
- **§II-B, Fig 2:** Partitioned execution; pipelining inside a partition; replication + replacement is a joint problem; batching trade-off.
- **§III-A, Fig 3:** Three components: partition generator, partition optimizer, scheduler.
- **§III-B, Figs 4–5:** Decomposition, validity rules, validity map, non-crossbar layers, multi-entry/exit load/store attributes.
- **§III-C, Algorithm 1:** GA. Gene = partition; chromosome = partition group. Fitness = sum of partition fitness, user picks power or throughput (§III-C1). Partition score R = partition fitness ÷ expected fitness of the same span of units across the population (§III-C2); the worst-scoring partition (or neighbor pair) is mutated. Four mutations (§III-C3): **Merge** (two neighbors → one), **Split** (one → two at a random point), **Move** (shift one unit between neighbors), **FixedRandom** (keep the best partition, regenerate the rest randomly).
- **§IV-A:** Setup. PIMCOMP/PUMA core design scaled to 16 nm; bus interconnect; 256×256 crossbars; power from the 16 nm IMC-SRAM prototype of Jia et al. (ISSCC'21, ref [5]); write power taken from that prototype; inference power = ADC power + other parts scaled by wordline count. DRAM energy: memory trace from the schedule fed to DRAMsim3. 4-bit weights and activations. GA: population 100, 30 generations, n_sel = 20, n_mut = 80, early stopping, mutations equally likely (§IV-A3).
- **Table I:** VFU 12 per core, 22.8 mW; local memory 64 kB per core, 18.0 mW; control unit 8.0 mW; DRAM LPDDR3 8 GB (trace-based). Chips: **S** = 16 cores × 9 crossbars, 1.125 MB, 1.57 W; **M** = 16 × 16, 2.0 MB, 2.80 W; **L** = 36 × 16, 4.5 MB, 6.30 W. (1.125 MB = 16 × 9 × 256 × 256 bits, i.e. the capacity counts one bit per cell.)
- **Table II:** VGG16 65.97 MB (58.95 MB linear + 7.02 MB conv); ResNet18 5.569 MB; SqueezeNet 0.58725 MB. "Prev." (earlier compilers) can map only SqueezeNet on these chips; COMPASS maps all three.
- **§IV-A2 Baselines:** **Greedy** = pack as many consecutive layers as fit. **Layerwise** = one Conv/Linear layer (plus its trailing non-Conv nodes) per partition. All three schemes are built on PIMCOMP; PIMCOMP's latency estimator was extended to count weight loads and intermediate load/store.
- **§V-A:** Why GPU/NPU compilers don't fit PIM: high write cost, crossbar-granularity data movement.
- **§V-B:** Evaluated only on SRAM. Claims it extends to ReRAM (fewer rewrites helps endurance) and MRAM (parameterize write cost). Not evaluated.

**Results (§IV-B, numbers from the paper):**
- **Throughput (Fig 6):** **1.78×** higher than the baselines on average. Vs. greedy: 1.80× (VGG16), 1.71× (ResNet18), 2.24× (SqueezeNet). Vs. layerwise: 1.56×, 1.31×, 1.98×. VGG gains are larger on the large chip; ResNet18-L shows lower throughput than the smaller chips for all methods.
- **Per-partition latency (Fig 7, ResNet18-M-16):** greedy 2.98 ms, layerwise 2.20 ms, COMPASS 1.32 ms → **2.26×** and **1.67×** speed-up. Greedy's first partition P0 takes over 95% of the time (little replication). Layerwise has many partitions → more DRAM traffic.
- **Energy / EDP (Fig 8, ResNet18-S, batch 1–16):** COMPASS uses *more* energy per inference than greedy (more replication → shorter pipelines → more DRAM traffic) but better EDP: **1.28×** vs. greedy and **2.08×** vs. layerwise on average.
- **Batch size (Fig 9):** weight load + write energy relative to MVM energy is ×3.65–×4.03 at batch 1 and ×1.18–×1.21 at batch 16 (chips S/M/L). At batch 1 weight loading dominates; at 16 it is amortized.
- **GA convergence (Fig 10, ResNet18-M-16):** best number of partitions is usually reached by generation 9–10; the population then refines within that count. Fitness axis about 1.0–1.4 ×10⁶.

**Limitations / what's left out (be honest):**
- **Simulation only.** Energy from scaled numbers of one SRAM CIM prototype + DRAMsim3. No silicon run.
- **Small evaluation:** three CNNs (VGG16, ResNet18, SqueezeNet), three chip sizes, batch 1–16, two simple baselines (greedy, layerwise). No comparison with other partitioning work.
- **Partitions are contiguous spans** in one fixed unit order. Non-contiguous grouping is not considered.
- **Inside a partition** the mapping is PIMCOMP's (core mapping + replication); COMPASS does not change intra-crossbar layout or tiling.
- **"Optimal" wording.** The paper says the GA finds "the optimal partitioning"; a GA gives no optimality proof.
- **Fitness is power or throughput**, chosen by the user; EDP is reported but not stated as the fitness used in Figs 6–9.
- **Only SRAM evaluated.** ReRAM/MRAM claims (§V-B) are untested.
- **CNNs only.** No transformer or LLM workloads.

## Figure / table guide
Figure images: `Figures/Figure_NN.png`. Tables and Algorithm 1: text copy only.

| Item | Where | What it shows |
|---|---|---|
| Fig 1 | §II-A, p.1 | Chip: global memory (DRAM) + PIM cores on a bus. Blue = weight reuse phase (data load/store), red = weight replace phase (load weight → weight replacement). Core detail: local memory (SRAM), MVM unit of CIM macros, instruction cache, register file, VFU |
| Fig 2 | §II-B, p.2 | Timeline: partition 0 (Conv1–Conv3) runs on Chip@T0 with replicated weights, stores output to global memory; partition 1 (Conv4–…) at T1 replaces weights and loads that output |
| Fig 3 | §III-A, p.2 | Framework: (i) generate N partition groups (decompose model → partition units → reassemble); (ii) find optimal group (on-chip optimize = core mapping + replication, fitness per partition summed, e.g. 94+64+183 = 341; select top-k; mutate by merge/split/move/fixed rand); (iii) generate instructions per chip time step |
| Fig 4 | §III-B, p.3 | Weights split into units x0…x4; partition P0 = (pos0, pos1) placed on Chip@T0; then weight replication fills the chip with copies of x0,x1 and x2,x3 |
| Fig 5 | §III-B1, p.3 | Validity maps (black = valid (x_i, x_j) pairs) for SqueezeNet / ResNet18 / VGG16 on Chip-L and Chip-S. M = number of partition units: 27/60/206 (L), 30/67/209 (S). VGG16 valid region is a thin band |
| Table I | §IV-A1, p.4 | Hardware config: VFU, local memory, control unit, DRAM; chips S/M/L (cores, crossbars per core, MB, W) |
| Table II | §IV-A2, p.4 | Model sizes (linear/conv/total MB) and whether earlier compilers (✗) or COMPASS (✔) can map them |
| Algorithm 1 | §III-C, p.4 | The GA loop: generate PGs, compute PG fitness, sort, keep n_sel, mutate n_mut (worst partition by score R), repeat G times, return best |
| Fig 6 | §IV-B1, p.5 | Throughput (inference/s) vs. batch 1–16 for VGG16 / ResNet18 / SqueezeNet × Chip-S/M/L. Bars: Greedy, Layerwise, COMPASS (dark) |
| Fig 7 | §IV-B1, p.5 | ResNet18-M-16 per-partition latency bars: Greedy 2.98 ms (P0 dominates, ×2.26), Layerwise 2.20 ms (many small partitions, ×1.67), COMPASS 1.32 ms (×1.0). First three partitions coloured |
| Fig 8 | §IV-B2, p.6 | ResNet18-S, batch 1–16: inference energy (µJ, left) and EDP (nJ·s, right) for the three schemes |
| Fig 9 | §IV-B3, p.6 | ResNet18: energy of weight load + weight write + MVMUL normalized to MVMUL, for chips L/M/S × batch 1/2/4/8/16. ×4.03 (L-1) down to ×1.18 (L-16, S-16) |
| Fig 10 | §IV-B4, p.6 | GA fitness vs. generation (ResNet18-M-16); "+" = mutated, "o" = selected; colour = number of partitions (≤8, 9–10, 11+) |

**Method names in results:** `Greedy` = pack consecutive layers until the chip is full. `Layerwise` = one Conv/Linear layer per partition. `COMPASS` = the GA. Labels like `ResNet18-S-4` = network-chip-batch. Chips S/M/L per Table I.

## Plain-language glossary
- **PIM / IMC / CIM (processing-/in-memory computing):** doing the math inside the memory array that stores the data.
- **Crossbar array:** a grid of memory cells; applying input voltages on rows and reading column currents computes a matrix-vector product in one step.
- **CIM macro:** one crossbar plus its circuits (DAC/ADC etc.), the basic MVM block.
- **MVM / MVMUL:** matrix-vector multiplication.
- **PIM core:** a group of CIM macros with a vector unit, local memory and control.
- **VFU (vector functional unit):** digital unit for non-MVM work (activation, pooling, adds).
- **In-memory footprint:** how many weights the chip's crossbars can hold.
- **Weight replacement / reload:** overwriting crossbar contents with the next part of the network's weights.
- **Weight replication:** keeping several copies of a layer's weights so that slow layers run in parallel and the pipeline stays balanced.
- **Layer pipelining:** different layers run at the same time on different cores, passing data along.
- **Partition unit:** the smallest weight chunk COMPASS works with (a slice along the output dimension that fits one core).
- **Partition:** a contiguous run of partition units that is mapped on chip at one time.
- **Partition group:** a full list of partitions covering the whole model (one GA individual).
- **Validity map:** pre-computed table of which (start, end) unit pairs give a partition that fits.
- **Entry / exit node:** a layer in a partition that reads its input from DRAM / writes its output to DRAM.
- **Genetic algorithm (GA):** a search that keeps good candidates and makes new ones by changing (mutating) them.
- **Fitness:** the score the GA tries to improve (here throughput or power).
- **Mutation (merge/split/move/fixed-random):** the four ways COMPASS changes a partition group.
- **Batch size:** number of inputs processed before the weights are swapped; larger batches spread the weight-write cost.
- **EDP (energy-delay product):** energy × latency; lower is better.
- **DRAMsim3:** a cycle-accurate DRAM simulator used here for DRAM energy.
- **PIMCOMP / PUMA:** earlier crossbar PIM compilers that assume all weights fit on chip.
- **LPDDR3:** a low-power DRAM type used as the off-chip memory.
- **eNVM (ReRAM, MRAM):** non-volatile memories; writes are slow/costly and ReRAM cells wear out with writes (endurance).

## How it relates to our paper
- **Objective:** throughput or power (user picks the GA fitness, §III-C1). Results also report EDP.
- **Decision variables:** where to cut the network into partitions (start/end positions over output-dimension partition units). Inside each partition, core mapping and weight replication counts come from a modified PIMCOMP optimizer.
- **Method:** genetic algorithm over partition groups (population 100, 30 generations; merge/split/move/fixed-random mutations), with a pre-computed validity map. No ILP/MIP.
- **Hardware target:** crossbar CIM macros doing analog-style MVM (evaluated as 256×256 SRAM CIM, 16 nm, 4-bit, power from one ISSCC'21 prototype) plus LPDDR3 DRAM. The conclusion calls it "analog in-memory computing hardware". Not digital bit-serial PIM.
- **Data layout inside arrays:** not modelled. A crossbar is a weight-holding MVM unit; the only placement choices are which weight slices go to which core and how many copies.
- **Weight residency / reloads / partitioning (the core of the paper):** yes. The network is split into contiguous partitions that each fit on chip *after replication*. Partitions run one after another. Between partitions all crossbar weights are replaced from DRAM and activations go through DRAM. A layer can be split across partitions (units are output-dimension slices). Skip connections that cross a boundary give extra DRAM loads/stores. Weight-write cost is amortized by running a whole batch per partition (batch 1–16 evaluated).
- **Inter-layer pipelining / overlap:** yes, inside a partition (layer pipeline, balanced by replication). Partitions themselves run sequentially; early cores start their weight replacement early.
- **Compared against:** two simple partitioning baselines (greedy packing, one-layer-per-partition), all built on PIMCOMP. No comparison with other compilers or with ILP/MIP methods.

**Difference from our work (raw text for related work).** COMPASS (Park et al., DATE'25) partitions a CNN that exceeds the on-chip capacity of an analog crossbar CIM accelerator into contiguous groups of output-channel weight slices, uses a genetic algorithm to choose the cut points for throughput or power, and reloads the crossbar weights from DRAM between partitions, amortizing the reload over a batch. It treats each crossbar as a fixed matrix-vector unit and does not model how operands are laid out or scheduled inside an array. Our work targets digital PIM (MAGIC NOR in ReRAM and majority logic in DRAM), where the arithmetic itself is a netlist of row operations: we schedule that netlist into a limited number of rows with a MIP and choose per-layer tiling and in-array data layout with a GA to minimize energy; our layer groups with weight reloads address the same capacity problem but at the level of digital subarrays rather than analog crossbar cores. Note for the response letter: the shared name is a pure collision (different group, different hardware class); the rename to PIMWeave removes it.
