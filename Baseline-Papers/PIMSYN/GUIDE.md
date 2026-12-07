# GUIDE — PIMSYN

*Per-paper cheat sheet. The general rules for explaining are in the root `CLAUDE.md`.*

## Paper facts
- **PDF:** `PIMSYN/PIMSYN.pdf`
- **Title:** *PIMSYN: Synthesizing Processing-in-memory CNN Accelerators.*
- **Authors:** Wanqian Li, Xiaotian Sun, Xinyu Wang, Lei Wang, Yinhe Han, Xiaoming Chen (corresponding). Institute of Computing Technology, Chinese Academy of Sciences; University of Chinese Academy of Sciences. (Same institute as PIMCOMP, which COMPASS-R12 builds on; Xiaotian Sun is first author of PIMCOMP.)
- **Venue:** DATE '24 (Design, Automation and Test in Europe 2024), stated in the PDF's top line. [arXiv 2402.18114v1](https://arxiv.org/abs/2402.18114), 28 Feb 2024. Code: [github.com/lixixi-jook/PIMSYN-NN](https://github.com/lixixi-jook/PIMSYN-NN).
- **Text copy:** `PIMSYN/paper_text.txt` (PyMuPDF extraction). Superscripts are flattened: "up to 1027" in §III means **10²⁷**. Eq 1 loses its ceiling brackets; Eq 4–6 sub/superscripts land on separate lines. Algorithms 1–2 are readable but their titles come after the body. Check the PDF for any formula.
- **Page numbers:** 7 PDF pages, no printed page numbers. Body pp. 1–7, references p. 7.
- **Figures:** `PIMSYN/Figures/Figure_01.png` … `Figure_09.png` (each image includes its caption). Tables I–V and Algorithms 1–2 are not saved as images; use the text copy.

## The paper in plain words (cheat sheet)

**The problem.** ReRAM crossbar accelerators for CNNs (ISAAC, PipeLayer, PRIME, PUMA, AtomLayer) were designed by hand. Three things make them hard to design well (§I):
1. **Inter-layer pipelining with weight duplication.** All weights live on chip; layers run as a pipeline; slow layers get several copies of their weights (duplication). This blows up the design space.
2. **Communication bottleneck.** With more duplication, moving activations between macros becomes the limit.
3. **Power-hungry peripherals.** ADCs/DACs take over 60% of total power (citing ISAAC).

Earlier exploration tools only sweep a few parameters (crossbar size, cell bits) on a fixed architecture and dataflow.

**The key idea.** Treat accelerator design as **synthesis**: given a CNN (ONNX), a **total power budget**, and device parameters, automatically choose both the dataflow and the hardware so that power efficiency is maximal. Since power is fixed, maximizing power efficiency = maximizing throughput (§III).

**Analogy.** You have a fixed electricity budget for a factory. PIMSYN decides how much goes to machines (crossbars) vs. support staff (ADCs, ALUs), how many copies of each machine each assembly stage gets, how stages are grouped into workshops (macros), and how many helpers each workshop gets, then simulates the factory to see the output.

**Architecture template (§II-B, Fig 2).** Macro–PE–crossbar hierarchy. Macros on a NoC. Macro = scratchpad memory, PE array, ADC bank, ALUs, registers, control. PE = input registers, DACs, one crossbar, sample-and-hold, mux. Macros can be identical or specialized per layer.

**The flow (Fig 3, Algorithm 1):**
```
 User input: CNN (ONNX) + total power + device parameters
     |
 for RatioRram in [0.1, 0.4]        (share of power for ReRAM crossbars)
  for ResRram in {1,2,4}            (bits per cell)
   for XbSize in {128,256,512}      (crossbar size)
     #crossbar = TotalPower * RatioRram / CrossbarPower(XbSize, ResRram)
     |
   1) Weight duplication: SA-based filter keeps top 30 WtDup vectors
     for each WtDup candidate:
      for ResDAC in {1,2,4}
       2) Dataflow compilation -> IR-based DAG (inter-layer, inter-block,
          inter-bit pipelines)
       3) Macro partitioning: EA searches MacAlloc
          (macros per layer, which layers share macros)
       4) Components allocation: closed-form split of the remaining
          power (1 - RatioRram) over ADC/ALU/... per layer (Eq 5-6)
       evaluate (IR-based behaviour simulator) -> keep best
```

**Key ideas by section:**
- **§II-A, Fig 1, Eq 1:** A conv layer needs C_O columns and W_K·W_K·C_I rows. Crossbars per "crossbar set" = ⌈W_K·W_K·C_I / XbSize⌉ × ⌈C_O / XbSize⌉ × ⌈PrecWt / ResRram⌉. Duplicating weights WtDup times gives WtDup·C_O outputs per step; a layer takes ⌈W_O·H_O / WtDup⌉ steps. If input precision > DAC resolution, extra bit-level iterations.
- **§III, Table I:** Design variables: RatioRram (0.1–0.4), WtDup (per layer), XbSize, ResRram, ResDAC, MacAlloc (macros per layer), CompAlloc (count of each component per layer). Gibbon explores only XbSize/ResRram/ResDAC; NACIM also MacAlloc. Space up to 10²⁷ for VGG13.
- **§IV-A, Eq 2–4:** Weight duplication = maximize performance subject to Σ WtDup_i × set_i ≤ #crossbar. SA filter uses a cheap score: std. dev. of per-layer step counts (W_O·H_O / WtDup) + α × std. dev. of per-layer data access volume. It keeps the 30 best.
- **§IV-B, Fig 4, Table II:** Intermediate representations (IRs): computation (MVM, ADC, ALU), intra-macro communication (load, store), inter-macro communication (merge, transfer). Each computation IR is indexed by layer, computation block (cnt) and input bit. Dependencies: inter-layer (fine-grained: a layer starts when enough inputs exist), inter-block, inter-bit, inter-operation. Performance is estimated from DAG depth and IR latencies.
- **§IV-C, Fig 5, Alg 2:** Macro partitioning rules: a layer can use one or more macros; two layers can share macros; at most WtDup_i·W_K·W_K·C_I/XbSize macros per layer. Sharing lets two layers reuse ADCs at different times (inter-layer ADC reuse); far-apart layers lose little delay (Fig 5). EA gene = integer vector (i × 1000 + #macros, or j × 1000 + #macros if sharing with layer j); two mutations (number of macros, sharing).
- **§IV-D, Eq 5–6:** Component allocation: minimize the slowest step's delay under the peripheral power budget (1 − RatioRram) × TotalPower; the optimum balances all step delays, giving a closed form (Eq 6). The text also calls it a heuristic.
- **§V setup, Table III:** 16-bit CNNs (AlexNet, VGG13, VGG16, MSRA, ResNet18). eDRAM 64 KB, 256-bit bus, 20.7 mW; NoC flit 32, 8 ports, 42 mW; crossbar 128/256/512, 0.3–4.8 mW; cell 1/2/4 bits; DAC 1/2/4 bits, 4–30 µW; ADC 7–14 bits, 2–54 mW. Other parameters from ISAAC and MNSIM. ADC resolution set to the minimum that keeps accuracy (per ISAAC). Evaluated by a cycle-accurate IR-based behaviour-level simulator. Python; about **4 hours** per synthesis run.

**Results (§V, numbers from the paper):**
- **Peak power efficiency (Table IV):** PIMSYN **3.07 TOPS/W** vs. PipeLayer 0.14, ISAAC 0.63, PRIME 0.5 (projected to 16-bit), PUMA 0.84, AtomLayer 0.68. Improvement **3.65×–21.45×, 8.11× average**.
- **Effective power efficiency vs. ISAAC (Fig 6):** **1.4×–5.8×**, **3.9×** average over five CNNs. Reason given: ISAAC spends > 80% of power on peripherals.
- **Throughput vs. ISAAC (Fig 6):** **2.30×–6.45×**, **3.4×** average.
- **vs. Gibbon (Table V, CIFAR-10/100, Gibbon-trained models):** **56%** lower EDP on average. AlexNet EDP 0.024 vs. 0.38 ms·mJ; VGG16 7.94 vs. 17.22; ResNet18 3.76 vs. 4.75. (PIMSYN has higher energy than Gibbon on VGG16 and ResNet18 but much lower latency.)
- **SA weight duplication vs. W_O·H_O-proportional heuristic (Fig 7):** +**19%** power efficiency, +**27%** throughput. No duplication: "tens of times lower".
- **Specialized vs. identical macros (Fig 8):** +**13%** power efficiency, +**31%** throughput.
- **Inter-layer macro sharing (Fig 9):** +**8%** power efficiency, +**15%** throughput.

**Limitations / what's left out (be honest):**
- **Whole CNN must fit on chip.** All weights are stored in ReRAM; no weight reloads or off-chip weight traffic.
- **Simulation only**, with its own IR-based simulator and parameters from ISAAC/MNSIM. No silicon.
- **Comparisons against hand designs mix assumptions:** peak TOPS/W from each paper (PRIME projected to 16-bit); effective comparison only with ISAAC.
- **Heuristic search** (enumeration + SA filter + EA + closed-form allocation). No optimality claim; RatioRram range 0.1–0.4 is "from our prior knowledge".
- **CNNs only**, inference, 16-bit.
- **Synthesizes the hardware** for a given power budget; it is not a mapper for a fixed chip.

## Figure / table guide
Figure images: `Figures/Figure_NN.png`. Tables and algorithms: text copy only.

| Item | Where | What it shows |
|---|---|---|
| Fig 1 | §II-A, p.2 | Conv on crossbars: input (C_I, W_K), filter (C_O), output (H_O, W_O); a crossbar set of Xb tiles holds W_K·W_K·C_I × C_O weights; duplicated WtDup times = one computation block |
| Fig 2 | §II-B, p.2 | (a) Macros on a mesh NoC. (b) Macro: scratchpad, PE array, ADC bank, ALU units, registers, control. (c) PE: input register, DACs, crossbar, S&H, mux |
| Fig 3 | §III, p.3 | Synthesis stages (weight duplication → dataflow compilation → macro partitioning → components allocation → architecture implementation) with the DSE loop (traverse RatioRram/ResRram/XbSize, SA filter, traverse ResDAC, EA explorer, evaluated performance fed back) |
| Table I | §III, p.3 | Design variables, definitions, and whether Gibbon / NACIM explore them |
| Algorithm 1 | §III, p.3 | Nested DSE loops (RatioRram, ResRram, XbSize, top-30 WtDup, ResDAC, EA for MacAlloc/CompAlloc) |
| Fig 4 | §IV-B, p.4 | IR dependencies: inter-block and inter-bit pipelines (Load, MVM, ADC, ALU nodes); inter-layer pipeline where layer 2 (WtDup = 2) loads cnt = 3 once layer 1 (WtDup = 3) has stored cnt = 5 |
| Table II | §IV-B, p.5 | IR list: MVM, ADC, ALU; load, store; merge, transfer; with parameters (layer, cnt, bit, xb_num, vec_width, aluop, macro_num, src, dst) |
| Fig 5 | §IV-C, p.5 | Heat maps over layer pairs: (a) normalized extra delay from inter-layer ADC reuse; (b) normalized ADCs saved |
| Algorithm 2 | §IV-C, p.5 | EA macro-partitioning explorer: init population, select parents, mutate #macros, mutate sharing, evaluate, insert |
| Table III | §V, p.6 | Component parameters and powers (eDRAM, NoC, ReRAM crossbar, DAC, ADC) |
| Table IV | §V-A, p.6 | Peak TOPS/W: PIMSYN vs. PipeLayer, ISAAC, PRIME, PUMA, AtomLayer |
| Fig 6 | §V-A, p.6 | Effective power efficiency (TOPS/W) and throughput (TOPS/s) of ISAAC vs. PIMSYN for AlexNet, VGG13, VGG16, MSRA-1, ResNet18 |
| Table V | §V-B, p.6 | EDP, energy, latency of Gibbon vs. PIMSYN for AlexNet, VGG16, ResNet18 (CIFAR-10/CIFAR-100) |
| Fig 7 | §V-C1, p.6 | Power efficiency and throughput normalized to ISAAC: SA-based vs. heuristic vs. no duplication |
| Fig 8 | §V-C2, p.7 | Identical vs. specialized macros, normalized to ISAAC |
| Fig 9 | §V-C3, p.7 | With vs. without inter-layer macro reuse, normalized to ISAAC |

**Method names in results:** `SA-based` = PIMSYN's weight-duplication filter. `Heuristic` = W_O·H_O-proportional duplication used by ISAAC/PipeLayer. `No Duplication` = as in Gibbon/NACIM. `Identical/Specialized Macro` = same macro design for all layers vs. per-layer design. `With/Without Reuse` = inter-layer macro (ADC) sharing on/off. `MSRA-1` = the MSRA network [13].

## Plain-language glossary
- **PIM (processing-in-memory):** computing inside memory arrays.
- **ReRAM crossbar:** grid of resistive cells; weights stored as conductances; one analog MVM per step.
- **MVM:** matrix-vector multiplication.
- **DAC / ADC:** digital-to-analog (feeds inputs as voltages) / analog-to-digital (reads column currents) converters. ADCs dominate power.
- **S&H (sample and hold):** circuit that holds an analog value until the ADC reads it.
- **Macro / PE:** a macro is a group of PEs with shared memory, ADCs and ALUs; a PE wraps one crossbar.
- **NoC (network-on-chip):** the on-chip network between macros.
- **Crossbar set:** the crossbars needed to hold one copy of a layer's weights.
- **Weight duplication (WtDup):** extra copies of a layer's weights so it can compute more outputs per step.
- **Computation block:** one step of a layer using all its duplicated copies.
- **Inter-layer pipelining:** layers run at the same time on different hardware, each starting as soon as enough input is ready.
- **IR (intermediate representation):** PIMSYN's list of basic operations (MVM, ADC, ALU, load, store, merge, transfer).
- **DAG:** a graph of operations with arrows for dependencies and no cycles.
- **Synthesis:** automatically producing a hardware design from a high-level description.
- **Power efficiency (TOPS/W):** operations per second per watt.
- **SA (simulated annealing):** random search that sometimes accepts worse moves early to escape local optima.
- **EA (evolutionary algorithm):** population-based search with mutation and selection (like a GA).
- **DSE (design space exploration):** searching over design choices.
- **Peak vs. effective efficiency:** best-case number vs. what is achieved on a real network.
- **EDP (energy-delay product):** energy × latency; lower is better.
- **ISAAC, PipeLayer, PRIME, PUMA, AtomLayer:** hand-designed ReRAM CNN accelerators.
- **Gibbon, NACIM:** earlier tools that co-explore models and PIM architecture parameters.
- **MNSIM:** a PIM modelling tool used for some parameters.

## How it relates to our paper
- **Objective:** maximize power efficiency under a user-given total power budget (equivalently throughput).
- **Decision variables:** power split between crossbars and peripherals (RatioRram), crossbar size, ReRAM cell bits, DAC bits, per-layer weight duplication, macros per layer and macro sharing between layers, per-layer counts of ADCs/ALUs etc.
- **Method:** nested enumeration of device parameters + simulated-annealing filter for duplication + evolutionary algorithm for macro partitioning + closed-form component allocation; evaluated by an IR-based simulator. No ILP/MIP.
- **Hardware target:** analog ReRAM crossbar CNN accelerators (ISAAC-like), and it designs the hardware itself (architecture synthesis), not a mapping onto a fixed chip. Claims any crossbar PIM device works if its parameters are given.
- **Data layout inside arrays:** fixed rule only: a filter's weights go in one column across one or more crossbars (Eq 1). No choice of operand placement inside arrays.
- **Weight residency / reloads / partitioning:** whole CNN resident on chip; no reloads. "Macro partitioning" means splitting a layer's resources over macros, not splitting a network that does not fit.
- **Inter-layer pipelining / overlap:** yes, fine-grained inter-layer pipeline plus inter-block and inter-bit pipelines; layers far apart in the pipeline may share ADCs.
- **Compared against:** hand-designed ReRAM accelerators (ISAAC, PipeLayer, PRIME, PUMA, AtomLayer) and the exploration tool Gibbon; internal ablations (SA vs. heuristic duplication, specialized macros, macro sharing).

**Difference from our work (raw text for related work).** PIMSYN (Li et al., DATE'24) synthesizes analog ReRAM crossbar CNN accelerators under a power budget, jointly choosing device parameters, per-layer weight duplication, macro partitioning and peripheral allocation with simulated annealing and an evolutionary algorithm, assuming the whole network is resident and pipelined across layers. It designs the hardware rather than mapping onto a fixed one, and it does not model in-array data layout or digital in-memory logic. Our work targets fixed digital PIM substrates (MAGIC NOR ReRAM crossbars and SIM-DRAM), where we schedule the arithmetic netlist into the available rows with a MIP and choose per-layer tiling and data layout with a GA to minimize energy, including weight reloads when the network does not fit.
