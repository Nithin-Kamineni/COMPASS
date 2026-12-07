# GUIDE — CINM (Cinnamon)

*Per-paper cheat sheet. The general rules for explaining are in the root `CLAUDE.md`.*

## Paper facts
- **PDF:** `Cinnamon/3622781.3674189.pdf`
- **Title:** *CINM (Cinnamon): A Compilation Infrastructure for Heterogeneous Compute In-Memory and Compute Near-Memory Paradigms.*
- **Authors:** Khan, Farzaneh, Friebel, Fournier, Chelini, Castrillon (TU Dresden / Intel)
- **Venue:** ASPLOS '24. DOI [10.1145/3622781.3674189](https://doi.org/10.1145/3622781.3674189)
- **Text copy:** `Cinnamon/paper_text.txt` (from `pdftotext`; tables, Greek letters and ⌈⌉ come out garbled — check the PDF/figures when something looks broken).
- **Page numbers:** printed pages 31–43 (references after). PDF page 1 = printed page 31.
- **Figures:** `Cinnamon/Figures/Figure_01.png` … `Figure_12.png` (each image includes its caption). Figs 3, 5 and 6 are code listings and are included. Tables are not saved as images; use the text copy.

## The paper in plain words (cheat sheet)

**The problem.** In a normal computer the processor and memory are far apart, and data has to travel back and forth over a narrow road. That travel wastes time and energy (the paper says 62% of a phone's energy goes to moving data). New hardware fixes this by doing the math *in* or *next to* the memory. But every such chip has its own awkward, low-level way of being programmed, so almost nobody can use them easily.

**The two kinds of new hardware:**
| | CNM: Compute **Near** Memory | CIM: Compute **In** Memory |
|---|---|---|
| Idea | Put small processors right beside the memory | Make the memory cells themselves do the math |
| Analogy | A mini-kitchen in each warehouse aisle | The shelves themselves can do the math |
| Example in paper | **UPMEM** (real hardware; thousands of small processors called DPUs inside memory sticks) | **Memristor crossbars** (PCM/RRAM; simulated in gem5) |
| Good at | Fairly general tasks | Matrix × vector math, done in one step |
| Catch | Programmer must manage thousands of tiny processors and data transfers | Writing to the cells is slow and wears them out |

Other names in the literature: CIM = PIM / IMC; CNM = NMP / PNM.

**The solution: CINM ("Cinnamon").** A *compiler*: a translator that takes a simple, device-neutral program (e.g., "multiply these matrices") and turns it into efficient code for whichever device is chosen. It's built on **MLIR**, a toolkit for building compilers out of layers.

**The layered pipeline (Figure 4):** high-level and general on the left, low-level and device-specific on the right.
```
 torch / tosa / linalg        (how the program first comes in: ML models, math on arrays)
          |
          v
        cinm                  (general layer: "which device should run each part?")
      /    |     \
     v     v      v
   cim    cnm    affine/CPU   (family layer: rules shared by all CIM or all CNM devices)
    |      |
    v      v
 memristor upmem              (device layer: specific chip's tricks and function calls)
          |
          v
   scf/arith -> llvm -> machine code + device library calls
```
Adding a new chip means adding one new box at the device layer; the layers above are reused.

**Key ideas by section:**
- **§2.4, Figs 1–2:** A map of existing CIM/CNM hardware and which operations each supports. Argues these chips are all programmed differently, and that this is the big obstacle.
- **Fig 3:** Matrix multiply for UPMEM written by hand (~180 lines of fiddly C) vs. in CINM (a few lines).
- **§3.2.2, Table 1, Fig 5 (cinm):** A menu of common operations (add, matrix multiply, popcount, top-k…). Picks the target device. Rewrites operations the chips don't support into ones they do: e.g., a convolution becomes a matrix multiply using the "im2col" trick. There's no real cost model yet. The user picks the device, or simple rules decide (big matrix multiplies go to CIM, most other things to UPMEM).
- **§3.2.3, Table 2, Figs 6a, 7, 8 (cnm):** A "workgroup" is a grid of processing units, each with its own memory spaces arranged like a family tree. Operations: allocate, scatter (hand out data), launch, gather (collect results), wait. Like CUDA, but the memory hierarchy is built in. Fig 8: reshaping the grid changes how much memory is needed without changing the result.
- **§3.2.4, Table 3, Fig 6b (cim):** acquire / write / execute / read / barrier / release a CIM device. Matrices that don't fit are cut into tiles ("tiling"). Loop order is swapped to **minimize slow, wearing writes**.
- **§3.2.5 (device dialects):** memristor (reuses and extends an earlier compiler, OCC; unrolls loops to use several tiles at once) and upmem (tasklets per DPU, WRAM/MRAM buffers). How to add Samsung's FIMDRAM.
- **§3.2.6, Fig 9:** Ways to cut a matrix into tiles (box vs. rectangular). Each has trade-offs.
- **§3.3–3.4:** Cost models ("which device is fastest?") are left for future work; only the hook exists. Mixed systems with several device types aren't tested (no such hardware was available).
- **§4 (results):**
  - CIM (Fig 10): ~10× faster than an ARM CPU with basic tiling; 12.4× with fewer writes (7× fewer writes); **30×** with all optimizations. ~5× less energy, but mv and conv used 30–40% *more* energy.
  - UPMEM optimizations (Fig 11): cinm-opt is 40–47% faster than plain cinm.
  - vs. hand-written PrIM code (Fig 12): CINM is 1.6–2× faster on average (histogram up to 3.7×; ts slightly worse; mv about even).
  - Code size (Table 4): CINM programs are ~15× shorter.
- **§5, Table 5:** Compared with other compilers, CINM is the only one covering CIM and CNM together, with layered and reusable design.

## Figure / table guide
Figure images: `Figures/Figure_NN.png`. Tables: text copy only.

| Item | Where | What it shows |
|---|---|---|
| Fig 1 | §2.4, p.33 | Family tree of CIM tech (RRAM, PCM, MRAM, RTM, FeFET, S/DRAM) and CNM systems (stacked DRAM, UPMEM, FIMDRAM, AiM) |
| Fig 2 | §2.4, p.34 | Hardware placed by flexibility: "reconfigurable in space" (core → fixed-function) vs. "in time" (every cycle → design time), with each one's supported operations |
| Fig 3 | §2.4, p.34 | Matrix multiply: UPMEM C code vs. 3-line CINM `linalg.matmul` |
| Fig 4 | §3, p.35 | Full compiler pipeline (blue boxes = new layers added by CINM) |
| Table 1 | §3.2.2, p.36 | cinm operations and whether CIM/CNM support them |
| Fig 5 | §3.2.2, p.36 | Convolution at linalg level vs. rewritten as im2col + gemm at cinm level |
| Fig 6 | §3.2.3–4, p.37 | Same convolution lowered to cnm (a) and cim (b), 16×16 tiles |
| Fig 7 | §3.2.3, p.37 | Workgroup: grid of processing units + tree of memory levels each one can reach |
| Table 2 | §3.2.3, p.38 | cnm operations |
| Fig 8 | §3.2.3, p.38 | Reshaping a 3D workgroup into 2D to shrink memory use |
| Table 3 | §3.2.4, p.38 | cim operations |
| Fig 9 | §3.2.6, p.39 | Tiling shapes: DPU workload, box (2D) tiling, rectangular tiling |
| Fig 10 | §4.2, p.41 | CIM speedups vs. ARM CPU for 4 configs (log scale) |
| Fig 11 | §4.2.2, p.42 | UPMEM execution time, cinm vs. cinm-opt, 4/8/16 DIMMs (log scale) |
| Fig 12 | §4.3, p.42 | CPU vs. PrIM vs. CINM on PrIM benchmarks |
| Table 4 | §4.3, p.42 | Lines of code: CINM vs. hand-written UPMEM |
| Table 5 | §5, p.43 | Feature comparison with other compilers |

**Config names in results:** `cpu-opt` = optimized Intel Xeon baseline. `cinm-Nd` = CINM code on UPMEM with N memory sticks (DIMMs). `cinm-opt-Nd` = plus WRAM-aware tiling and loop swapping. `prim-Nd` = hand-written PrIM code. `cim` / `cim-min-writes` / `cim-parallel` / `cim-opt` = CIM configs (basic tiling / fewer writes / tiles run in parallel / both).

## Plain-language glossary
- **Compiler:** a translator from human-friendly code to machine instructions.
- **IR (intermediate representation):** the compiler's internal "draft" version of the program.
- **MLIR:** a toolkit for building compilers as a stack of IR layers.
- **Dialect:** one layer or "vocabulary" in MLIR (e.g., `linalg` for linear algebra, `cnm` for near-memory devices).
- **Lowering / progressive lowering:** translating step by step from general to specific, like going from a recipe summary to exact oven settings.
- **Von Neumann bottleneck:** processor and memory are separate, so data keeps shuttling between them.
- **DPU / tasklet (UPMEM):** a small processor inside the memory chip / a thread running on it.
- **WRAM / MRAM (UPMEM):** the DPU's small fast scratchpad (64 KB) / its bigger slower memory (64 MB). Not the same MRAM as magnetic RAM.
- **Memristor / crossbar:** a memory cell whose resistance stores a value / a grid of them that does a matrix × vector multiply in one step, using electrical physics.
- **PCM, RRAM, MRAM, RTM, FeFET:** different memory technologies (phase change, resistive, magnetic, racetrack, ferroelectric).
- **ADC / DAC:** converters between analog signals and digital numbers (needed around analog crossbars).
- **NVM (non-volatile memory):** memory that keeps data without power. Writes are slow and wear it out.
- **GEMM / GEMV / mm / mv:** matrix × matrix / matrix × vector multiplication.
- **Convolution / im2col:** a sliding-window filter (used in image AI) / a trick that rearranges it into one big matrix multiply.
- **Tensor contraction / Einstein notation:** a generalization of matrix multiply to many-dimensional arrays / shorthand that describes it through index letters.
- **Tiling:** cutting big data into chunks that fit the hardware.
- **Loop interchange / unrolling:** changing the order of nested loops / copying the loop body so several iterations run at once.
- **Workgroup / scatter / gather:** a grid of parallel workers / handing data out to them / collecting results back.
- **Cost model:** a formula that predicts how fast or costly something will be on each device.
- **Heterogeneous system:** a computer that mixes different kinds of processors or accelerators.
- **Geomean (geometric mean):** the usual way to average speedups fairly.
- **gem5:** a widely used computer-hardware simulator.
- **OCC / PrIM:** an earlier compiler for memristor crossbars / a benchmark suite of hand-written UPMEM programs.
