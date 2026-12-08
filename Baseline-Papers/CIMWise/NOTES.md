# CIMWise — notes

Page references are to the local PDF (8 pages, IEEE Xplore copy). The PDF prints no proceedings page numbers. Table I and Figs. 8–9 are garbled in paper_text.txt, so they were read from renders of PDF p.6–7.

## (a) Citation + DOI
Bo Mai\*, Jin Wang\*, Zhen Zhai, Liang Zhang, Yufu Zhang, Longyang Lin (\* equal contribution; corresponding author Longyang Lin). School of Microelectronics, Southern University of Science and Technology, Shenzhen, China. "CIMWise: An IREE-based End-to-End AI Compiler with Auto-Tuning for CIM Processors." In *2025 IEEE/ACM International Conference on Computer Aided Design (ICCAD)*. Page numbers are not shown. DOI: 10.1109/ICCAD66269.2025.11240989. The DOI and venue are checked against the header on PDF p.1.

## (b) Baselines it compares against
**1. Prior CIM compilers (Fig. 9b, §V-B-3, PDF p.6–7).** Paper: "two representative prior works in CIM compilation: CIM-MLC [12] and PIMCOMP [11]". Both are evaluated "on the same AdaPIM architecture for a fair comparison".
- [12] S. Qu, S. Zhao, B. Li, Y. He, X. Cai, L. Zhang, Y. Wang. "CIM-MLC: A Multi-level Compilation Stack for Computing-In-Memory Accelerators." ASPLOS '24 (Vol. 2), pp. 185–200, 2024.
- [11] X. Sun, X. Wang, W. Li, L. Wang, Y. Han, X. Chen. "PIMCOMP: A Universal Compilation Framework for Crossbar-based PIM DNN Accelerators." DAC 2023, pp. 1–6.
- The paper does not say whether these were run from their public code or re-implemented inside CIMWise's cost model.

Headline results "across our six benchmarks" (PDF p.7):
- **vs. CIM-MLC:**
  - DRAM accesses: about −48%.
  - SRAM accesses: −54%.
  - Energy: **−58%**.
  - Latency: **−19%**.
- **vs. PIMCOMP:**
  - DRAM and SRAM traffic: about −33%.
  - Energy: **−34%**.
  - Performance: **+8%**.
- The abstract repeats "up to a 58% reduction in energy consumption and a 19% decrease in latency compared to prior CIM compilers". The body calls these figures "across" the benchmarks and the abstract calls them "up to"; the paper does not say whether they are averages.

Per-benchmark normalized bars in Fig. 9b, CIMWise vs. CIM-MLC (= 1.00×):
- Energy: Bertbase512 0.65×, Bertbase1024 0.60×, Bertlarge1024 0.32×, VGG19 0.12×, Resnet34 0.26×, Resnet50 0.54×.
- Latency: 0.92×, 0.91×, 0.88×, 0.66×, 0.65×, 0.74×.

**2. Each platform's "native compiler" (Fig. 9a, §V-B-2, PDF p.6–7).** Paper: "compare its performance against each platform's native compiler". This is the bar labeled "Base".
- No citation is given for the native compilers, and the paper does not define what "Base" does.
- The setup is BERT-Base, sequence 1024, on AdaPIM [10], ISAAC [1] and PUMA [2].
- Method-space search alone cuts latency by 9% (AdaPIM), 32% (ISAAC) and 15% (PUMA).
- Adding scheduling and buffer search cuts energy:
  - AdaPIM: from 0.82× to 0.59×.
  - ISAAC: from 0.61× to 0.56×.
  - PUMA: from 0.54× to 0.37×.
- **Chip measurement on AdaPIM** (Fig. 9a, red line): energy is 1.00×, 0.75× and 0.48× for Base, +Method and +Method+Schedule+Buffer. The paper only claims that simulation and measurement show "consistent growth trends".

**3. Search-space sensitivity (Fig. 8, §V-B-1, PDF p.6–7), one AdaPIM layer:**
- EDP fluctuates by up to 48% across methods.
- Hamiltonian tile orders give 0.63× to 0.92× EDP relative to IS order, a spread of up to 37%.
- Buffer allocation alone swings EDP by 63%.

## (c) Target hardware
**Class:** CIM processors. The paper uses an abstraction with DRAM, an SRAM global buffer, a control unit, and CIM cores each made of CIM banks (Fig. 1, §II-A, PDF p.2). The targets are digital SRAM CIM (AdaPIM) and ReRAM crossbar CIM (ISAAC, PUMA, 2 bit/cell).

**Table I configs (PDF p.6):**

| Platform | CIM bank | Banks/core | Cores | Global buffer | SRAM banks | Bank capacity | Mapping |
|---|---|---|---|---|---|---|---|
| AdaPIM [10] | 64×256 | 9 | 4 | 288 KB | 36 | 256×32 B | Direct mapping |
| ISAAC [1] | 128×128 (2 bit/cell) | 8 | 12 | 320 KB | 320 | 1024 B | Img2col |
| PUMA [2] | 128×128 (2 bit/cell) | 2 | 8 | 320 KB | 320 | 1024 B | Img2col |

**Cited hardware:**
- [10] J. Wang et al., "A 22nm 29.3TOPS/W end-to-end CIM-utilization-aware accelerator with reconfigurable 4D-CIM mapping and adaptive feature reuse for diverse CNNs and transformers," CICC 2025.
- [1] Shafiee et al., "ISAAC," ISCA 2016.
- [2] Ankit et al., "PUMA," ASPLOS 2019.

**Modeling assumptions:** control-unit capacity and interconnect bandwidth are "idealized", and the on-chip SRAM buffer is "deliberately" enlarged to expose scheduling effects (PDF p.5).

**AdaPIM chip (Fig. 6, PDF p.6):**
- 22 nm CMOS, 6.58 mm², digital SRAM CIM, 72 KB.
- INT4, INT8 and INT16; 84–536 MHz.
- 8.80 TOPS, 1.34 TOPS/mm², 63.9 TOPS/W.
- The 63.9 TOPS/W in Fig. 6 differs from the 29.3 TOPS/W in the title of reference [10]. The paper does not explain the difference.
- Measurement setup (Fig. 7): CIMWise produces an LLVM ELF that runs on an FPGA host (Xilinx SDK, CPU core on the FPGA, DDR) driving a test PCB with the chip.

**Cost model (§III-C, PDF p.4):**
- An analytical model plus a configurable SRAM behavioral model (bump-pointer allocation, multi-bank striping, FIFO eviction, partial writes, defragmentation).
- Energy = E_CIM × MACs + E_SRAM × SRAM accesses + E_DRAM × DRAM accesses.
- Latency per tile = d_weight + d_mac, with ping-pong overlap given by Eq. 6.
- The per-access energy values and the technology numbers used for ISAAC and PUMA are not stated. They are described only as "configurable by user-defined inputs".

## (d) Search method and objective
**Method:** a **two-stage (nested) simulated annealing** (§III-D, PDF p.4).
- The outer SA searches the "method" space.
- The inner SA searches tile execution order and buffer allocation. Its moves are random perturbations of the tile permutation and tweaks to the buffer split, and each move is evaluated by the simulator.
- Rationale given: no analytical gradients, and the risk of local optima.

**Search spaces** (§III-B, PDF p.3–4):
- **Method space:** [Chin, Chout, duplicate level, ping-pong mode] (Eq. 1). This covers bank-level IC/OC parallelism, weight duplication over the bus and ping-pong weight loading. Bank-parallelism configs are "exhaustively" enumerated.
- **Scheduling space:** tile execution order over the Chin×Chout tile grid. It includes the input-stationary and output-stationary orders, plus Hamiltonian paths approximated as "perturbed snake-paths" with a tunable perturbation factor.
- **Buffer allocation space:** all (B_in, B_out) with B_in + B_out = N SRAM banks (Eq. 2).
- Each candidate is serialized as the layer shape plus the knobs above (Eq. 3).

**Granularity:** per operator or layer. Graph-level optimization comes from IREE's frontend (§IV, PDF p.5).

**Objectives:** three modes, energy-best, latency-best and EDP-best (PDF p.4). EDP is the "primary evaluation metric" (§V-A-3, PDF p.6).

**Search budget:** not stated. Iterations, temperature schedule and compile time are not given.

**Integration:** IREE/MLIR backend with custom tiling, bufferization and vectorization pipelines. CONV and GEMM bypass vectorization and lower to CIM micro-kernels (§IV, PDF p.5).

## (e) Code availability
Not stated in the paper. The only repository URL is for upstream IREE (github.com/iree-org/iree, ref [18]). A quick web search found no official CIMWise repository; only the IEEE and Crossref records and unrelated IREE forks. Status: none found.

## (f) GPU / CPU numbers reported
None reported. There are no GPU or CPU baselines. The FPGA host's CPU core only controls the AdaPIM chip during measurement (Fig. 7, PDF p.6). The paper does not say which machine ran compilation or search.

## Notes for the survey
- **Workloads** (§V-A-2, Fig. 9b):
  - Bertbase512, Bertbase1024, Bertlarge1024, VGG19, Resnet34, Resnet50, for six benchmarks in total.
  - Per-architecture results (Fig. 9a) use only BERT-Base-1024.
  - Batch size and precision are not stated for the experiments.
- **Metrics:** DRAM and SRAM access counts, energy (mJ), latency (cycles) and EDP.
  - Numbers in the text are normalized ratios, although Fig. 9b has absolute axes.
  - There is a measured-silicon point (AdaPIM), but it shows trend agreement only, with no error figure.
- **Baseline fairness caveats:**
  - CIM-MLC and PIMCOMP are re-targeted to AdaPIM, a chip from the authors' own group, with a CIMWise-specific mapping. How they were run is not described.
  - The SRAM buffer is enlarged and the interconnect is idealized.
  - The "native compiler" baseline in Fig. 9a is undefined.
- **Reproducibility:** no code, no SA budget, and no energy constants. It is mainly useful as a recent (2025) SA-based CIM compiler baseline that names CIM-MLC and PIMCOMP as the state of the art. It also gives an EDP-oriented joint search over parallelism, tile order and buffer split.
