# GUIDE — MIREDO

*Per-paper cheat sheet. The general rules for explaining are in the root `CLAUDE.md`.*

## Paper facts
- **PDF:** `MIREDO/MIREDO.pdf`
- **Title:** *MIREDO: MIP-Driven Resource-Efficient Dataflow Optimization for Computing-in-Memory Accelerator.*
- **Authors:** Xiaolin He, Cenlin Duan, Yingjie Qi, Xiao Ma, Jianlei Yang (corresponding). Beihang University (School of Computer Science and Engineering; School of Integrated Circuit Science and Engineering; Qingdao Research Institute).
- **Venue:** ASP-DAC '26 (Asia and South Pacific Design Automation Conference 2026). The arXiv copy has no venue line: [arXiv 2510.26463v1](https://arxiv.org/abs/2510.26463), 30 Oct 2025. No code link in the paper.
- **Text copy:** `MIREDO/paper_text.txt` (PyMuPDF extraction). Equations 2–14 are badly split: superscripts and subscripts land on separate lines (e.g. `XL` / `d,f,i` = X^L_{d,f,i}), ∑ and ⋁ signs sit alone. Algorithm 1 has one token per line. Table I's ✓/– marks survive. Check the PDF for any formula.
- **Page numbers:** 7 PDF pages, no printed page numbers. Body pp. 1–6, references p. 7.
- **Figures:** `MIREDO/Figures/Figure_01.png` … `Figure_05.png` (each image includes its caption). Tables I–IV and Algorithm 1 are not saved as images; use the text copy.

## The paper in plain words (cheat sheet)

**The problem.** A computing-in-memory (CIM) accelerator stores weights in SRAM arrays and does matrix-vector multiplies there. To run a DNN layer you still have to choose a **dataflow**: how to split each loop into tiles, which loops run in parallel across arrays, which buffer holds which tile, and in what order. One layer can have up to 13 million options (§I, citing NeuroSpector). Simple fixed choices (weight-stationary) or heuristic search leave a gap between the macro's peak speed and what the whole system gets.

**Why existing tools fall short (§II-B, Table I).**
- Tools for normal accelerators (NeuroSpector, CoSA) optimize the system but do not model CIM.
- SPCIM is CIM-aware but tied to one hardware topology.
- ZigZag-IMC and CiMLoop model CIM well but search with random or heuristic methods.
- Most latency models assume double-buffering hides all transfers. Real CIM systems stall (❶ oversimplified modelling, ❷ inefficient search).

**Three kinds of stalls the paper models (§III, Fig 2):**
1. **Mode-switch stall (Fig 2a).** A CIM macro is either in *memory mode* (weights being written) or *compute mode*. They share circuits, so it cannot compute while weights are reloaded.
2. **Throughput mismatch (Fig 2b).** Even with double buffers, a fast upstream transfer fills both buffers and then idles, waiting for the slow downstream stage.
3. **Operand synchronization (Fig 2c).** With a single output register, partial-sum load/store cannot overlap compute; any late operand stalls everything.

**The key idea.** Write the whole per-layer dataflow choice as one **mixed-integer program (MIP)** with an analytical latency model that includes these stalls, and solve it with Gurobi.

**The flow (Fig 3):**
```
 DNN model (ONNX)            Architecture description
   workloads                  hardware config + mapping specs
       |                              |
 Dimensional factorization     Architecture abstraction
 (Flexible Factorization,      (memory levels, which dims may
  Alg. 1: merge prime factors   unroll on which axis, BW, capacity)
  to shrink the factor list)          |
       \______________________________/
                     |
              MIP formulation
     constants + binary variables + constraints
     cost = latency model (with stalls) - data-locality reward
                     |
              Gurobi solve (<= 5 min per conv layer)
                     |
       Optimal dataflow = spatial mapping + temporal mapping
```

**Hardware abstraction (§III-A, Fig 1).**
```
Accelerator: off-chip memory -> global buffer -> distribution network
             -> N CIM cores ; SIMD unit for activation/pooling/psum add
Core:        IBUF -> preprocessing unit (bit-serial input) -> CIM macros
             -> accumulator -> OBUF ; buffers can be bypassed or
             double-buffered (double = half the capacity)
Macro:       SRAM array + decoder + digital logic  (digital CIM)
         or  SRAM array + DACs + ADCs               (analog CIM)
```

**Key ideas by section:**
- **§IV-B Constants:** memory mapping matrix C^M (which buffer may hold which operand), unroll matrix C^X (which tensor dimension may be unrolled on which hardware axis, e.g. wordlines only along output channels), bus widths BW, capacities CA.
- **§IV-B Flexible Factorization (Alg. 1):** start from prime factors of each loop bound; greedily merge the pair that loses the least "FlexScore" (a weighted count of ways to split the factors into 1, 2 or 3 groups). Stop at k_min factors or when the loss exceeds threshold α. Goal: fewer factors → smaller MIP.
- **§IV-C Variables (Table II):** X^L (factor → temporal loop slot), X^U (factor → spatial unroll axis), X^M (factor → memory level, per operand; allows uneven mapping), X^Z (memory level ↔ loop), ψ^L (active loop slots), ψ^U (level used or bypassed), X^N (transfer path, no illegal bypass), one-hot V^S / V^T (pick a pre-enumerated tile size), ψ^DM (single vs. double buffer per level and operand). Each factor is placed exactly once (Eq 2).
- **§IV-C Linearization:** tile sizes are products of factors, which is non-linear. Bounds are written as sums of logs (Eq 6, 10), and the actual data size is picked from a pre-enumerated list with a one-hot vector (Eq 7–8), an idea credited to Russo et al. [23]. Capacity: Σ (1 + ψ^DM)·Size ≤ CA (Eq 9).
- **§IV-D Latency model (Table III):** recursive per loop level. Transfer time T = size ÷ bandwidth (Eq 11). Single buffer → transfer and processing add up; double buffer → max of the two. Separate formulas for input/weight vs. output. Data-stationary operands pay no transfer. Innermost MVM latency L_MVM is a constant from precision and macro design.
- **§IV-D Objective (Eq 14):** minimize µ1·(total latency) − µ2·Σ (memory-level index × data size). The second term rewards keeping data close to the macros. Energy is not in the objective.
- **§V-A Setup:** custom simulator of the §III architecture. Memory latency and power from "PCACTI [26]" (reference [26] is FinCACTI). Other logic from ZigZag-IMC [13]. Gurobi, 2 GHz Intel Xeon Gold 6330, 5-minute cap per layer. ResNet-18 on ImageNet, INT8. Baselines: (1) heuristic search inspired by ZigZag (it supports uneven mappings); (2) weight-stationary (WS), made by adding constraints to MIREDO's own MIP.
- **Table IV:** CIM macro 128 × 32; local buffer 256 KB, 128-bit bus; 8 cores; global buffer 8 KB, 256-bit bus; off-chip bus 64-bit.

**Results (§V, numbers from the paper):**
- **Model accuracy (Fig 4a):** analytical latency vs. detailed simulation, **95.5%** average accuracy over ResNet-18 conv layers.
- **Per-layer latency (Fig 4c):** ZigZag-heuristic and WS have similar overall latency but vary by layer; MIREDO is faster on most layers. Overall bar is about 1.3× over ZigZag (read off the figure; no number in the text).
- **Utilization vs. EDP (Fig 4b, one layer):** WS reaches ~100% spatial utilization but only a small EDP gain; MIREDO has lower spatial utilization but the lowest normalized EDP (~0.75, read off the figure).
- **Across models (Fig 5a):** **1.6× to 3.2×** EDP reduction vs. the ZigZag-based heuristic (AlexNet, VGG19BN, ResNet-18, ResNet-50, Inception; VGG19BN is the 3.2× bar).
- **Across hardware (Fig 5b–d):** EDP gains for macro sizes 64_16 / 64_32 / 128_32, 4 / 8 / 16 cores, and buffer capacity 2 / 4 / 8 KB. Gains are roughly 1.1–2.2× (read off the bars).
- **Headline:** abstract says "up to 3.2× improvement"; §I and §VI say EDP. It is the Fig 5a maximum.

**Limitations / what's left out (be honest):**
- **Per layer only.** Each conv layer is solved on its own. No inter-layer pipelining or cross-layer weight residency.
- **Convolution layers only** are extracted (§V-A). No transformers.
- **Objective is latency + locality**, but results are reported as **EDP**. Energy is not optimized directly.
- **One baseline family:** a ZigZag-inspired heuristic and a WS variant of their own MIP. No comparison with CoSA, CiMLoop or other MIP/ILP mappers.
- **Simulator is in-house**; accuracy is checked against their own "detailed hardware simulation".
- **Solve time capped at 5 min**, so "optimal" means the best found within the cap unless Gurobi proves optimality (not reported).
- **Small paper (ASP-DAC, 6 pages):** many result numbers must be read off bars.

## Figure / table guide
Figure images: `Figures/Figure_NN.png`. Tables and Algorithm 1: text copy only.

| Item | Where | What it shows |
|---|---|---|
| Table I | §II-B, p.2 | Which works do system optimization / CIM modelling / CIM-aware optimization: NeuroSpector/CoSA (✓ – –), SPCIM (– ✓ ✓), ZigZag-IMC/CiMLoop (✓ ✓ –), MIREDO (✓ ✓ ✓) |
| Fig 1 | §III-A, p.2 | (a) Accelerator: off-chip memory, global buffer, distribution network, cores, arbiter, SIMD. (b) Core: IBUF, preprocessing unit, CIM macros, accumulator, OBUF, controller. (c) Macro: digital (decoder + SRAM array + digital logic) or analog (DACs + SRAM array + ADCs) |
| Fig 2 | §III-A/B, p.3 | Timelines (blue/purple/green = transfer, beige = compute, hatched = idle): (a) mode switch CIM↔Mem stalls the macro; (b) GBuf→IBuf fills IBuf1/IBuf2 then waits (pipeline stall); (c) Psum load/store through single-buffered OReg blocks compute |
| Fig 3 | §IV-A, p.3 | Framework: user input (DNN workloads, hardware configs, mapping specs) → dimensional factorization + architecture abstraction → MIP (constants, variables, constraints, cost function with latency model) → problem solving → dataflow (spatial + temporal mapping) |
| Table II | §IV-B, p.4 | Notation: indices d, f, i, m, u, λ; constants F, C, H/Y, µ; variables X, V, ψ, T, P, L |
| Algorithm 1 | §IV-B, p.4 | Flexible Factorization and FlexScore |
| Table III | §IV-D, p.5 | Latency expression per buffering strategy (single/double/no transfer) and operand (I/W vs. O) |
| Table IV | §V-A, p.6 | Hardware: macro 128×32, local buffer 256 KB/128 bit, 8 cores, global buffer 8 KB/256 bit, off-chip 64 bit |
| Fig 4 | §V-B, p.6 | (a) Per-layer latency (KCycles), simulation vs. analytical, with accuracy line (~90–100%) for ResNet-18 layers 0–10. (b) Temporal/spatial utilization (%) and normalized EDP for ZigZag, WS, MIREDO. (c) Per-layer and overall speedup normalized to ZigZag |
| Fig 5 | §V-C, p.6 | EDP improvement, ZigZag = 1: (a) AlexNet, VGG19BN, ResNet-18, ResNet-50, Inception; (b) macro config 64_16/64_32/128_32; (c) 4/8/16 cores; (d) buffer capacity 2/4/8 KB |

**Method names in results:** `ZigZag` = heuristic search inspired by ZigZag(-IMC), normalized to 1. `WS` = weight-stationary dataflow made by constraining MIREDO's MIP. `MIREDO` = full MIP. Macro config `64_16` etc. = array rows × columns (text gives 128 × 32 as the default).

## Plain-language glossary
- **CIM (computing-in-memory):** doing matrix-vector math inside the memory array that holds the weights.
- **SRAM CIM macro:** an SRAM array with extra circuits that computes MVMs; analog (DAC/ADC) or digital (adder logic).
- **Dataflow / mapping:** the plan of how a layer's loops are split, parallelized, ordered and buffered.
- **Loop tiling / tiling factor:** cutting a loop into smaller chunks; a factor is one chunk size.
- **Spatial vs. temporal mapping:** loops spread across hardware at once vs. done one after another.
- **Loop permutation:** the order of the loops.
- **Uneven mapping:** each operand (input, weight, output) may use different loop blocks at each memory level.
- **Weight-stationary (WS):** keep weights fixed in the array and stream inputs past them.
- **Memory mode / compute mode:** a CIM macro is either being written (weights loaded) or computing; not both at once.
- **Weight reloading:** writing a new weight tile into the macro, which stalls computation.
- **Single / double buffering:** one buffer (more capacity, transfer and compute take turns) vs. two halves (overlap transfer and compute, half the capacity).
- **Bypass:** skipping a buffer level for an operand.
- **Partial sum (psum):** an unfinished output that still needs more additions.
- **Bit-serial input:** feeding input bits one at a time; a preprocessing unit prepares them.
- **MIP (mixed-integer programming):** optimization with whole-number (often yes/no) unknowns, linear rules and a cost; solvers like Gurobi can prove optimality.
- **One-hot vector:** yes/no variables where exactly one is yes; used to pick one tile size from a pre-made list.
- **Log-domain linearization:** turning a product of factors into a sum of logarithms so the MIP stays linear.
- **Flexible Factorization / FlexScore:** MIREDO's greedy step that merges prime factors to keep the MIP small while keeping many ways to split loops.
- **EDP (energy-delay product):** energy × latency; lower is better.
- **ZigZag / ZigZag-IMC, CiMLoop:** existing modelling and mapping-search tools for (CIM) accelerators.
- **CoSA, NeuroSpector:** MIP-based scheduler / analysis framework for normal (non-CIM) accelerators.
- **CACTI (FinCACTI/PCACTI):** tools that estimate memory latency and power.
- **ONNX:** a common file format for neural-network models.

## How it relates to our paper
- **Objective:** minimize per-layer latency (with stall-aware model) minus a data-locality reward (Eq 14). Results reported as EDP. No energy term in the objective.
- **Decision variables:** for each tiling factor, temporal loop slot or spatial unroll axis; per-operand memory level (uneven mapping); buffer bypass and transfer path; single vs. double buffering per level; tile sizes via one-hot selection.
- **Method:** one MIP per conv layer solved by Gurobi (5-min cap), after a greedy factor-merging step (Alg. 1).
- **Hardware target:** multi-core SRAM CIM accelerator (macros may be analog with DAC/ADC or digital); default macro 128 × 32, 8 cores. Not digital bit-serial logic PIM.
- **Data layout inside arrays:** not at row/column level. It models which tensor dimension may be unrolled along wordlines/bitlines (C^X) and which buffer level holds which tile, but not where each bit sits in an array.
- **Weight residency / reloads / partitioning:** within one layer, yes: weight tiles are reloaded into macros and the mode-switch stall (no compute during weight writes) is part of the latency model. No whole-network partitioning or cross-layer weight residency.
- **Inter-layer pipelining / overlap:** no. Layers are optimized independently; overlap is only between transfer and compute inside a layer (double buffering).
- **Compared against:** a ZigZag-inspired heuristic search and a weight-stationary dataflow (their own MIP with extra constraints). AlexNet, VGG19BN, ResNet-18/50, Inception; INT8.

**Difference from our work (raw text for related work).** MIREDO (He et al., ASP-DAC'26) formulates the per-layer dataflow of an SRAM CIM accelerator (tiling, spatial unrolling, buffer assignment, single/double buffering) as a MIP whose latency model includes weight-reload mode-switch stalls and buffer throughput mismatch, and reports EDP gains over a ZigZag-style heuristic. It treats the macro as a fixed MVM engine and works at the buffer/loop level of one layer at a time. Our MIP works one level lower, scheduling the gate-level netlist of in-memory arithmetic (MAGIC NOR / majority) into the limited rows of a digital PIM subarray, while the layer-level tiling and in-array data layout are chosen by a GA with an energy objective.
