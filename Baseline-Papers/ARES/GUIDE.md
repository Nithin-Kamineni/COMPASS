# GUIDE — ARES

## Paper facts
- **Title:** *ARES: A Mapping Framework of DNNs towards Diverse PIMs with General Abstractions*
- **Authors:** Xiuping Cui, Size Zheng, Tianyu Jia, Le Ye, Yun Liang (Peking University; Beijing Advanced Innovation Center for Integrated Circuits)
- **Venue:** ICCAD 2023 (IEEE/ACM International Conference on Computer-Aided Design)
- **DOI:** [10.1109/ICCAD57390.2023.10323777](https://doi.org/10.1109/ICCAD57390.2023.10323777)
- **Code:** none given in the paper
- **Files:** `ARES.pdf` (IEEE version, 9 pages; copy from the second author's site, sizezheng.github.io), `paper_text.txt`, `Figures/Figure_01.png` … `Figure_06.png`
- **Text copy:** matrices in the memory-abstraction examples (§IV-C), the arrows in Eqs. 3–5 and Tables I–IV are scrambled. Read them from the PDF (pp. 4–7).
- **COMPASS bib key:** in `ESO/Overleaf/references.bib` (line 3451) the key **`pimdl` points to ARES**, not to PIM-DL. COMPASS `main.tex` L751 ("Search-Based Mapping~\cite{pimdl}") therefore cites ARES. `REVIEWER_RESPONSE_PLAN.md` (R1.5) and `REVISION_CHANGES_PLAN.md` (A2) plan to rename it to `ares2023`.
- **Links to other baselines:** OptiPIM's search-based baseline cites "[7, 65]" = ARES and PIM-DL (PACT 2021) (OptiPIM §6.4.2). OptiPIM's related work says both "explore the design space based on genetic algorithm and (guided) exhaustive search". ARES itself cites the PACT 2021 PIM-DL as its ref [15].

## The paper in plain words

**The problem.** PIM hardware comes in very different kinds: bit-wise logic in memory arrays, analog matrix-vector crossbars, and small compute units near memory. Each existing DNN mapper is written for one kind, with fixed templates, so it can't be reused and it misses better mappings.

**The method.** Describe every PIM with two general abstractions:
1. **Compute abstraction:** a *tensorized compute function*, i.e. what one hardware primitive computes, written as a small tensor operation.
2. **Memory abstraction:** *data layout constraints*, i.e. where each bit of each operand must sit in the memory array (for example, all bits of a value in one column for bit-serial logic PIM).

From the user's operator description and hardware description, ARES builds a mapping space and searches it with a genetic algorithm (Fig. 2, §V):
- **tensor mapping:** which software tensor becomes which hardware operand;
- **binding space:** which loop dimensions may go to which hardware compute dimension;
- **binding and address mapping:** pick one binding and its loop sizes under the array-size limits;
- **dataflow scheduling:** resource allocation, computation order, data transfer.

**Hardware targeted.** Three PIM classes (Fig. 1). The four evaluated platforms are modelled on real designs (§VI-A):
- Logic-based PUM: logic-DRAM ("Ambit-like", built on DDR4; the introduction lists SIMDRAM as the source design) and logic-SRAM (Neural Cache-like, on the last-level cache of an Intel Xeon E5-2697 v3).
- MVM-based PUM: ReRAM crossbars (PUMA-like).
- Processing-near-memory: PIM-HBM-like (the ISCA 2021 Samsung paper, ARES ref [7]), with compute on 4 of the HBM2 dies.

**Main results.** Baselines are fixed templates: Neural Cache's template for logic PIM, PUMA's channel-wise binding for ReRAM, and a fixed binding for near-memory (§VI-A). (The introduction instead names the baselines as "[15], [1], [7]", i.e. PIM-DL PACT 2021, PUMA and PIM-HBM.) Workloads: ResNet50, ResNeXt-50, MobileNet, BERT, GoogleNet, DenseNet, plus 11 conv2d layers from ResNet18 (Table IV) and two GEMMs. All 8-bit.

| Platform | Single-operator gain (average) | Full-network gain |
|---|---|---|
| logic-SRAM / logic-DRAM | 20.13% / 27.98% | up to 21% / 26% |
| MVM-ReRAM | 69.2% | up to 52% |
| Near-memory (PNM) | 11.98% | 11.01% average |

Headline (abstract): up to 70% faster for single operators and up to 50% faster for whole networks. §VI-B also mentions a "vgg net" (21% on logic-SRAM), which is not in the workload list or in Fig. 6.

## Facts the baselines need
ARES matters to COMPASS in three ways. (1) It is the paper behind the bib key `pimdl`. (2) Its search is a genetic algorithm over loop binding and tile sizes. (3) Its tables give hardware settings for a near-HBM PIM and a DDR4 logic-DRAM.

### A. Mapping formulation (§V-A, §V-B)
- An operator is `({T_i}, {L_i}, {A_i})`: tensors, loops, and access matrices. One PIM unit's primitive is `({O_i}, {D_i}, {I_i}, {M_i})`: operands, compute dimensions, data indices, and memory mapping matrices.
- **Binding** (Eq. 3) has three parts: operand binding `T_i → O_j`, dimension binding `L_i → D_j`, and binding size `L_i → S_i`.
- **Scheduling** (Eq. 4): every loop gets a spatial position and a start time, `L_i → (p_i, time_i)`.
- Hardware dimensions are **parallel** (different outputs) or **reduction** (same output).
- **Reuse rule** (Eq. 5): tensor `T_i` is reused along loop `L_j` iff column `j` of its access matrix is all zeros (`Σ_k |A_k,j| = 0`). A binding is wrong if a hardware operand is reused along a hardware dimension but the software tensor is not reused along the loop bound to it.
- Each loop maps to **at most one** hardware dimension (§V-B).
- **Size limits** (MVM example, array size `(X, Y)`, `B` cells per element, input feature map in the crossbar): `S_C · S_R · S_S ≤ X` and `S_N · S_H · S_W · B ≤ Y`.
- Feasible conv2d bindings on MVM PIM: weights in crossbar → `{L_C, L_R, L_S} → D_K`, `{L_K} → D_M`. Input feature map in crossbar → `{L_C, L_R, L_S} → D_K`, `{L_N, L_H, L_W} → D_M`.
- **Scheduling space** (§V-B2): tiling, reordering and parallelization for each buffer level, and mapping some loops to spatial units when there are many compute modules.
- For full networks on ReRAM, ARES uses layer pipelining and splits the crossbars among layers (§VI-C2).

### B. Hardware abstractions (§IV)
- **Compute abstraction** (Eq. 1): `Dst[i] = F(Src_0[j_0], …, Src_k-1[j_k-1])`. `F` is the arithmetic type (e.g., multiply-add). The range of the compute dimensions `D` depends on array size and bit-parallel vs bit-serial execution.
- **Memory abstraction** (Eq. 2): `addr = A · [j, b]^T + offset`, for every bit `b` of an element (`0 ≤ b < B`). `A` maps each bit to a memory location. `offset` is constant within one compute instance.
- **MVM PUM example** (§IV-C1): `Dst[m] = MAC(Src1[m, k], Src2[k])`. Reduction dim `k` → array rows; parallel dim `m` → array columns; each element takes `B` adjacent cells.
- **Logic PUM example** (§IV-C2): `Dst[m] = MAC(Src1[m, k1, k2], Src2[m, k1, k2])`. `m` and `k2` go to array columns, `k1` to array rows; all bits of one element sit in one column (bit-serial). Reducing `k2` groups needs `log2(k2)` reduction steps. A symbolic `x` in the matrix means `k1` data need not be contiguous.
- No compute or memory abstraction is written out for the near-memory (PIM-HBM) platform.

### C. Search algorithm: genetic algorithm (§V-C)
- **Genome:** one mapping. **Genes:** loop binding, and the sizes of loops mapped to spatial and temporal dimensions.
- **Crossover:** between two parents; swaps tile-size values.
- **Mutation:** inside one genome; changes tile size, loop order and parallel dimensions.
- **Fitness:** execution time on the hardware simulator (cycle-accurate simulators the authors built, §VI-A).
- **Objective:** latency only. No energy is modelled or reported.

### D. Baseline templates used by ARES (§VI-A)
- **Logic PIM (Neural Cache template):** kernel height `R` and width `S` on one bitline; input channels `C` over several wordlines; `C` bitlines handle a few points of one output-channel (`K`) feature map.
- **MVM PIM (PUMA channel-wise binding):** input channels → crossbar rows, output channels → crossbar columns (weight-stationary).
- **Near-memory (fixed binding):** conv2d maps the output-channel dimension `K` to the hardware primitive. GEMM `C[M,N] = A[M,K] · B[K,N]` maps `M` or `N` to the hardware primitive. This is ARES's version of an HBM-PIM-style rule. It agrees with OptiPIM's Heur, which also spreads filters (`K`) over the SIMD units.
- Why ARES beats it on near-memory (§VI-D1): the baseline ignores data reuse between compute instances, so a PIM unit holds less data and must fetch from other memory more often.

### E. Hardware parameters (Tables I–III, §II-A)
**Logic-DRAM system (Table I):**
- Host: 14 cores / 28 threads, 2.6 GHz; L1/L2/L3 = 32 KB / 256 KB / 35 MB.
- L3 cache: 14 slices, 20 ways, 4 banks, 4 arrays; array 256 × 256.
- Memory controller: 8 KB row size, FR-FCFS scheduling.
- Main memory: DDR4-2400, 4 channels, 4 ranks, 16 banks.
- Timing (cycles): tRCD = 17, tCL = 17, tRP = 17, tRC = 56, tCCD_S = 4, tCCD_L = 6, tRRD_S = 4, tRRD_L = 6, tFAW = 26, tBL = 4.
- Assumption (§II-A): data transfer across bitlines (for reductions) is feasible in DRAM, using the DRISA design or extra circuits beside the sense amplifiers.

**ReRAM (Table II, from PUMA):** 1 node – 4 × 4 tiles – 8 cores per tile – 2 crossbars per core; crossbar 128 × 128; core register 1 KB, bus; tile shared memory 64 KB, mesh.

**Near-DRAM (Table III, "from [7]"):**
- Main memory: HBM2, 8 GB, 32 pseudo-channels, 8 memory dies (4 with PUs). Compute is "on bank-level on 4 memory dies" (§VI-A).
- NDP unit: 32 adders, 32 multipliers, 300 MHz; registers GRF × 32, each 32 × 8 b.
- These differ from the Samsung paper in `HBM-PIM/`: that paper has 16 FP16 multipliers + 16 adders per unit, GRF 16 × 256 b, 16 pseudo-channels and 6 GB per device. ARES runs 8-bit data, so 32 lanes × 8 b = 256 b (derived).

**Precision:** 8-bit weights and inputs for all runs (§VI-A).

**Single-operator shapes (Table IV, ResNet18, batch N = 4):** C0 (K64, 112×112, C3, 7×7, s2); C1 (64, 56×56, 64, 3×3, s1); C2 (64, 56×56, 64, 1×1, s1); C3 (128, 28×28, 64, 3×3, s2); C4 (128, 28×28, 128, 1×1, s1); C5 (128, 28×28, 128, 3×3, s1); C6 (256, 14×14, 128, 3×3, s2); C7 (256, 14×14, 256, 1×1, s1); C8 (256, 14×14, 256, 3×3, s1); C9 (512, 7×7, 256, 3×3, s2); C10 (512, 7×7, 512, 3×3, s1). GEMMs `[M, K, N]`: G1 = [1024, 1024, 1024], G2 = [2048, 2048, 2048]. (H, W in Table IV are output sizes per the Fig. 3 legend.)

### F. Not stated in the paper
- GA settings: population size, number of generations, crossover and mutation rates, selection method, initialization, stopping rule, search time.
- The simulators: cycle model, what latency each primitive has, how data transfer is costed. They are not released.
- Any energy or power number, for any platform.
- Near-DRAM details: PUs per bank or per pseudo-channel, banks per pseudo-channel, row size, HBM2 timing, bandwidth, number format (only "8-bit" overall).
- The compute and memory abstraction written for the near-memory platform.
- ReRAM device numbers: ADC/DAC precision, cell bits, read/write latency and energy.
- Logic-SRAM parameters beyond "from Neural Cache".
- Per-operator absolute run times (Figs. 5–6 show only normalized performance).

## Figure list
| Fig | Shows |
|---|---|
| 1 | PIM hardware overview: (a) generic PIM unit, (b) logic PUM, (c) MVM PUM, (d) PNM with SIMD FPU / reduction |
| 2 | ARES working flow: user operator description + hardware abstraction → tensor mapping → binding space → binding & address mapping → dataflow scheduling |
| 3 | Conv2D workload (7 loops) and an MVM-based PIM architecture (crossbars, DACs/ADCs, data buffers, off-chip DRAM) |
| 4 | Two example bindings of conv2d onto MVM PIM: one wrong (`L_H → D_M`), one correct (`L_K → D_M`) |
| 5 | Single-operator performance (normalized) on in-DRAM, in-SRAM, in-ReRAM and near-DRAM for C1–C10, G1, G2 |
| 6 | End-to-end network performance vs baseline on the four platforms |
