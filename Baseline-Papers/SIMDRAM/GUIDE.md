# GUIDE — SIMDRAM

*Per-paper cheat sheet. The general rules for explaining are in the root `CLAUDE.md`.*

## Paper facts
- **PDF:** `SIMDRAM/SIMDRAM.pdf` (arXiv 2105.12839v2, 30 Jun 2021).
- **Title:** *SIMDRAM: An End-to-End Framework for Bit-Serial SIMD Computing in DRAM.*
- **Authors:** Nastaran Hajinazar and Geraldo F. Oliveira (co-primary authors), Sven Gregorio, João Dinis Ferreira, Nika Mansouri Ghiasi, Minesh Patel, Mohammed Alser, Saugata Ghose, Juan Gómez-Luna, Onur Mutlu. ETH Zürich, Simon Fraser University, University of Illinois at Urbana–Champaign.
- **Venue:** ASPLOS '21 (26th ACM International Conference on Architectural Support for Programming Languages and Operating Systems), April 19–23, 2021, virtual. DOI [10.1145/3445814.3446749](https://doi.org/10.1145/3445814.3446749). The paper gives no code link.
- **Text copy:** `SIMDRAM/paper_text.txt` (PyMuPDF). Mostly clean. Known problems: overbars are lost (the negated rows DCC0-bar / DCC1-bar print as plain `DCC0`/`DCC1`, so Fig 2/6 text looks duplicated); "10^4" prints as `104` (§7.5); axis labels print as `1 × 100` for 10^0 (Fig 12); Table 5 floors and fractions are split across lines (`5⌊𝑛` / `2 ⌋+ 2` = 5⌊n/2⌋+2); Table 4 rule bars are lost. All numbers in this guide that come from Tables 2 and 5, Fig 6 and §3.1 were checked on rendered pages.
- **Page numbers:** the arXiv PDF has 21 pages, numbered 1–21 at the bottom (PDF page = printed page). Body pp. 1–16, references pp. 16–18, Appendix A–D pp. 19–21.
- **Figures:** `SIMDRAM/Figures/Figure_01.png` … `Figure_15.png` (each image includes its caption). Tables 1–5 and Listing 1 are not saved as images; use the text copy (or render pp. 10, 11, 14, 19, 21).

## The paper in plain words (cheat sheet)

**The problem.** Moving data between DRAM and the CPU costs a lot of energy (>60% of system energy in some cases, §1). "Processing-using-DRAM" lets the DRAM cells themselves compute. Earlier designs (Ambit) could only do simple bitwise AND/OR/NOT, or a few fixed operations. Adding any new operation (multiply, compare, ReLU…) meant hand design or new hardware.

**The key idea.** SIMDRAM is a *framework*: give it any operation and it produces a DRAM command program for it, with no hardware change. Two building blocks:
1. **Vertical data layout.** All bits of one number sit down one DRAM column (one bitline). One DRAM row holds bit *i* of thousands of numbers. Each column is one SIMD lane. A shift is just "use the next row" (§1, §3.3, Fig 4).
2. **Majority (MAJ) + NOT logic.** Opening three rows at once (a triple-row activation, TRA) makes each sense amplifier output the majority of the three bits. MAJ + NOT can build any logic, and uses fewer DRAM commands than AND/OR/NOT (§2.2.2, §4.1).

**Analogy.** A huge spreadsheet where each column is a calculator lane. You never read cells out. Instead you photocopy whole rows (AAP) and "vote" across three rows (AP). Repeating that row by row, bit by bit, adds up whole columns of numbers at once.

**The two DRAM command sequences (§2.2):**
```
AAP  = ACTIVATE(src) , ACTIVATE(dst) , PRECHARGE   -> row copy (RowClone)
AP   = ACTIVATE(TRA of 3 rows)       , PRECHARGE   -> MAJ of 3 rows (result overwrites all 3)
NOT  = copy a row into a dual-contact-cell row (DCC) and read it through its negated wordline
AND  = MAJ(A, B, 0)        OR = MAJ(A, B, 1)
```

**The subarray (Fig 2, §3.1), identical to Ambit:**
```
            +------------------------------+
 regular    |  D-group: 1006 data rows     |  normal data (vertical layout for SIMDRAM objects)
 row        |------------------------------|
 decoder    |  C-group: C0 (all 0), C1 (all 1)  constant rows
            |------------------------------|
 small      |  B-group (compute rows):     |  T0 T1 T2 T3  + DCC0, DCC1 (dual-contact cells)
 B-group    |  16 row addresses; one       |  one address can open 1, 2 or 3 rows at once
 decoder    |  address may open 3 rows     |
            +------------------------------+
            |  sense amplifiers (row buffer)
  1006 + 2 + 16 = 1024 row addresses per subarray
```

**The three-step framework (Fig 3):**
```
 Step 1 (§4.1)  AND/OR/NOT circuit  --(MIG rules, Table 4, App. A)-->  small MAJ/NOT graph (MIG)
 Step 2 (§4.2)  MIG --(row allocation, App. B)--> AAP/AP list --(coalesce)--> 1-bit loop body
                --(add loop µOps)--> µProgram for n-bit data, stored in DRAM
 Step 3 (§4.3)  program issues bbop_xxx --> control unit in memory controller
                loads µProgram --> issues AAP/AP to DRAM --> result stays in DRAM
```

**Running example: full addition (Fig 5, Fig 15).** The textbook AND/OR circuit needs 6 MAJ nodes (Ambit's version). SIMDRAM's rewrite needs only 3 MAJ nodes (App. A). The µProgram is 1 setup AAP + an 8-command loop body per bit (lines 2–9 of Fig 5c) → **8n + 1** AAP/APs for n-bit addition (Table 5).

**Key ideas by section:**
- **§2.1, Fig 1:** DRAM hierarchy. Channel → ranks → banks (e.g., 8–16) → subarrays (e.g., 64–128 per bank) → rows (e.g., 512–1024) × columns (e.g., 2–8 kB). These are generic ranges quoted from other papers, not SIMDRAM's own config.
- **§2.2, Fig 2:** RowClone (AAP copy), Ambit (TRA = MAJ, AP sequence, DCC rows for NOT). §2.2.3: only 3-input MAJ is used, for reliability.
- **§3.1:** Subarray rows split 1006 D / 2 C / 16 B (1024-row subarray).
- **§3.3, Fig 4:** Horizontal vs. vertical layout. Regular data stays horizontal; SIMDRAM objects are transposed to vertical.
- **§4.1, App. A, Table 4, Fig 15:** Turning AND/OR/NOT into an optimized MAJ/NOT graph with a greedy rule-rewriting process (node reduction + reshaping).
- **§4.2, Fig 5–6, App. B:** µOps (16-bit), µRegisters B0–B31, row-to-operand allocation (like linear-scan register allocation, with 2 extra limits: MAJ destroys its inputs, and only 6 compute rows exist), two coalescing rules, and the n-bit loop.
- **§4.3, Fig 7:** The control unit (9 parts) and its 4-stage execution of each bbop.
- **§4.4:** 16 operations, 5 types; element sizes 8/16/32/64 bits.
- **§5.1, Fig 8:** Data transposition unit between LLC and memory controller (Object Tracker, two transpose buffers, Store/Fetch units).
- **§5.2, Table 1, Listing 1:** The bbop ISA.
- **§5.3–5.6:** Page faults (pages pinned), physical addresses, coherence (programmer flushes), interrupts, moving data between subarrays/banks (LISA, RowClone PSM), RowHammer, limitations.
- **§6, Table 2:** gem5 model, DDR4-2400, 1 channel, 1 rank, 16 banks, 8 kB row; SIMDRAM:1/4/16 = 1/4/16 compute banks.
- **§7:** Throughput (Fig 9), energy (Fig 10), kernels (Fig 11), DualityCache (Fig 12), reliability (Table 3), data movement (Fig 13), transposition (Fig 14), area (§7.8).

**Results (§7, numbers from the paper):**
- **Throughput (§7.1, Fig 9, 32-bit elements, 64M-element arrays):** vs. CPU/GPU, SIMDRAM is 5.5×/0.4× (1 bank), 22.0×/1.5× (4 banks), 88.0×/5.8× (16 banks), averaged over 16 operations. SIMDRAM:1 is 2.0× Ambit. SIMDRAM:16 is 5.7× (9.3×) the GPU on linear (logarithmic) ops; 83× (189×) the CPU and 45.2× (19.9×) Ambit. CPU and GPU still win on multiplication and division (quadratic in n).
- **Energy (§7.2, Fig 10):** 257× CPU, 31× GPU, 2.6× Ambit energy efficiency (throughput per watt), averaged over 16 ops. Same for 1, 4, 16 banks (power and throughput both scale with banks).
- **Kernels (§7.3, Fig 11):** SIMDRAM:16 is 21× CPU and 2.1× GPU on average over 7 kernels (max 65× / 5.4× on BitWeaving). SIMDRAM:1 is 2.5× Ambit (max 4.8× on TPC-H) and 2.9× CPU. SIMDRAM:16 beats the GPU by 1.03× (kNN) and 2.5× (TPC-H) even though they use multiplication.
- **DualityCache (§7.4, Fig 12):** SIMDRAM:16 beats DualityCache:Realistic by 52.9×, 52.4×, 1.8×, 2.1× (add, sub, mul, div). Energy: +60% vs. DualityCache:Ideal, 600× less vs. DualityCache:Realistic.
- **Reliability (§7.5, Table 3):** TRA and two back-to-back TRAs have 0% failures up to ±5% process variation at 45/32/22 nm; TRA starts failing above 10%. QRA (5-row activation) fails completely at 22 nm.
- **Overheads (§7.6–7.8):** see "Facts our revision needs".

**Limitations / what's left out (be honest):**
- **Simulated.** gem5 + CACTI + SPICE. No silicon. CPU and GPU numbers are measured on real machines.
- **No absolute DRAM timing or per-command energy is printed.** The paper gives command *counts* (Table 5) but not tRAS/tRP or ns/pJ per AAP. Those come from Ambit [131] and the DDR4-2400 model.
- **Integer and fixed point only** (§5.6). No floating point.
- **No data shuffling across bitlines** (§5.6): no reductions across columns without extra shift hardware.
- **One subarray per bank computes in the evaluation.** Subarray-level parallelism is left as future work (footnote 5); concurrent different operations in different subarrays need new synchronization (§5.6).
- **Programmer rewrites code by hand** (§5.2). No compiler.
- **CNN kernels are XNOR-Net (binarized) versions** (App. D), not 8-bit multiply-accumulate CNNs.
- **Text inconsistency in §3.1:** it says the B-group "contains six regular rows, called T0, T1, T2, and T3" (four names) plus two DCC rows. §4.2.2 and App. B say six compute rows in total (T0–T3 + DCC0, DCC1). Read it as 4 + 2 = 6.

## Figure / table guide
Figure images: `Figures/Figure_NN.png`. Tables: text copy only.

| Item | Where | What it shows |
|---|---|---|
| Fig 1 | §2.1, p.3 | DRAM organization: processor + memory controller, channel, rank/chips, bank of subarrays, cell (access transistor + capacitor), sense amplifier with bitline and negated bitline |
| Fig 2 | §3.1, p.4 | SIMDRAM (= Ambit) subarray: regular row decoder for 1006 D-group rows + C-group C0, C1; small B-group decoder for T0–T3, DCC0/DCC0-bar, DCC1/DCC1-bar; sense amplifiers |
| Fig 3 | §3.2, p.5 | (a) Steps 1–2: AND/OR/NOT circuit → MAJ/NOT → µProgram (AAP B6,B16; AP B15; AP B14; AAP B19; done) stored in memory, new bbop instruction. (b) Step 3: application calls bbop_new → control unit in memory controller runs the µProgram → result in memory |
| Fig 4 | §3.3, p.5 | 4-bit elements: (a) horizontal layout (one element per row piece); (b) vertical layout (one element per column, MSB at top, LSB at bottom) |
| Fig 5 | §4.2, p.6 | Full addition: (a) optimized MIG with 3 MAJ nodes in 2 levels; (b) row allocation table (A→DCC0, B→T1, Cin→T0 …); (c) 13-line µProgram, loop body lines 2–9, loop control lines 10–11 |
| Fig 6 | §4.2.1, p.6 | (a) µOp formats (16 bits; 3-bit opcode, 5-bit µReg fields, 8-bit increment) and opcode table 000–111. (b) µRegisters B0–B31 and what row address each holds |
| Fig 7 | §4.3, p.8 | Control unit: bbop FIFO, µProgram Scratchpad (rows of µOp 0…63; bus labels 1024 and 16), µOp Memory (µOp 0…63), µPC, Loop Counter, µRegister Addressing Unit, µRegister File, µOp Processing FSM → AAP/AP to memory controller; circled steps 1–7 |
| Table 1 | §5.2, p.10 | ISA: bbop_trsp_init, 1-input bbop_op, 2-input bbop_op, bbop_if_else |
| Fig 8 | §5.1, p.9 | Transposition unit: Object Tracker, horizontal→vertical and vertical→horizontal transpose buffers, Store Unit, Fetch Unit, LLC read/writeback paths (steps 1–9) |
| Listing 1 | §5.2, p.10 | C loop with if/else vs. the same code with bbop_trsp_init, bbop_add, bbop_sub, bbop_greater, bbop_if_else |
| Table 2 | §6, p.11 | Skylake CPU, Titan V GPU, and Ambit/SIMDRAM gem5 configs (DDR4-2400, 1 ch, 1 rank, 16 banks, 8 kB row, FR-FCFS) |
| Fig 9 | §7.1, p.12 | Throughput of 16 ops normalized to CPU (log), GPU/Ambit/SIMDRAM:1/4/16; CPU absolute GOps/s printed in each panel; right: class averages vs. element size 8–64 |
| Fig 10 | §7.2, p.13 | Same layout for throughput per watt; CPU absolute value printed per panel |
| Fig 11 | §7.3, p.13 | Speedup over CPU on BitWeaving, TPC-H, kNN, LeNET, VGG-13, VGG-16, brightness, GMean; clipped bars labeled (24, 65, 16, 40, 18, 31, 50, 21) |
| Fig 12 | §7.4, p.13 | Latency (ns, log) and energy (pJ, log) for 64M add/sub/mul/div at 8–64 bits: DualityCache:Ideal, DualityCache:Realistic, SIMDRAM:16 |
| Table 3 | §7.5, p.14 | TRA, TRAb2b and QRA failure % at ±0/5/10/20% variation, 45/32/22 nm |
| Fig 13 | §7.6, p.14 | Violin plots of worst-case data-movement latency overhead vs. element size: intra-bank (LISA, up to ~1.6%) and inter-bank (RowClone PSM, up to ~70%) |
| Fig 14 | §7.7, p.15 | Worst-case transposition latency in ns (bars, ~16 / ~38 / ~78 / ~160 ns for 8/16/32/64-bit, read off the plot) and overhead distribution (up to ~39%) |
| Table 4 | App. A, p.19 | MIG transformation rules: Commutativity, Majority, Associativity, Distributivity, Inverter propagation, Relevance, Complementary associativity (from [7]) |
| Fig 15 | App. A, p.19 | Step-by-step rewrite of full addition from AND/OR (a) through 6-MAJ naive MIG (b) to 3-MAJ MIG (j) |
| Table 5 | App. C, p.21 | AAP/AP count formulas, scaling class and semantics for all 16 operations |

**Configuration names in results:** `SIMDRAM:X` = X banks of the 16 in one channel can compute (X = 1, 4, 16). `Ambit` = Ambit on gem5, one bank, same vertical layout, AND/OR/NOT implementations. `Titan V GPU` / `CPU` = real machines. `DualityCache:Ideal` = all data already in a 35 MB cache; `DualityCache:Realistic` = includes DRAM→cache movement (45 MB input). `TRAb2b` = two back-to-back TRAs. Kernels: BitWeaving and TPC-H query 1 (databases), LeNET-5 / VGG-13 / VGG-16 (XNOR-Net), kNN (MNIST, 8-bit), brightness (image).

## Plain-language glossary
- **Processing-using-DRAM (PuD / PuM):** the DRAM arrays themselves do the computing, using how cells and sense amplifiers behave.
- **Processing-near-memory:** logic placed beside memory (e.g., in a 3D-stack logic layer), not in the cells.
- **Channel / rank / bank / subarray / row / column:** DRAM's levels: a bus to the controller / a set of chips working together / an independent block that can work in parallel / a 2D slice of a bank with its own sense amplifiers / one wordline of cells / one bitline position.
- **Mat:** a sub-tile of a subarray. *Not used in this paper.*
- **Bitline / wordline:** the wire down a column / the wire across a row.
- **Sense amplifier / row buffer:** circuit that reads and holds an opened row; all sense amps of a subarray form the row buffer.
- **ACTIVATE / PRECHARGE:** open a row into the row buffer / close it and reset the bitlines.
- **RowClone:** copy one row to another in the same subarray by activating source then destination.
- **AAP:** ACTIVATE-ACTIVATE-PRECHARGE. A row copy. Also used to copy into several B-group rows at once.
- **TRA (triple-row activation):** open three rows at once; each bitline settles to the majority of the three bits.
- **AP:** TRA + PRECHARGE. Computes MAJ and writes it into all three rows.
- **QRA:** quintuple (5-row) activation used by some prior work. Less reliable.
- **MAJ (majority):** outputs 1 if at least 2 of 3 inputs are 1. MAJ(A,B,0)=AND, MAJ(A,B,1)=OR.
- **DCC (dual-contact cell):** a cell with two transistors, one to each side of the sense amplifier, so the row can give its value or its inverse (NOT).
- **D-group / C-group / B-group:** data rows / constant 0 and 1 rows / compute rows reachable by the special decoder.
- **Compute rows:** T0–T3, DCC0, DCC1 (six rows).
- **Vertical (bit-serial) layout:** all bits of one value go down one column; one row = one bit position of many values.
- **Bit-serial / SIMD lane:** handle one bit position per step, but across every column at once; each column is one lane.
- **AOIG:** AND-OR-Inverter Graph, a circuit drawn with AND/OR nodes and inverted edges.
- **MIG:** Majority-Inverter Graph, the same with 3-input MAJ nodes.
- **µProgram / µOp:** the stored command list for one operation / one 16-bit entry in it (AAP, AP, addi, subi, comp, module, bnez, done).
- **µRegister:** one of 32 control-unit registers (B0–B31); B0–B17 name compute/constant row addresses.
- **bbop:** "bulk bitwise operation" CPU instruction (from Ambit) that starts a SIMDRAM operation.
- **Control unit:** logic in the memory controller that runs µPrograms.
- **Transposition unit / Object Tracker:** hardware between LLC and memory controller that flips data between horizontal and vertical layouts / its table of SIMDRAM objects.
- **SIMDRAM object slice:** n cache lines that together hold all n bits of 512 elements (64 B line).
- **Bank-level parallelism (BLP):** several banks of one channel working at the same time.
- **Subarray-level parallelism (SALP):** several subarrays of one bank working at the same time. Not used here.
- **LISA:** a mechanism to copy rows between neighboring subarrays of one bank.
- **RowClone PSM (pipelined serial mode):** copy between banks over the internal DRAM bus.
- **FR-FCFS:** first-ready, first-come-first-serve memory scheduling.
- **gem5 / CACTI / SPICE:** CPU+memory simulator / memory area-energy model / circuit simulator.
- **Process variation:** chip-to-chip differences in transistor and capacitor values.
- **RowHammer:** errors caused by activating a row many times; a security concern for heavy-activation designs.
- **XNOR-Net:** neural network with binary weights/activations, where multiply becomes XNOR + bitcount.

## Facts our revision needs

Context: COMPASS maps DNN layers onto SIM-DRAM subarrays with 256×256 processing elements using bit-serial in-DRAM arithmetic. Reviewer 2.7 asks about "SIMDRAM ISA and bank organization; channels; command interleaving". Every hardware number needs a citation in `dram.sources.md`. Below, **"stated"** means printed in this paper; **"not stated"** means the paper does not give it (cite elsewhere or mark as our assumption).

### 1. ISA (§5.2, Table 1, p.10)
Three types of CPU instructions. Array-based model: `src`, `src_1`, `src_2`, `dst` are arrays; `size` = number of elements; `n` = bits per element; `select` = predicate (mask) array.

| Type | Format (Table 1, exact) | Meaning |
|---|---|---|
| Initialization | `bbop_trsp_init address, size, n` | Marks a malloc'd object as a SIMDRAM object; OS puts base physical address, total size and element size in the Object Tracker (§5.1) |
| 1-input operation | `bbop_op dst, src, size, n` | e.g., bitcount, ReLU |
| 2-input operation | `bbop_op dst, src_1, src_2, size, n` | e.g., addition, division, equal, maximum |
| Predication | `bbop_if_else dst, src_1, src_2, select, size, n` | Multiplexer: dst = sel ? src_1 : src_2 |

- `bbop_op` is the opcode of the SIMDRAM operation; each operation has its own bbop (§4.3). The bbop instruction was introduced by Ambit [131] (§4.3).
- Listing 1 uses `bbop_add`, `bbop_sub`, `bbop_greater`, `bbop_if_else`.
- Opcode space: 389 unused x86 opcodes in AVX/SSE alone (§5.2, citing [97, 98]).
- Only the µProgram address goes in the binary; there is no CPU instruction per AAP (§4.2.3, "Benefits of the µProgram abstraction").
- Virtual addresses are translated by the normal TLB; SIMDRAM works on physical addresses (§5.3).

### 2. µOps, µRegisters, µProgram (§4.2.1, Fig 6, p.6)
- **µOp = 16 bits, 3-bit opcode** (Fig 6a):

| Opcode | Mnemonic | Type | Fields after the 3-bit op |
|---|---|---|---|
| 000 | AAP | Row copy | µReg dst (5) + µReg src (5) |
| 001 | AP | Majority | µReg (5) |
| 010 | addi | Arithmetic | µReg (5) + # incr. (8) |
| 011 | subi | Arithmetic | same |
| 100 | comp | Arithmetic | same |
| 101 | module | Arithmetic | same |
| 110 | bnez | Control | (op only shown) |
| 111 | done | Control | (op only shown) |

- **32 µRegisters B0–B31** (Fig 6b): B0–B3 = T0–T3; B4–B7 = DCC0, DCC0-bar, DCC1, DCC1-bar; B8–B15 = multi-row addresses (B8 DCC0-bar,T0; B9 DCC1-bar,T1; B10 T2,T3; B11 T0,T3; B12 T0,T1,T2; B13 T0,T1,T3; B14 DCC0,T1,T3; B15 DCC1,T0,T2); B16 C0; B17 C1; B18–B20 input addresses; B21 output address; B22 element size; B23–B31 general-purpose. B0–B17 map to DRAM rows; B18–B31 are in the µRegister File (§4.3).
- **µProgram size:** max 128 bytes; largest is division with 56 µOps × 2 B = 112 B (footnote 2, p.7).
- **µProgram Memory** is a reserved DRAM region holding all µPrograms (§4.3).
- **Full-addition µProgram (Fig 5c):** `AAP B6,B16` (DCC1 ← C0, carry-in = 0); loop: `AAP B8,B18`; `AAP B12,B19`; `AAP B3,B6`; `AP B15`; `AP B14`; `AAP B0,B7`; `AAP B1,B18`; `AAP B21,B13`; `subi B22,#1`; `bnez B22,Loop`; `done`. 8 AAP/APs per bit + 1 → 8n+1 (matches Table 5).
- **Coalescing (§4.2.3):** Case 1: several AAPs from the same source become one AAP to a multi-row address (e.g., B10 copies into T2 and T3 at once). Case 2: AP followed by an AAP whose destination is one of the AP rows becomes one AAP (the first ACTIVATE does the TRA).
- **Carry between bits** stays in a B-group row; no shift circuit (§4.2.3).

### 3. Control unit (§4.3, Fig 7, §7.8)
- Part of the memory controller; transparent to the programmer.
- 9 parts: bbop FIFO, µProgram Memory (in DRAM), µProgram Scratchpad, µOp Memory, µRegister Addressing Unit, µRegister File, Loop Counter, µOp Processing FSM, µPC.
- **Sizes (§7.8):** bbop FIFO 2 kB (holds up to 1024 bbops); µProgram Scratchpad 2 kB (16 µPrograms × 128 B); µOp Memory 128 B (Fig 7 shows µOp 0…63). Area **0.04 mm²** (CACTI, 22 nm).
- **Execution (§4.3):** bbops are executed **one at a time** from the FIFO in 4 stages: (1) decode bbop: set scratchpad index to the opcode, write loop count = elements ÷ elements per DRAM row into the Loop Counter, write base source/destination addresses and element size to the Addressing Unit; (2) copy the µProgram to µOp Memory; (3) fetch/decode µOp, get row addresses or register values; (4) execute: command-sequence µOps go to the **memory controller's request queue**; on `done`, decrement the Loop Counter, shift base addresses by **n rows** (footnote 3) and restart, or finish and take the next bbop.
- The µProgram is repeated i = (number of elements) / (elements per DRAM row) times (§4.3).

### 4. How operations become MAJ/NOT and AAP/AP (§2.2, §4.1–4.2, App. A–C)
- AND/OR/NOT circuit → naive MIG (each AND/OR → MAJ with a 0/1 input) → greedy rewrite with rules of Table 4 (node reduction M L→R, D R→L; reshaping M R→L, D L→R, R, A, CA), repeated a predefined number of times (App. A).
- Full adder: 6 MAJ (Ambit-style) → 3 MAJ (App. A, Fig 15).
- Row allocation (App. B, Algorithm 1): free lists {T0,T1,T2,T3} and {DCC0,DCC1}; negated inputs go to DCC rows; when rows run out a new "phase" starts and rows are reused.
- **Command counts per operation (Table 5, App. C, n = bits per element), exact:**

| Operation | # AAPs/APs | Class |
|---|---|---|
| abs | 10n − 2 | Linear |
| addition | 8n + 1 | Linear |
| bitcount | Ω = 8n − 8·log2(n+1); O = 8n | Linear |
| division | 8n² + 12n | Quadratic |
| max | 10n + 2 | Linear |
| min | 10n + 2 | Linear |
| multiplication | 11n² − 5n − 1 | Quadratic |
| ReLU | 3n + ((n − 1) mod 2) | Linear |
| subtraction | 8n + 1 | Linear |
| if_else | 7n | Linear |
| and_reduction | 5⌊n/2⌋ + 2 | Logarithmic |
| or_reduction | 5⌊n/2⌋ + 2 | Logarithmic |
| xor_reduction | 6⌊n/2⌋ + 1 | Logarithmic |
| equal | 4n + 3 | Linear |
| greater | 3n + 2 | Linear |
| greater_equal | 3n + 2 | Linear |

- **Worked counts (our arithmetic from Table 5, not printed in the paper):** addition n=8: 65; n=16: 129; n=32: 257. Multiplication n=8: 663; n=16: 2735; n=32: 11103. Division n=8: 608. ReLU n=8: 25.
- **Note:** Table 5 lumps AAPs and APs together; the paper does not split the count into AAP vs. AP.

### 5. Latency and energy per command and per operation
- **Per-AAP / per-AP latency: not stated.** No tRAS, tRP, tRCD, tRC or ns value appears anywhere in the paper. The model is gem5 with DDR4-2400 (Table 2); AAP/AP come from Ambit [131] and RowClone [130]. Cite Ambit for AAP/AP latency.
- **Per-AAP / per-AP energy: not stated as a number.** Method (§7.2): CACTI [102], plus Ambit's observation that **each additional simultaneously activated row adds 22% energy** (citing [131]).
- **Energy per bit, in-DRAM computation: 13.3 nJ/bit** (§7.4, citing [101, 147]: Micron TN-41-01 DDR3 power note and Vogelsang MICRO'10). Cache computation: 60.1 nJ/bit [29]. A DRAM access costs 650× the energy-per-bit of a DualityCache operation (§7.4, [29, 38]). These are printed as given; the paper does not explain the unit further.
- **Absolute per-operation latency/energy:** only as log-scale bars in Fig 12 (64M ops, SIMDRAM:16) and as normalized ratios in Figs 9–10. No table of ns or pJ per op.
- **CPU baseline absolute values printed in Fig 9 (GOps/s, 32-bit):** abs 3.1, addition 3.2, bitcount 1.6, equal 3.3, greater 3.7, greater_equal 3.7, if_else 1.2, max 2.4, min 2.2, ReLU 3.1, subtraction 2.7, and_red 2.3, or_red 2.1, xor_red 2.1, division 1.3, multiplication 2.3.
- **CPU throughput per watt printed in Fig 10 (unit not printed):** abs 0.31, addition 0.26, bitcount 0.16, equal 0.28, greater 0.31, greater_equal 0.31, if_else 0.10, max 0.19, min 0.19, ReLU 0.23, subtraction 0.22, and_red 0.24, or_red 0.22, xor_red 0.45, division 0.10, multiplication 0.20.

### 6. DRAM configuration used (Table 2, §3.1, §5.4, §6)
- **Evaluated memory:** DDR4-2400, **1 channel, 1 rank, 16 banks**; memory controller with **8 kB row size**, FR-FCFS scheduling (Table 2). gem5 system emulation, 1-core x86 out-of-order 4 GHz host.
- **Subarray:** **1024 rows** ("typical", §3.1) = **1006 D-group + 2 C-group + 16 B-group** row addresses. **6 compute rows** (T0–T3, DCC0, DCC1). C0 = all 0, C1 = all 1.
- **Row size / lanes:** 8 kB row buffer = **65,536 SIMD lanes** per bank (§6). 16 banks = 16 × 65,536 lanes.
- **Subarray capacity:** 1024 rows × 8 kB = 8 MB (§5.4, "can only store 8 MB of data").
- **Subarrays per bank: not stated** for the evaluated system. §2.1 only gives a generic range (64–128 per bank), plus 8–16 banks, 512–1024 rows, 2–8 kB columns, citing [67, 83, 84].
- **Timing parameters (tRAS, tRP, tRCD, tFAW, tRRD): not stated.**
- **Mats / sub-subarray tiles: not mentioned anywhere.** The paper treats the whole 8 kB row as one SIMD vector. **No 256-row or 256-column granularity is mentioned.** Our 256×256 PE tile is our own modeling choice, not from SIMDRAM.
- **Main memory of the CPU baseline** (not SIMDRAM): 32 GB DDR4-2400, 4 channels, 4 ranks (Table 2).

### 7. Parallelism, lockstep, channels, command interleaving
- **Within a row:** one AAP/AP acts on every bitline of the activated rows at once, so all 65,536 columns of a bank's row compute together (§3.3, §6).
- **Across banks (§6):** SIMDRAM:1/4/16 = 1/4/16 of the 16 banks of one channel compute. "The memory controller can issue commands to different banks (one-per-cycle) on the same channel such that banks can operate in parallel." SIMDRAM needs no extra changes for this (bank-level parallelism).
- **Across subarrays in a bank:** **not used.** Footnote 5: capability "can be further increased by enabling and exploiting subarray-level parallelism in each bank". §5.6: concurrent distinct operations in different subarrays "would require" new synchronization primitives.
- **Across channels/ranks:** only 1 channel and 1 rank evaluated; nothing said about multi-channel SIMDRAM.
- **Lockstep:** the paper never uses the word. What it does say: one bbop runs at a time (§4.3), its µProgram is one command stream, and banks run in parallel via per-bank commands issued one per cycle. It does **not** say whether the same command is broadcast to all banks or how commands for different banks are interleaved beyond "one-per-cycle".
- **Power / tFAW limits on parallel activations: not stated.** The only power statement: throughput and power both grow in proportion to bank count, so throughput per watt is the same for 1, 4, 16 banks (§7.2).

### 8. Data layout and transposition (§3.3, §5.1, §7.7, §7.8)
- Vertical layout: bit i of an element in row i of an n-row group; source and destination operands sit in the same columns (§1, §3.3). Regular data stays horizontal.
- Transposition unit between LLC and memory controller. SIMDRAM object slice = n cache lines = bits of 512 elements (64 B line) (§5.1). Each transpose buffer transposes one cache line per cycle (§5.1).
- Sizes (§7.8): Object Tracker 8 kB fully associative, 64-bit line, 1024 entries (19-bit base address, 32-bit size, 6-bit element size); two transpose buffers of 4 kB each (64-bit × 64 B). Area **0.06 mm²**.
- Overhead (§7.7): worst case, data starts in cache. SIMDRAM:1 7.1% average latency overhead (SIMDRAM:16 44.6%); min 0.03% (0.55%) for 64-bit multiplication; max 38.9% (91.1%) for 8-bit AND/OR-reduction. Transposition latency grows 9.7× from 8-bit to 64-bit. With transposition, SIMDRAM:1 (16) is still 4.0× and 0.24× (20.0× and 1.4×) the CPU and GPU. Transposition of one subarray overlaps with compute in another.

### 9. RowClone / in-DRAM copy usage and costs
- AAP = RowClone in-subarray copy (§2.2.1); it is SIMDRAM's row-copy µOp and the way inputs reach compute rows; a shift is a row copy (§1).
- Between subarrays of one bank: LISA [21]. Between banks: RowClone PSM [130] (§5.4).
- Worst-case overhead (§7.6, Fig 13, SIMDRAM:1, moving one output): **intra-bank (LISA) 0.39%** average (max 1.52% for 8-bit reduction, min 0.001% for 64-bit multiplication); **inter-bank (RowClone PSM) 17.5%** average (max 68.7% for 8-bit reduction, min 0.03% for 64-bit multiplication).
- Absolute LISA/PSM latency in ns: not stated.

### 10. Area (§7.8)
- DRAM side: same as Ambit, **<1% of a commodity DRAM chip** (citing [131]). SIMDRAM adds nothing to DRAM beyond Ambit.
- Controller side: control unit 0.04 mm² + transposition unit 0.06 mm² = **0.2% of an Intel Xeon E5-2697 v3 die** (CACTI, 22 nm).
- For comparison: DualityCache 3.5% of a high-end CPU; a DualityCache-style crossbar in DRAM would be 9× the subarray area (§7.4, §8).

### 11. Reliability (§7.5, Table 3)
- SPICE, Rambus 55 nm DRAM model scaled by ITRS with PTM transistor models; 10^4 Monte-Carlo iterations per point.
- TRA failure % at ±0/5/10/20% variation: 45 nm 0/0/0.02/3.01; 32 nm 0/0/0.35/3.90; 22 nm 0/0/0.42/4.50. TRAb2b: 45 nm 0/0/0.04/5.93; 32 nm 0/0/0.69/7.64; 22 nm 0/0/0.84/8.83. QRA: 45 nm 0/0/0.35/6.54; 32 nm 0/0.42/6.33/11.52; 22 nm "error" (does not work).

### Parameter table

| Parameter | Value | Section/Table | Usable for our dram.sources.md |
|---|---|---|---|
| DRAM standard (evaluated) | DDR4-2400 | Table 2 | Yes |
| Channels (evaluated) | 1 | Table 2 | Yes |
| Ranks (evaluated) | 1 | Table 2 | Yes |
| Banks per channel | 16 | Table 2, §6 | Yes |
| Compute-capable banks | 1, 4 or 16 (SIMDRAM:1/4/16) | §6 | Yes |
| Row size (row buffer) | 8 kB | Table 2, §6 | Yes |
| SIMD lanes per bank | 65,536 | §6 | Yes |
| SIMD lanes, 16 banks | 16 × 65,536 | §6 | Yes |
| Rows per subarray | 1024 ("typical") | §3.1 | Yes |
| D-group rows | 1006 | §3.1, Fig 2 | Yes |
| C-group rows | 2 (C0 all-0, C1 all-1) | §3.1 | Yes |
| B-group row addresses | 16 | §3.1, Fig 6b (B0–B15) | Yes |
| Compute rows | 6 (T0–T3, DCC0, DCC1) | §4.2.2, App. B | Yes (note §3.1 wording "six regular rows") |
| Rows opened per MAJ | 3 (TRA) | §2.2.3, §3.1 | Yes |
| Subarray capacity | 8 MB (1024 rows × 8 kB) | §5.4 | Yes |
| Subarrays per bank | 64–128 (generic range, not the evaluated config) | §2.1 | Only as a generic range; better cite [67, 83, 84] or a DDR4 source |
| Rows per subarray (generic) | 512–1024 | §2.1 | Generic range only |
| Mats per subarray | Not stated | — | No |
| 256-row / 256-column tile | Not stated | — | No (our modeling choice) |
| tRAS / tRP / tRCD / tFAW | Not stated | — | No (use DDR4-2400 datasheet / Ambit) |
| AAP latency | Not stated | — | No (cite Ambit [131]) |
| AP latency | Not stated | — | No (cite Ambit [131]) |
| AAP / AP energy | Not stated as a number; CACTI + 22% per extra activated row | §7.2 | Method only; number from Ambit/CACTI |
| Extra energy per additional simultaneous row activation | +22% | §7.2 (from [131]) | Yes (secondary; primary is Ambit) |
| In-DRAM computation energy per bit | 13.3 nJ/bit | §7.4 (from [101, 147]) | Yes, as quoted |
| Addition cost | 8n + 1 AAP/APs | Table 5 | Yes |
| Subtraction cost | 8n + 1 AAP/APs | Table 5 | Yes |
| Multiplication cost | 11n² − 5n − 1 AAP/APs | Table 5 | Yes |
| Division cost | 8n² + 12n AAP/APs | Table 5 | Yes |
| ReLU cost | 3n + ((n − 1) mod 2) AAP/APs | Table 5 | Yes |
| max / min cost | 10n + 2 AAP/APs | Table 5 | Yes |
| bitcount cost | 8n − 8 log2(n+1) (Ω), 8n (O) | Table 5 | Yes |
| Element sizes supported | 8, 16, 32, 64 bits | §4.4 | Yes |
| Number types | Integer and fixed point only | §5.6 | Yes |
| µOp width | 16 bits, 3-bit opcode, 5-bit µReg fields, 8-bit increment | Fig 6a | Yes |
| µOp types | AAP, AP, addi, subi, comp, module, bnez, done | Fig 6a | Yes |
| µRegisters | 32 (B0–B31) | Fig 6b | Yes |
| Max µProgram size | 128 B (division: 56 µOps, 112 B) | Footnote 2 | Yes |
| bbop FIFO | 2 kB, up to 1024 bbops | §7.8 | Yes |
| µProgram Scratchpad | 2 kB (16 × 128 B) | §7.8 | Yes |
| µOp Memory | 128 B (64 µOps) | §7.8, Fig 7 | Yes |
| Control unit area | 0.04 mm² (CACTI, 22 nm) | §7.8 | Yes |
| Object Tracker | 8 kB, fully assoc., 1024 entries | §7.8 | Yes |
| Transpose buffers | 2 × 4 kB | §7.8 | Yes |
| Transposition unit area | 0.06 mm² | §7.8 | Yes |
| Controller-side area | 0.2% of Xeon E5-2697 v3 die | §7.8 | Yes |
| DRAM-side area | <1% of DRAM chip (Ambit) | §7.8 (from [131]) | Yes (primary: Ambit) |
| bbop issue | One bbop at a time, FIFO order | §4.3 | Yes |
| Bank command issue | One command per cycle to different banks, banks in parallel | §6 | Yes |
| Subarray-level parallelism | Not used (future work) | Footnote 5, §5.6 | Yes (as a stated limit) |
| Power / tFAW limit on parallel banks | Not stated | — | No |
| Lockstep across banks/subarrays | Not stated | — | No |
| Intra-bank move (LISA) overhead | 0.39% avg (max 1.52%) | §7.6 | Yes |
| Inter-bank move (RowClone PSM) overhead | 17.5% avg (max 68.7%) | §7.6 | Yes |
| Transposition overhead | 7.1% (1 bank), 44.6% (16 banks) avg | §7.7 | Yes |
| TRA reliability | 0% failure up to ±5% variation (45/32/22 nm) | §7.5, Table 3 | Yes |
| Host model | gem5 SE, 1-core x86 OoO 4 GHz, 32 kB L1, 256 kB L2 | Table 2 | Yes |
