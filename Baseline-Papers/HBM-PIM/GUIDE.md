# GUIDE — Samsung HBM-PIM (PIM-HBM)

*Per-paper cheat sheet. The general rules for explaining are in the root `CLAUDE.md`.*

## Paper facts
- **PDF:** `HBM-PIM/Hardware_Architecture_and_Software_Stack_for_PIM_Based_on_Commercial_DRAM_Technology__Industrial_Product.pdf` .
- **Title:** *Hardware Architecture and Software Stack for PIM Based on Commercial DRAM Technology* (Industrial Product).
- **Authors:** Sukhan Lee and Shin-haeng Kang (equal contribution), Jaehoon Lee, Hyeonsu Kim, Eojin Lee, Seungwoo Seo, Hosang Yoon, Seungwon Lee, Kyounghwan Lim, Hyunsung Shin, Jinhyun Kim, Seongil O, Anand Iyer, David Wang, Kyomin Sohn, Nam Sung Kim (corresponding). All Samsung Electronics: Memory Business Division, Samsung Advanced Institute of Technology (SAIT), Device Solutions America.
- **Venue:** ISCA 2021 (48th International Symposium on Computer Architecture), **Industry Track**. DOI [10.1109/ISCA52012.2021.00013](https://doi.org/10.1109/ISCA52012.2021.00013).
- **Text copy:** `HBM-PIM/paper_text.txt` (from `pdftotext`, no `-layout`). What gets garbled:
  - `×` and `°` become `�`, and **range dashes vanish**: "1.411.2×" means 1.4–11.2×, "250MHz300MHz" means 250–300 MHz, "11.2GHz" means 1–1.2 GHz, "1TB/s1.229TB/s" means 1–1.229 TB/s.
  - Figure labels are dumped as loose word lists (e.g., Fig 5's instruction lists, Fig 10's axis numbers). Use the figure images.
  - Tables I, II, IV, V and VI come out readable but with columns scrambled; Table III (bit-level instruction format) is not usable. The key table values are copied below.
- **Page numbers:** printed pages 43–56 (references from p. 55). PDF page 1 = printed page 43 (PDF page N = printed 42 + N).
- **Figures:** `HBM-PIM/Figures/Figure_01.png` … `Figure_15.png` (each image includes its caption). Note that Fig 1 sits *below* Fig 2 on the same page (p. 45). Tables are not saved as images.
- **Outside background (not in the paper):** Samsung markets this product as **HBM-PIM** ("Aquabolt-XL"); its ISSCC 2021 chip paper calls the DRAM **FIMDRAM** (the name used in the CINM paper). This paper calls it **PIM-HBM**.

## The paper in plain words (cheat sheet)

**The problem.** AI models such as speech recognition and translation spend most of their time in "memory-bound" steps: they read huge amounts of data and do only a little math per byte (e.g., matrix × vector). Even fast stacked memory (HBM) can't feed the processor quickly enough, and adding more HBM is limited by package size, pins, power and heat. Moving data from DRAM to the processor also costs about 100× the energy of a floating-point operation. Many processing-in-memory (PIM) designs had been proposed, but **no memory maker had built one**, because they needed changes to the host processor, its memory controller, or the application code, which a memory company can't control.

**The key idea.** Put a small compute unit inside each DRAM chip, next to the banks, and **control it with ordinary DRAM commands**, so that:
1. The DRAM cell arrays and banks stay unchanged (cheap to make).
2. The host processor, its memory controller and the JEDEC DRAM standard stay unchanged. A normal "read" command to a special address range *also* means "run the next PIM instruction".
3. Existing TensorFlow apps run unchanged through a new software stack.

Then they really built it: 20 nm DRAM, an HBM2-compatible stack, packaged next to an unmodified commercial processor (the paper only says "an unmodified high-end processor with 60 compute units, each at 1.725 GHz". Outside knowledge: those numbers match an AMD Instinct MI50-class GPU, but the paper doesn't name it).

**Picture it like this:** a warehouse (DRAM) with many aisles (banks). Normally a forklift brings every box to the front door (I/O), where the single office worker (processor) opens it. PIM-HBM puts a calculator desk between each *pair* of aisles. When the office shouts one order ("read row 5, column 3"), **every desk in the building** does the same calculation on its own boxes at the same time. Nothing leaves the aisles, so the narrow front door is no longer the bottleneck. Where the analogy breaks: the desks can't think for themselves. They only run a tiny pre-loaded list of ≤32 steps, one step per order the office sends.

| | Normal HBM2 | PIM-HBM |
|---|---|---|
| Who does the math | Processor | 16-lane FP16 units inside the DRAM (one per 2 banks) |
| Banks working per command | 1 (single-bank mode) | All banks in lock-step (all-bank modes) |
| Bandwidth available for compute (per device) | 256–307 GB/s (I/O) | 1–1.229 TB/s (on-chip) |
| Capacity per stack | 8 GB (outside knowledge: normal 8-high HBM2) | **6 GB** (half the sub-arrays removed on PIM dies to make room) |
| Host changes needed | — | None in hardware; a driver, runtime and BLAS library in software |
| Number format | — | FP16 only |

**How a PIM operation flows (Figs 1, 3, 4, 8):**
```
 TensorFlow app (unchanged)
        |
        v
 PIM software stack: preprocessor finds PIM-friendly ops -> PIM BLAS -> PIM runtime -> PIM driver
        |
        v
 host GPU threads issue plain loads/stores (uncached, ordered with barriers)
        |
        v
 memory controller (unmodified) sends normal ACT / RD / WR / PRE DRAM commands
        |
        v
 PIM-HBM die: in AB-PIM mode, each RD/WR command = "run next instruction in CRF"
        |
        +--> PIM unit 0 (Bank 0 / Bank 1)   --+
        +--> ...                              +-- all 8 units of a pseudo-channel act in lock-step,
        +--> PIM unit 7 (Bank 12 / Bank 13) --+   each reading 256 bits from one of its two banks
```
(Bank labels as drawn in Fig 8(d). The paper only says each unit serves one EVEN and one ODD bank; it never lists the full bank-to-unit pairing.)

**Key ideas by section:**
- **§I–II, Fig 2 (pp. 43–45):** Why DNN layers like LSTM/GRU (matrix × vector), batch normalization and embedding lookups are memory-bound (level-1/level-2 BLAS) while convolutions are compute-bound (level-3 BLAS). How HBM2 is built: 4 DRAM dies on a buffer die, linked by TSVs; each die has 4 pseudo-channels × 4 bank groups × 4 banks. An HBM2 access moves 256 bits.
- **§III-A, Fig 1 (pp. 45–46):** A PIM execution unit sits at the I/O edge of the banks. In PIM mode one column command makes all banks act at once: 256 bits × 16 banks = 4096 bits per command. Every PIM operation has a fixed, known delay, which is what lets an unmodified JEDEC memory controller drive it. The host controls each PIM step with ordinary load/store instructions.
- **§III-B, Fig 3 (p. 46):** Three modes. **SB** (single bank) = normal DRAM. **AB** (all bank) = one command hits the same row/column in all banks. **AB-PIM** = each column command also runs one PIM instruction and advances the PIM program counter. Mode switches use a special sequence of ordinary ACT/PRE commands to reserved addresses (e.g., row 0x27ff of banks 0, 1, 8, 9 to enter AB), not mode-register commands, because those need an OS kernel call. Setting `PIM_OP_MODE` = 1/0 enters/leaves AB-PIM.
- **§III-C, Tables I–III (p. 47):** Why FP16: FP32 MAC units are too big (3.96× the area of INT16, Table I). BFLOAT16 is slightly cheaper (1.15 vs. 1.32), but FP16 is more widely supported. Nine 32-bit instructions: NOP, JUMP, EXIT (control); ADD, MUL, MAC, MAD (arithmetic); MOV, FILL (data movement; MOV can apply ReLU). 114 operand combinations for compute + 24 for data movement (Table II). JUMP takes zero cycles (fixed iteration count, pre-decoded).
- **§IV-A/B, Fig 4 (p. 48):** One PIM unit per **two** banks (even/odd) to save area and power. Inside: 16 FP16 multipliers + 16 FP16 adders (5 stages); CRF = 32 × 32-bit instruction slots; GRF = 16 × 256-bit registers (8 for even bank `GRF_A`, 8 for odd `GRF_B`); SRF = 16 × 16-bit scalars (`SRF_M` for multiply, `SRF_A` for add), broadcast to all 16 lanes. Five pipeline stages: fetch/decode, bank read, multiply, add, write-back. The bank address is *not* in the instruction; it comes from the DRAM command that triggered it.
- **§IV-C, Fig 5 (pp. 48–49), the ordering problem:** Memory controllers reorder DRAM commands for speed. Since each command silently supplies the address for the "next" instruction, reordering pairs the wrong data with the wrong instruction (Fig 5c). Forcing order with fences is slow. Fix: **Address-Aligned Mode (AAM)**: a 1-bit flag tells the instruction to take its register indices from the row/column address bits of the command. Then any order gives the right pairing, and an 8-MAC loop becomes just 2 instructions: `MAC(AAM)` + `JUMP -1, 7`. Limit: only 8 instructions can be reordered (one per GRF register), so a barrier is still needed every 8 commands.
- **§V-A, Figs 6–7 (pp. 48–50), software stack:** The PIM device driver reserves an uncacheable, physically contiguous memory region at boot. **PIM BLAS** offers ops like GEMV. The **PIM runtime** has a preprocessor (finds suitable TensorFlow ops at runtime and generates microkernels), a memory manager and a kernel executor. Two paths: **native** (no source changes, orange arrow) and **PIM-direct** via six TF custom ops (ADD, MUL, ReLU, LSTM, GEMV, BN; yellow arrow).
- **§V-B, Fig 8 (p. 50), programming model:** A "PIM kernel" on the host does no math. Its job is to send the right memory requests in the right order. 16 threads × 16 B = 256 B = 8 read commands per thread group (Fig 8c). One thread group per pseudo-channel: 64 groups × 16 threads = 1,024 threads for 4 PIM-HBM stacks (64 pseudo-channels).
- **§VI, Tables IV–V, Fig 9 (pp. 50–51), the chip:** PIM unit ≈ 200,000 gates, 0.712 mm², 250–300 MHz, 9.6 GFLOPS each. 32 PIM units per die (8 per pseudo-channel × 4). Stack = 4 PIM dies (4 Gb each) + 4 normal HBM dies (8 Gb each) on a buffer die = 6 GB. Same size (10.75 × 9.75 mm), pins and timing as HBM2. Checked first on a Xilinx FPGA board, then 4 stacks were integrated with the processor: 1.229 TB/s off-chip vs. **4.915 TB/s** on-chip compute bandwidth.

**Results (§VII, real hardware measurements unless noted):**
- **Headline (Abstract):** memory-bound NN kernels **11.2×** faster, applications **3.5×** faster; energy per bit transferred **3.5×** lower; system energy efficiency on applications **3.2×** better.
- **Microbenchmarks, batch 1 (Fig 10):** 1.4–11.2× overall. GEMV up to 11.2×. The paper says that's more than the bandwidth gain because the processor's own GEMV library doesn't use HBM bandwidth fully, so the baseline is weak. ADD only **1.6×**: each operand is used once, and a fence is needed every 8 instructions.
- **Applications, batch 1:** DS2 **3.5×**, GNMT **1.5×** (encoder alone 6.2× per the text), AlexNet **1.4×**, ResNet-50 **1.0×** (compute-bound; shows PIM doesn't hurt). Fig 10 also shows RNN-T at **5.3×**.
- **Batch size matters:** GEMV is 11.2× at batch 1 and 3.2× at batch 2. At batch 4 the normal HBM system **wins** (data gets reused in cache). At batch 2, DS2 1.6× and RNN-T 1.9×, other apps slower. Without fences (if the processor kept command order in PIM mode), microbenchmarks would be 2.2× / 1.9× / 2.0× faster than HBM at batch 1 / 2 / 4.
- **Power (Fig 11):** PIM-HBM draws only **5.4% more power** than HBM while delivering 4× the on-chip bandwidth: cell and decoder power rise, but global-bus and I/O power drop. It could have been 10% *lower* with buffer-die I/O gating.
- **Energy efficiency (Figs 12–13):** GEMV **8.25×** vs. PROC-HBM; ADD 1.4×. DS2 / GNMT / AlexNet: **3.2× / 1.38× / 1.5×** vs. PROC-HBM, and 2.8× / 1.1× / 1.3× vs. a hypothetical processor with 4× more HBM (PROC-HBM×4, *estimated*, not built). DS2 runs 3.2× faster at lower average power (Fig 13).
- **Design-space study (Fig 14, *simulated* with DRAMSim2; upper bounds):** 2× compute resources → +40% geomean performance but +24% die size. Two-bank access (2BA) → +20% (helps ADD), +60% power. Simultaneous read+write (SRW) → +10% geomean, +25% on GEMV.

**Limitations and honest notes:**
- **Only helps memory-bound, low-reuse work** (GEMV, element-wise ops, LSTM layers, batch 1–2). Convolutions and batched inference don't benefit, and batch ≥ 4 is slower than plain HBM.
- **Capacity cost:** 6 GB per stack instead of a normal stack's capacity, because PIM dies lose half their sub-arrays.
- **FP16 only**, tiny 32-entry instruction buffer, and a fence every 8 commands with today's processors.
- **No ECC** yet (discussed as future work for an HBM3 generation). Data must bypass or be flushed from caches. GEMV needs the weight matrix rearranged in memory (PIM BLAS does this automatically).
- **Weak/odd baselines:** the 11.2× GEMV partly reflects a poorly optimized vendor GEMV on the host. PROC-HBM×4 is estimated, not measured. Recommendation models weren't tested (they need far more capacity than HBM offers).
- **Number mismatches to watch:** (1) Fig 10's tallest labeled GEMV bar is **8.9×** (labels 7.4, 8.9, 8.1, 8.7 for GEMV1–4), but the text and abstract say "up to 11.2×". The paper doesn't explain the gap. (2) The text says the GNMT encoder gains **6.2×**; the Fig 10 "Enc." bar is labeled **5.4×**. (3) The bandwidth gain is stated as up to **16×** (§III-A), **8×** in AB mode (§III-B), and **4×** (§VII-C, Table V: 1.229 TB/s vs. 307 GB/s). They describe different things (theoretical peak per bank count vs. bank-group timing vs. the built device), so say which one you mean. (4) The abstract's "3.5× for applications" is DS2; RNN-T's 5.3× in Fig 10 isn't discussed in the text. (5) The GEMV microkernel is written two ways. §V-A text and Fig 7 say `MAC GRF_A, EVENBANK, GRF_A` (result in GRF_A). Fig 5(d) says `MAC(AAM) GRF_B, BANK, GRF_A` (result in GRF_B), and Table II says MAC results go to GRF_B only. Fig 5 and Table II agree with each other.

## Facts the baselines need

These facts are for the **HEUR** baseline (OptiPIM's "weight-parallel heuristic", COMPASS bib key `heur`). Section and figure numbers are this paper's unless marked "OptiPIM".

### A. What this paper says about mapping GEMV
The paper gives **no tiling algorithm and no weight-layout rule**. It only says:
- "PIM BLAS APIs automatically rearrange data layout when the host processor brings weight matrix values to memory" (§VIII, Memory Interleaving and Data Layout).
- The PIM preprocessor "maps associated operand data to memory space in a PIM-friendly way and generates PIM microkernel code" (§V-A).

What it does give, step by step:
1. **Mode.** The host enters AB mode, then AB-PIM mode (`PIM_OP_MODE` = 1). From then on every column command goes to the same row and column of all banks, in lock-step (§III-B, Fig 3).
2. **Input vector into registers.** A WR command "pushes 256 bits to the write drivers or PIM registers of all the banks" (§III-A). So one WR broadcasts 16 FP16 values to every unit. §VII-D confirms that GEMV first writes "the vector to GRF registers ... with a DRAM column WR command" and then runs the MACs with RD commands.
3. **Weights stay in the banks.** Each RD command reads 256 bits = 16 FP16 weights from the open row of the unit's bank (§III-A, §IV-B). The bank address is not in the instruction. It is the open row plus the column of the RD command (§IV-B).
4. **Microkernel.** `MAC(AAM) GRF_B, BANK, GRF_A` then `JUMP -1, 7`, so 8 MACs per loop; `EXIT` ends it (Fig 5(d), Fig 7). Each MAC does, on 16 lanes, `GRF_B[j] += BANK[row, col] × GRF_A[i]`.
5. **Register indices from the address (AAM).** As drawn in Fig 5(d): GRF_A index = the 3 lowest column-address bits. GRF_B index = the next 3 bits (lowest row-address bit + column bits 4–3). Fig 5(a) example: columns 0x4–0x7 use GRF_A[4..7] and add into GRF_B[0]; columns 0x8–0xB use GRF_A[0..3] and add into GRF_B[1].
6. **Register capacity.** GRF_A and GRF_B have 8 × 256-bit registers each (§IV-A). So one load of GRF_A holds 8 × 16 = 128 input values, and GRF_B holds 8 × 16 = 128 partial-sum lanes (derived from the register sizes).
7. **Ordering.** AAM tolerates reordering of only 8 commands (one per GRF register). The host must issue a barrier every 8 DRAM commands (§IV-C, §VII-B).
8. **Host threads.** One thread group of 16 threads per pseudo-channel. Each thread issues 16 B; the group issues 8 RD commands × 32 B = 256 B to a contiguous region, then a barrier (§V-B, Fig 8(c)). 64 groups drive 64 pseudo-channels (4 stacks × 16) = 1,024 threads (Fig 8(d)).
9. **Scope.** PIM is used for GEMV, ADD, MUL, ReLU, LSTM and BN (six TF custom ops, §V-A). Convolutions run on the host (compute-bound, §VII-B). At batch 4, plain HBM is faster than PIM-HBM (§VII-B).

### B. How OptiPIM turned this into "Heur" (from `OptiPIM/paper_text.txt`)
- **Rule (OptiPIM §6.4.1):** "divides the weight matrix into multiple tiles, where the tile size is set to match the number of SIMD lanes." It "distributes these weight matrix tiles in the order of bank, column, and row to fully exploit the parallelism of all-bank execution."
- **Convolution extension (OptiPIM §6.4.1):** "we distribute the convolution filters in a similar way across different banks and load the corresponding input in the SIMD computation." OptiPIM §3.3 says this is "similar to Mapping 1 in Figure 2(c)" (weight-stationary, filters spread over SIMD lanes).
- **Known weaknesses (OptiPIM §3.3):** it may not use all SIMD lanes when the matrix/filter is small or not perfectly factorizable. It ignores the parallelism-versus-replication trade-off.
- **Worked example (OptiPIM §7.4, Fig 12(c), ResNet-50 Conv12, K=128, P=Q=28, C=128, R=S=3, stride 2):** Level 2 (PIM units) K=32. Level 1 (columns) K=4, P=28, Q=4. Level 0 (time) Q=7, C=128, R=3, S=3. Costs: input loading 3,784,704; computation 49,536; output reduction 14.
- **Mismatch inside OptiPIM:** §7.4 text says Heur spreads filters over banks and columns "in the order of N, K, R, and S, without interleaving". Fig 12(c) instead puts K, P and Q at the spatial levels and R, S in time. Re-implement from §6.4.1 and check against Fig 12(c).
- **OptiPIM's hardware is not this paper's hardware.** OptiPIM uses HBM2E: 32 banks/channel, 16 channels/stack, 1 kB rows, 256-bit DQ, 2 banks per NBU, 500 GB/s to host, FP16 (OptiPIM §6.2, Table 2).
- COMPASS `main.tex` (Baseline Mappings, "Weight-Parallel Heuristic") follows OptiPIM §6.4.1 wording. Only its convolution sentence changes "across different banks" to "across subarrays".

### C. Hardware parameters given in this paper
| Item | Value | Where |
|---|---|---|
| Die organization | 4 pseudo-channels × 4 bank groups × 4 banks = 16 banks per pCH | §II-B |
| pCHs per device | 16 (a rank of 4 dies shares the 16 pCHs) | §II-B, Table V |
| Stack | 4 PIM dies (4 Gb) + 4 HBM dies (8 Gb) + buffer die = 6 GB | §VI |
| PIM units | 1 per 2 banks (EVEN/ODD); 8 per pCH; 32 per PIM die | §IV-A, §VI, Table V |
| PIM units per device | 128 (8 × 16 pCHs; derived) | Table V |
| Access size | 256 bits (32 B) per column command per bank; 4,096 bits per all-bank command (16 banks) | §II-B, §III-A |
| SIMD | 16 lanes, FP16; 16 multipliers + 16 adders, each 5 stages | §IV-A, Table IV |
| Pipeline | 5 stages: fetch/decode, bank read, MULT, ADD, write-back | §IV-B |
| CRF | 32 × 32-bit instructions | §IV-A, Table IV |
| GRF | 16 × 256-bit (8 GRF_A for EVEN bank, 8 GRF_B for ODD bank) | §IV-A, Table IV |
| SRF | 16 × 16-bit (8 SRF_M, 8 SRF_A), each value broadcast to 16 lanes | §IV-A, Table IV |
| PIM clock | 250–300 MHz (4× slower than the bus) | §VI, Table IV |
| Bus clock | 1.0–1.2 GHz | §VI, Table V |
| Unit throughput | 9.6 GFLOPS at 300 MHz | Table IV |
| Device throughput | ≈1.23 TFLOPS (128 × 9.6; derived, not stated here) | — |
| Column timing | tCCD_S = 2 tCK, tCCD_L = 4 tCK; AB mode runs at tCCD_L, so effectively 8 of 16 banks per pCH | §III-B |
| Other timing | "Same as HBM2" (no numbers) | Table V |
| On-chip bandwidth | 1–1.229 TB/s per device = 1.2 Gbps × 64 bits per bank × 8 banks/pCH × 16 pCHs | §VI, Table V |
| Off-chip bandwidth | 256–307.2 GB/s per device = 2.4 Gbps × 64 bits × 1 bank/pCH × 16 pCHs | §VI, Table V |
| §III-B example | at 1.0 GHz: 128 GB/s per pCH for PIM (2 TB/s for 16 pCHs) vs 16 GB/s per pCH to the host | §III-B |
| System | 4 stacks; 1.229 TB/s off-chip, 4.915 TB/s on-chip; host has 60 compute units at 1.725 GHz | §VI |
| Area | PIM unit 0.712 mm², ≈200,000 gates; DRAM die 84.4 mm²; package 10.75 × 9.75 mm | §VI, Tables IV–V |
| MAC energy/area | relative only (INT16 = 1): FP16 area 1.32, energy/op 1.21 | Table I |
| Power | PIM-HBM draws 5.4% more power than HBM at 4× on-chip bandwidth | §VII-C, Fig 11 |
| Energy | energy per bit transferred 3.5× lower; system energy efficiency 3.2× (DS2) | Abstract, §VII-C |
| Config addresses | enter AB: ACT/PRE row 0x27ff of banks 0, 1, 8, 9; exit AB: row 0x2fff of banks 0, 1 | Fig 3 |

### D. Not stated in the paper
- The GEMV weight layout: which matrix rows/columns go to which bank, DRAM row and column. Only "PIM BLAS rearranges it".
- How a matrix larger than one GRF_A load (128 inputs) or one DRAM row is tiled, and in what loop order.
- How the 16 lane partial sums in GRF_B become output values (reduced in PIM or on the host), and how results are read back.
- Any GEMM or convolution mapping on PIM (OptiPIM §3.3: "HBM-PIM does not illustrate how to map a convolution").
- DRAM row size, columns per row, rows per bank, subarrays per bank.
- Absolute HBM2 timing (tRCD, tRP, tRAS, tCL, tWR ...); only tCCD_S/tCCD_L are given.
- Absolute energy numbers (pJ per ACT, per column access, per FP16 MAC, per bit of I/O).
- PIM instruction latency in cycles, and the time cost of mode switches and barriers.
- The pairing of all 16 banks to the 8 units (Fig 8(d) shows only Bank 0/1 and Bank 12/13).

## Figure / table guide
Figure images: `Figures/Figure_NN.png`. Tables: text copy only (columns scrambled; values above).

| Item | Where | What it shows |
|---|---|---|
| Fig 1 | §III-A, p.45 | (a) HBM DRAM die: rows of BANKs with a PIM UNIT strip between pairs, TSVs & periphery in the middle. (b) One bank: cell array, column decoder, write drivers, I/O sense amps, then registers + SIMD FPUs as the "PIM unit"; red line = 256-bit path. (c) Datapath: 16-bit FPUs take input from the bank (IOSA) and registers; results go to registers or back to the bank's write driver |
| Fig 2 | §II-B, p.45 | Top: side view of a system-in-package: host chip and HBM stacks (4 DRAM dies + buffer die) on a silicon interposer on a board. Bottom: an HBM2 die with 4 bank groups per pseudo-channel, TSVs and control logic in the middle, and a zoom into one bank (sub-array, sense amps, decoders) |
| Fig 3 | §III-B, p.46 | The three modes as memory maps: (a) SB, one bank, with the PIM CONF area (SBMR, ABMR, CRF/GRF/SRF areas) and reserved PIM space; (b) AB, stacked banks all accessed together; (c) AB-PIM, where a memory command triggers a CRF instruction. Arrows give the enter/exit sequences (ACT/PRE row 0x27ff of banks 0,1,8,9; row 0x2fff of banks 0,1; `PIM_OP_MODE`=1/0) |
| Table I | §III-C, p.47 | Relative area / energy per op of MAC units in 20 nm DRAM (INT16 = 1): INT8 48-bit acc 0.45/0.81, INT8 32-bit acc 0.35/0.77, FP16 1.32/1.21, BFLOAT16 1.15/1.04, FP32 3.96/1.34 |
| Table II | §III-C, p.47 | Operations and operand sources: MUL (32 combinations), ADD (40), MAC (14, result in GRF_B), MAD (28), MOV/ReLU (24). Sources: GRF, BANK, SRF_M, SRF_A |
| Table III | §III-C, p.47 | 32-bit instruction formats: Control (OPCODE, IMM0, IMM1), Data (OPCODE, DST, SRC0, R = ReLU flag, register numbers), ALU (OPCODE, DST, SRC0, SRC1, SRC2, A = AAM flag, register numbers) |
| Fig 4 | §IV-A, p.48 | PIM execution unit: even-bank interface on top, odd-bank interface below; blue Control block (gets internal commands + address); green CRF/SRF and GRF_A / GRF_B; gray FP16 MULT + FP16 ADD |
| Fig 5 | §IV-C, p.49 | The reordering problem and AAM fix. (a) intended 8 MACs with columns 0x4–0xB; (b) the actual reordered RD commands (0x5, 0x6, 0xB, 0x8, …); (c) wrong pairings that result; (d) AAM program = `MAC(AAM)` + `JUMP -1, 7`, with GRF_A/GRF_B indices taken from address bits; (e) correct pairings despite reordering |
| Fig 6 | §V-A, p.49 | Software stack layers (ML app → TensorFlow → acceleration library → device driver). Blue = existing, orange = new PIM parts (PIM custom op, PIM BLAS, PIM runtime = preprocessor + memory manager + kernel executor, PIM driver). Orange arrow = native path, yellow = PIM-direct path |
| Fig 7 | §V-A, p.50 | PIM-direct call chain for GEMV: TF custom op `pim_gemv_ops(a, b)` → `pimblasSgemv(...)` → `pim_gemv_kernel<numBlocks, threadsPerBlock>` → microkernel `MAC(AAM)…; JUMP -1, 7; EXIT` |
| Fig 8 | §V-B, p.50 | (a) normal kernel computes on the processor; (b) PIM kernel only issues memory transactions (read/write/barrier) that run the PIM binary; (c) 16 threads × 16 B → 256 B vector → 8 RD commands; (d) 64 thread groups mapped to 64 pseudo-channels, each with PIM units 0–7 between bank pairs |
| Table IV | §VI, p.50 | PIM unit spec: 16 MUL / 16 ADD FPUs, 256-bit datapath, 250–300 MHz, 9.6 GFLOPS at 300 MHz, 200,000 gates, CRF 32 × 32b, GRF 16 × 256b, SRF 16 × 16b, 0.712 mm² |
| Table V | §VI, p.50 | Device spec: 1–1.2 GHz clock, HBM2 timing, 16 pseudo-channels, 16 banks and 8 PIM units per pCH, on-chip 1–1.229 TB/s, off-chip 256–307.2 GB/s, 6 GB, 84.4 mm² die |
| Fig 9 | §VI, p.51 | (a) die photo with Even/PIM/Odd stripes and a PIM execution unit between bank arrays; (b) stack: 4 DRAM dies + 4 PIM DRAM dies + buffer die; (c) package photos (top/bottom); (d) processor package with 4 HBM stacks |
| Table VI | §VII-A, p.51 | Microbenchmark sizes: GEMV1–4 = 1k×4k, 2k×4k, 4k×8k, 8k×8k; ADD1–4 = 2M, 4M, 8M, 16M elements |
| Fig 10 | §VII-B, p.52 | Bars: speedup vs. normal HBM (left axis, cut at 4×, with labels 7.4/8.9/8.1/8.7/5.3/5.4 on clipped bars) for GEMV1–4, ADD1–4, DS2, RNN-T, GNMT (total/enc/dec), AlexNet, ResNet at batch 1/2/4 (blue/orange/yellow). Gray line: LLC miss rate (right axis), only for single-kernel microbenchmarks. Red dashed line = 1× |
| Fig 11 | §VII-C, p.53 | Horizontal stacked bars of power for back-to-back reads: HBM = 100%; PIM-HBM ≈ 105%, with much more cell and decoder/local-bus power but far less DRAM global-bus power |
| Fig 12 | §VII-C, p.53 | Relative power (bars, left) and relative energy efficiency (orange dots, right, broken axis) for PIM-HBM, PROC-HBM, PROC-HBM×4 on GEMV, ADD, DS2, GNMT, AlexNet; GEMV peak 8.25 |
| Fig 13 | §VII-C, p.53 | System power over time running DS2: HBM (blue) mostly ~110–150 W (one low phase near 40 W) over a long run; PIM-HBM (orange) finishes 3.2× sooner, swinging between ~40 and ~150 W |
| Fig 14 | §VII-D, p.54 | Simulated speedup over HBM for PIM-HBM, 2X, 2BA, SRW on GEMV1–4, ADD1–4, BN1–4 + geomeans. 2X tallest on GEMV (~5.2), 2BA tallest on ADD (~4.5) |
| Fig 15 | §VIII, p.54 | (a) sample address map: row(3b) column(2b) bank(1b) channel(1b) offset(5b); (b) how vectors a and b (128-byte aligned) are interleaved across channels 0/1 and banks 0/1 so matching elements land in the same bank for PIM ADD |

**Config and benchmark names in results:** `HBM` / `PROC-HBM` = processor with 4 normal HBM2 stacks (baseline). `PIM-HBM` = same processor with 4 PIM-HBM stacks. `PROC-HBM×4` = hypothetical processor with 16 HBM stacks (estimated). `B1/B2/B4` = batch size 1/2/4. `GEMV1–4`, `ADD1–4` = microbenchmark sizes (Table VI). `BN` = batch normalization. `DS2` = Baidu DeepSpeech2, `RNN-T` = RNN Transducer (MLPerf variant), `GNMT` = Google Neural Machine Translation (`Enc.`/`Dec.` = encoder/decoder). `PIM-HBM-2×` / `-2BA` / `-SRW` = simulated variants with 2× resources / two-bank access / simultaneous read+write.

## Plain-language glossary
- **PIM (processing-in-memory):** doing computation inside the memory chip instead of the processor. Here it's really near-bank compute (CNM in CINM's terms).
- **DRAM:** the main memory of a computer; dense but slower than on-chip SRAM.
- **HBM / HBM2:** high bandwidth memory: DRAM dies stacked vertically and placed right beside the processor on a shared silicon base.
- **SiP (system in package) / 2.5D integration:** processor and memory stacks sitting side by side on a silicon interposer in one package.
- **Silicon interposer:** a thin silicon "circuit board" with very many fine wires connecting chips placed on it.
- **TSV (through-silicon via):** a vertical wire drilled through a die, linking stacked dies.
- **Buffer die:** the bottom die of an HBM stack holding I/O and test circuits.
- **Pseudo-channel (pCH):** an independent half-channel of HBM2; 16 per stack in this design.
- **Bank / bank group:** independent sub-blocks of a DRAM die that can be accessed separately / groups of 4 banks sharing wiring.
- **Row buffer / ACT / RD / WR / PRE:** the "open page" of a bank / open a row / read / write a column / close the row.
- **tCCD_L / tCCD_S:** minimum gap between back-to-back column commands to the same bank group (4 clocks) / to different bank groups (2 clocks).
- **IOSA (I/O sense amplifier):** the circuit that reads bits out of a bank.
- **JEDEC:** the standards body that defines DRAM interfaces; "JEDEC-compliant" = works with any standard memory controller.
- **Memory controller:** the processor-side circuit that turns loads/stores into DRAM commands (and may reorder them).
- **MRS (mode register set):** a standard way to change DRAM settings, but it needs privileged OS access, so it's avoided here.
- **SB / AB / AB-PIM mode:** normal single-bank / all banks act together / all banks act together and run PIM instructions.
- **PIM execution unit:** the compute block shared by two banks (16 FP16 lanes + registers + controller).
- **CRF / GRF / SRF:** command register file (the 32-instruction program) / general register file (256-bit vector registers) / scalar register file (16-bit values broadcast to all lanes).
- **PPC (PIM program counter):** points to the next instruction in the CRF.
- **Microkernel vs. kernel:** the tiny program run by PIM units / the host program that drives it with memory requests.
- **AAM (address-aligned mode):** take register indices from the DRAM address bits so reordered commands still pair with the right data.
- **Fence / barrier:** an instruction that forces earlier memory operations to finish before later ones.
- **Uncacheable / cache bypass:** memory accesses that skip the CPU caches so they really reach DRAM.
- **ECC:** error-correcting code that detects and fixes flipped memory bits.
- **SIMD / FPU:** one instruction on many values at once / floating-point arithmetic unit.
- **FP16 / BFLOAT16 / FP32 / INT8:** 16-bit float / 16-bit "brain" float with FP32's range / 32-bit float / 8-bit integer.
- **MAC / MAD:** multiply-accumulate (`c += a × b`) / multiply-add (`d = a × b + c`).
- **ReLU:** sets negative numbers to zero; a common neural-network activation.
- **BLAS level 1/2/3:** vector-vector / matrix-vector / matrix-matrix math libraries. Levels 1–2 are memory-bound; level 3 is compute-bound.
- **GEMV / GEMM / AXPY:** matrix × vector / matrix × matrix / `y = a·x + y`.
- **Memory-bound / compute-bound:** speed limited by memory bandwidth / by arithmetic speed.
- **LLC (last-level cache) miss rate:** how often data isn't in the biggest cache and must come from DRAM.
- **Batch size:** how many inputs are processed together; bigger batches reuse weights and make work compute-bound.
- **LSTM / GRU / RNN:** recurrent neural-network layers used for speech and text; mostly matrix-vector work at batch 1.
- **Batch normalization (BN) / skip connection:** CNN layers with little data reuse (memory-bound).
- **Embedding lookup / SLS:** table lookups in recommendation models (memory-bound and very large).
- **TDP (thermal design power):** the power/heat budget the system is designed for.
- **MPGA:** micro pillar grid array, the HBM package type.
- **DRAMSim2:** a widely used DRAM simulator (used only for Fig 14).
- **Newton:** SK hynix's earlier near-bank PIM design, the main prior work compared in §IX; it needs non-standard DRAM commands.
- **Geomean:** geometric mean, the fair way to average speedups.
