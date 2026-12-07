# GUIDE — OCC (Open CIM Compiler)

*Per-paper cheat sheet. The general rules for explaining are in the root `CLAUDE.md`.*

## Paper facts
- **PDF:** `OCC/OCC_An_Automated_End-to-End_Machine_Learning_Optimizing_Compiler_for_Computing-In-Memory.pdf`
- **Title:** *OCC: An Automated End-to-End Machine Learning Optimizing Compiler for Computing-In-Memory.*
- **Authors:** Siemieniuk, Chelini, Khan, Castrillon, Drebes, Corporaal, Grosser, Kong (TU Eindhoven, TU Dresden, Inria/ENS Paris, Univ. of Edinburgh, Univ. of Oklahoma)
- **Venue:** IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems (TCAD), vol. 41, no. 6, June 2022, pp. 1674–1686. DOI [10.1109/TCAD.2021.3101464](https://doi.org/10.1109/TCAD.2021.3101464). Code: https://github.com/adam-smnk/Open-CIM-Compiler
- **Text copy:** `OCC/paper_text.txt` (from `pdftotext`, no `-layout`). **Listings 1–3, Table I and Table II are pictures in the PDF, so they are completely missing from the text copy** (only their captions survive). The unnumbered Tensor Comprehension listing in §IV-A is also missing. Algorithms 1–2 come out with the symbols (←, ≠, ∧, ∩, ¬) dropped. Math like ⌈M/tileSize⌉, "×" and "–" often become `�`. The energy paragraph in §V-D is broken into one-phrase lines. Check the PDF when something looks broken.
- **Page numbers:** printed pages 1674–1686. **PDF page 1 is a TU Eindhoven repository cover sheet**, so PDF page 2 = printed p. 1674, and in general printed page = PDF page + 1672.
- **Figures:** `OCC/Figures/Figure_01.png` … `Figure_12.png` (each image includes its caption). Listings 1–3, Algorithms 1–2 and Tables I–II are *not* saved as images; for those, look at the PDF (printed pp. 1677–1680) or ask the user for a screenshot.

## The paper in plain words (cheat sheet)

**The problem.** Memristor crossbars (grids of memory cells whose resistance stores a number) can do a matrix × vector multiply in one step, right where the data lives. That makes them very attractive for machine-learning inference. But today, using them means a programmer must map each kernel onto the crossbar by hand and understand the hardware. The paper wants this to happen **automatically**, from ordinary high-level ML code, with no user help.

**The key idea.** Build the compiler on **MLIR** and use *progressive lowering* (translate step by step from high-level math down to hardware calls). Because the high-level meaning ("this is a contraction", "this is a convolution") is still visible at the top level, OCC can reliably spot the work a crossbar is good at. Older tools tried to recognise those patterns in low-level loop code, which is fragile.

**Analogy.** Older tools are like trying to tell what a recipe makes by looking at a pile of chopped ingredients. OCC reads the recipe title first ("lasagna"), then decides which steps go to the special oven (the crossbar). The analogy breaks down because OCC still has to rewrite the recipe (e.g., convolution into matrix multiply) before the special oven can take it.

**Where the work runs:**
| | Host CPU (ARM) | CIM accelerator (PCM crossbar) |
|---|---|---|
| What it does in OCC | Everything not offloaded: transposes, reshapes, im2col, accumulating partial results, copying tiles | Only the GEMM (matrix multiply) pieces |
| Strength | Flexible | Matrix × vector in constant time, low compute energy |
| Weakness | Data movement, small caches | Writes are slow (2.5 µs vs 1 µs compute) and wear out cells (endurance ~3.2×10^7 writes assumed) |

**The pipeline (Fig. 4):**
```
 .tc file (Tensor Comprehensions, Einstein-like math)
        |  Teckyl frontend
        v
     Linalg   (1) hardware-agnostic passes: rewrite everything as GEMM
        |         - TTGT for contractions (transpose-transpose-GEMM-transpose)
        |         - Im2Col for convolutions
        v
      CIM     (2) hardware-specific passes: tiling, loop interchange, loop unrolling
        |
        v
      SCF -> Standard   (3) CIM ops become calls into the CIM runtime library
        |                   (generic opts: DCE, CSE, INST-CMB)
        v
  host-backend assembler/linker --> ARM CPU code + calls to the crossbar
```
Anything that cannot be turned into a GEMM stays on the CPU path.

**Key ideas by section:**
- **§I, Fig 1:** Goal: a fully automatic, end-to-end flow (ML frontend → OCC → CIM runtime library → CPU + crossbar). Claims to be the first CIM compiler using multilevel IR rewriting. Six contributions listed.
- **§II, Fig 2:** Short MLIR primer: operations, values, types, attributes, dialects. Shows some existing dialects (Linalg, Stencil, Affine, F18, SCF, Standard, LLVM IR).
- **§III, Fig 3:** How PCM works (amorphous = high resistance, crystalline = low; "reset" pulse is short and intense, "set" is lower and longer, read is lower still). A dot product: write vector V2 into a crossbar column as conductances, apply voltages for V1, measure the column current (Kirchhoff's law).
- **§IV-A:** Teckyl frontend: you write e.g. `c(i) +=! A(i,k) * b(k)`; index ranges are inferred, `!` means "start from zero".
- **§IV-B1, Listing 1, Algorithms 1–2 (hardware-agnostic):** Detect contractions (two inputs, one output, multiply-add body; shared dims are reduced and absent from the output). Rewrite them with **TTGT**: transpose + reshape tensors into matrices, one `linalg.matmul`, fold back. Detect convolutions (sliding-window index pattern `h + kh`, NC format only) and rewrite them with **Im2Col** + matmul + Col2Im. Only the matmul goes to CIM.
- **§IV-B2, Table I, Listings 2–3, Fig 5 (hardware-specific):** CIM dialect ops (`cim.write`, `cim.matmul`, `cim.barrier` run on the accelerator; `copyTile`, `storeTile`, `accumulate`, `allocDuplicate` run on the host). **Tiling** cuts a big GEMM into crossbar-sized pieces (⌈M/tileSize⌉ × ⌈N/tileSize⌉, ⌈K/tileSize⌉ along the inner dimension). **Loop interchange** moves the `k` loop outward so each written tile of B is reused for all rows, cutting writes by a factor of `tiledRows`. **Loop unrolling** spreads the `k` loop over several CIM tiles at once.
- **§IV-B3:** `cim.write`, `cim.matmul`, `cim.barrier` map one-to-one to runtime library calls.
- **§V-A, Fig 6, Table II:** gem5 full-system simulation. One in-order ARM core (ARM-A53 class, 2 GHz, 32 KB/64 KB L1, 2 MB L2, 4 GB DDR3). CIM accelerator = 4 PCM tiles of 64×64, 8-bit via bit-slicing, memory-mapped, uses DMA. ADC quantization loss is *not* studied.
- **§V-B, Fig 7:** For tiny matrices, crossbar programming overhead makes the ARM core 32% faster. As size grows, CIM wins by up to **512×** (matrices always fit the crossbar here).
- **§V-C, Figs 8–10 (performance):** Sizes mostly 256. `tile` = **6.6×** faster than ARM. `tile+interchange` cuts crossbar writes by **7.4×**. `tile+parallel` = **15.5×**, all optimizations = **17×**. Data transfer < 3% of time. GEMM-like kernels use the crossbar 100%; convolutions only ~2%, waveNet ~6.5%. mv and lstm (low data reuse) only beat ARM when parallelized. conv2d is limited by im2col overhead (only 34% of the kernel can be accelerated). Only 50% of waveNet is offloadable vs 99.5% of mlp3.
- **§V-D, Fig 8 bottom (energy):** **1.9×–5.0×** less energy on average (4.5× for tile+parallel, 5.0× for all optimizations). Peripheral circuits (buffers, DAC/ADC) eat much of the accelerator's energy. Some kernels use *more* energy than ARM with all optimizations: waveNet +60%, conv2d +30%, lstm +10%, mv +40%.
- **§V-E, Fig 11 (endurance):** Lifetime = CellEndurance × S / B (S = crossbar size 4×64×64, B = write traffic). Loop interchange adds "almost two years" of lifetime.
- **§V-F, Fig 12:** Compared with TDO-CIM and TC-CIM (earlier automatic CIM compilers), OCC finds every kernel an "Oracle" (perfect mapping) would. The others miss contractions and one mv in mlp3 and waveNet, because they detect patterns in low-level loop code.
- **§VI–VII:** Related work (PUMA, ISAAC, PRIME, PipeLayer, Fujiki et al., TDO-CIM, TC-CIM). Future work: more operation types and portable optimizations for other in-memory technologies.

**Limitations / what is left out (be honest):**
- Simulation only (gem5 + McPAT + separate CIM energy numbers); no real chip.
- The baseline is a single in-order ARM core without parallelism. The authors say this is on purpose (the paper is about the compiler, not the device), but it makes the speedups look large.
- Not supported: batch matmul, group convolution, `I × I` style kernels (2-D moments), gather-like ops.
- Accuracy effects of analog computing / ADC quantization are ignored.
- The text does not say whether 6.6×/15.5×/17× are geometric means or other averages.
- Small text slips: §IV-B2 says "Listing 3 shows … op unrolling" but Listing 3 is loop interchange (unrolling is Fig. 5). "TTGT stands for TTGT" is a typo.
- CINM (Cinnamon, ASPLOS '24) later reuses and extends OCC as its memristor layer.

## Figure / table guide
Figure images: `Figures/Figure_NN.png`. Listings, algorithms and tables: PDF only (they are images inside the PDF, absent from the text copy).

| Item | Where | What it shows |
|---|---|---|
| Fig 1 | §I, p.1675 | Stack: a neural network enters the ML frontend → Open CIM Compiler → CIM runtime library → hardware (CPU + memristor crossbar) |
| Fig 2 | §II, p.1675 | Some MLIR dialects arranged by abstraction level (Linalg, Stencil at top; Affine, F18; SCF, Standard; MLIR LLVM IR; then LLVM IR), arrows = lowering paths |
| Fig 3 | §III, p.1676 | Dot product on a 3×3 crossbar: step 1 write V2 into a column of conductances G; step 2 apply voltages for V1 on the rows; step 3 measure the column current → analog logic → output buffer |
| Fig 4 | §IV, p.1677 | OCC pipeline: .tc → Teckyl → Linalg (①GEMM-centric hardware-agnostic passes) → CIM (②hardware-specific passes) → SCF → Standard (③; generic opts DCE, CSE, INST-CMB) → CIM runtime library + host assembler/linker → CPU and crossbars |
| Listing 1 | §IV-B1, p.1677 | Left: a contraction `C(m,n) += A(k,l,m)*B(l,k,n)` rewritten by TTGT into 2 transposes, 2 reshapes and one `linalg.matmul`. Right: a conv2d rewritten into `im2col` ×2, `matmul`, `Col2Im` |
| Algorithm 1 | §IV-B1, p.1677 | Contraction test: 2 inputs, 1 output, multiply-add body, shared dims = reduction dims, output dims = the rest |
| Algorithm 2 | §IV-B1, p.1678 | Convolution test (NC format): batch/channel indices match and each spatial input index = kernel index + output index |
| Listing 2 | §IV-B2, p.1678 | A Linalg matmul lowered to a tiled loop nest (i, j, k) in the CIM dialect; bold ops (`cim.write`, `cim.matmul`) run on the accelerator |
| Listing 3 | §IV-B2, p.1678 | Loop interchange: moving the `k` loop outside so `cim.write` of tile B happens once per (k, j) instead of once per (i, j, k) |
| Table I | §IV-B2, p.1679 | CIM dialect ops with datatype, target (CIM or HOST) and description: write, matmul, barrier, copyTile, storeTile, accumulate, allocDuplicate |
| Fig 5 | §IV-B2, p.1679 | Loop unrolling: three tiles of A's row-strip and B's column-strip go to CIM tiles 1, 2, 3 in parallel; their partial results are summed (+) into one tile of C |
| Fig 6 | §V-A, p.1680 | Simulated system: (a) ARM host + CIM accelerator + main memory on a bus; (b) inside the accelerator: control unit, context register, DMA, CIM tile with row/column/output buffers and PCM crossbar; (c) crossbar with voltages V, conductances G, sample-and-hold, ADC, shift & add |
| Table II | §V-A, p.1680 | SoC configuration: IBM PCM 4×(64×64 @8-bit); compute 1 µs, write 2.5 µs; compute/read energy 200 fJ, write energy 200 pJ per 8 bits; cell endurance 3.2×10^7; peripheral energies; ARM-A53 at 2 GHz, 32/64 KB L1, 2 MB L2, 4 GB DDR3 |
| Fig 7 | §V-B, p.1681 | Speedup of CIM vs host for mm as matrix size goes from 2^4 to 2^10; a zoom circle shows CIM slightly slower at 2^4; CIM reaches 512× at 2^10 (uneven y-axis: 1, 64, 128, 256, 512) |
| Fig 8 | §V-C/D, p.1682 | Top: execution cycles (log scale) for 13 benchmarks × 5 configs (arm black, then tile → all optimizations in greens/blues). Bottom: energy in joules (log scale, bars drawn from 1 J up or down) in oranges. Note lstm and mv where ARM is lowest |
| Fig 9 | §V-C, p.1682 | % of each kernel's work done on the CIM accelerator: ~95–100% for mm-like, lstm, mv; ~50% waveNet, ~58% conv2d, ~65–70% for the two small contractions |
| Fig 10 | §V-C, p.1683 | % of execution cycles on CIM (green) vs host (orange); host share is large for kronecker3, lstm, waveNet, conv2d, abcd-aebf-dfce (y-axis starts near 55%) |
| Fig 11 | §V-E, p.1683 | Estimated crossbar lifetime in years, tile+parallel vs tile+interchange+parallel; interchange raises it for most kernels (geomean ~4 → ~5 years); no change for lstm and mv |
| Fig 12 | §V-F, p.1684 | Number of offloaded call sites found by TDO-CIM, TC-CIM, OCC and a perfect "Oracle"; OCC matches the Oracle everywhere |

**Config names in results:** `arm` = baseline, everything on the ARM core (LLVM-compiled, no parallelization). `tile` = GEMM tiled and offloaded to CIM. `tile+interchange` = plus loop interchange (fewer writes). `tile+parallel` = plus unrolling over several CIM tiles. `tile+interchange+parallel` = all optimizations.

**Benchmark names:** `mm` / `2mm` / `3mm` / `tmm` = one matmul / two independent matmuls / two matmuls then multiply their results / transposed matmul. `mv` = matrix × vector. `mlp3` = three fused MLP layers. `lstm` = LSTM cell (64 hidden states). `waveNet` = WaveNet audio-generation cell. `conv1d/2d/3d` = convolutions (only conv2d plotted). `kronecker3` = Kronecker product of three matrices. `abcd-aebf-dfce`, `ab-acd-dbc`, `abc-acd-db` = tensor contractions written in index letters (letters missing from the output are summed over).

## Plain-language glossary
- **CIM (computing-in-memory):** doing the math inside the memory cells themselves, so data doesn't travel to a processor.
- **Von Neumann architecture / bottleneck:** processor and memory are separate, so data keeps shuttling between them.
- **Memristor:** a two-terminal device whose resistance can be set and stays set; that resistance stores a number.
- **Crossbar:** a grid of memristors; applying voltages to rows gives column currents that equal a matrix × vector product (Kirchhoff's law).
- **Conductance:** how easily current flows (1 / resistance); the stored value in a crossbar cell.
- **PCM (phase-change memory):** a memristor type that switches between glassy (amorphous, high resistance) and crystal (low resistance) states.
- **RRAM:** resistive RAM, another memristor type.
- **Set / reset pulse:** the electrical pulses that move a PCM cell to low / high resistance.
- **Endurance:** how many times a cell can be written before it wears out.
- **Bit-slicing:** building 8-bit precision from several lower-precision columns and combining them with shift-and-add.
- **ADC / DAC / Sample-and-Hold (S&H):** converters from analog to digital / digital to analog / a circuit that freezes an analog value so the ADC can read it.
- **Compiler:** a translator from human-friendly code to machine instructions.
- **IR (intermediate representation):** the compiler's internal "draft" of the program.
- **SSA (static single assignment):** an IR style where each value is assigned exactly once; makes analysis easier.
- **MLIR:** a toolkit for building compilers as a stack of IR layers.
- **Dialect:** one layer or "vocabulary" in MLIR (e.g., `linalg` for linear algebra, `cim` for the crossbar).
- **Progressive lowering / multilevel IR rewriting:** translating step by step from general to specific, optimizing at whichever level is easiest.
- **Peephole optimization:** a small local rewrite of a few operations.
- **Linalg / Affine / SCF / Standard / LLVM IR:** MLIR dialects for linear algebra / analyzable loops / plain loops and ifs / basic arithmetic / the LLVM backend.
- **Tensor Comprehensions (TC) / Teckyl:** a math-like language for tensor operations using index letters / the MLIR frontend that reads it.
- **Einstein notation:** shorthand where repeated index letters mean "sum over this index".
- **Tensor contraction:** a generalization of matrix multiply to many-dimensional arrays.
- **GEMM / GEMV:** general matrix × matrix / matrix × vector multiply.
- **TTGT (transpose-transpose-GEMM-transpose):** reshape tensors into matrices, do one GEMM, reshape back.
- **Convolution / Im2Col / Col2Im:** sliding-window filter / unrolling the windows into a matrix so convolution becomes a GEMM / folding the result back.
- **NC data format:** a memory layout where batch (N) then channel (C) come first.
- **Tiling:** cutting a big matrix into crossbar-sized pieces.
- **Loop interchange / loop unrolling:** swapping the order of nested loops / copying the loop body so iterations run at once.
- **DCE / CSE / INST-CMB:** dead-code elimination / common-subexpression elimination / instruction combining (standard compiler cleanups).
- **DMA:** direct memory access; hardware copies data without the CPU.
- **Memory-mapped / co-processor:** the accelerator is controlled by writing to special memory addresses / it works alongside the main CPU.
- **Offloading / callsite:** sending a kernel to the accelerator / one place in the code where the accelerator is called.
- **gem5 / McPAT:** a hardware simulator / a power and energy estimation tool.
- **SoC:** system-on-chip (CPU, caches, accelerator on one chip).
- **Wear-leveling:** spreading writes evenly so no cell wears out early.
- **TDO-CIM / TC-CIM:** earlier automatic CIM compilers that detect patterns in LLVM IR / in a polyhedral schedule tree.
- **Oracle:** an ideal mapping that finds every possible kernel; the upper bound.
- **Geomean:** geometric mean, the usual fair way to average ratios.
