# Interstellar — notes

Page references: "PDF p.N" is the page in the local PDF (15 pages). The printed proceedings page is PDF page + 368, so PDF p.1 is p.369 and PDF p.15 is p.383.

## (a) Citation + DOI
Xuan Yang, Mingyu Gao, Qiaoyi Liu, Jeff Setter, Jing Pu, Ankita Nayak, Steven Bell, Kaidi Cao, Heonjae Ha, Priyanka Raina, Christos Kozyrakis, Mark Horowitz. "Interstellar: Using Halide's Scheduling Language to Analyze DNN Accelerators." In *Proceedings of the Twenty-Fifth International Conference on Architectural Support for Programming Languages and Operating Systems (ASPLOS '20)*, March 16–20, 2020, Lausanne, Switzerland. ACM, pp. 369–383 (15 pages). DOI: 10.1145/3373376.3378514. Checked against the ACM reference format on PDF p.1.
- An earlier version is on arXiv as 1809.04070. These notes use the ASPLOS version only.
- Affiliations: Stanford University. Mingyu Gao is at Tsinghua. Kozyrakis is listed as Stanford and Google.

## (b) Baselines it compares against
Interstellar is mainly a design-space analysis paper. There is one baseline comparison, for the auto-optimizer in §6.3 (Fig. 14, PDF p.13). There are also two validation comparisons.

**Headline comparison: Fig. 14, §6.3, PDF p.12–13.** The paper says: "We use two baselines, both using dataflow C | K" (PDF p.13).
1. **"Small"**: "uses a memory hierarchy similar to Eyeriss [8], and 16×16 PE array", sized for mobile.
   - [8] Yu-Hsin Chen, Joel Emer, Vivienne Sze. "Eyeriss: A spatial architecture for energy-efficient dataflow for convolutional neural networks." ISCA 2016, pp. 367–379.
2. **"Large"**: a 128×128 PE array with an 8 B register per PE, a 64 KB first-level global buffer and a 28 MB second-level global buffer, "similar to cloud-based accelerators such as TPU [20]".
   - [20] Norman P. Jouppi et al. (75 authors, from Cliff Young and Nishant Patil to Doe Hyun Yoon). "In-datacenter performance analysis of a tensor processing unit." ISCA 2017.
3. **"Opt"**: the configuration found by the optimizer.

Both baselines are Interstellar's own re-creations, evaluated in its analytical model. Neither is a run of the original chip or tool.

**Headline numbers** (§6.3, PDF p.13):
- Energy efficiency improves "by up to 3.5×, 2.7×, and 4.2× for VGG-16, GoogleNet and MobileNet, up to 1.6× for LSTMs, and up to 1.8× for MLPs".
- The abstract and intro (PDF p.1–2) state these gains as "over the original Eyeriss accelerator", which is the Small baseline.
- Absolute efficiency of Opt across the nine benchmarks: 1.85, 1.42, 0.87, 0.35, 0.49, 0.47, 0.5, 0.46 and 0.48 TOPs/W.
- Fig. 14 shows the baselines' TOPs/W only as bars with no printed values, so these notes quote none.

**Validation comparisons** (not performance baselines):
- **Fig. 7b, PDF p.9**: the analytical model is compared against "reported Eyeriss model" [8], per layer, for AlexNet CONV1–5. The paper says it reproduces [8] "with small differences" (PDF p.9).
- **Fig. 7a, Table 4, PDF p.9**: the model is compared against post-synthesis ASIC designs OS4, OS8 and WS16. The error is "less than 2%".
- **FPGA backend, §5, PDF p.8**: it "achieved similar GOPs and DSP utilization when compared against manually optimized designs [33, 40]". No numbers are given.
  - [33] Jiantao Qiu et al. "Going deeper with embedded FPGA platform for convolutional neural network." FPGA 2016.
  - [40] Naveen Suda et al. "Throughput-optimized OpenCL-based FPGA accelerator for large-scale convolutional neural networks." FPGA 2016.

**Dataflow and memory-allocation comparisons** (Figs. 8–13, PDF p.10–12) compare configurations against each other, not against prior tools:
- Fig. 8 uses three hardware configs:
  - Blue: the Eyeriss setup, with 512 B RF, 128 KB SRAM and a 16×16 PE array.
  - Red: a broadcast-only variant.
  - Green: a 64 B RF.
- Fig. 12: a smaller RF improves energy by "up to 2.6×".
- A two-level RF of 16 B and 256 B with a 256 KB buffer improves AlexNet energy by 25% (PDF p.11–12).

## (c) Target hardware
**Class:** spatial DNN accelerators. These are ASICs, plus an FPGA backend, built from a 1D or 2D PE array with an RF → SRAM global buffer → DRAM hierarchy. PE arrays can be systolic arrays or reduction trees (Fig. 5, PDF p.7). It is not PIM or CIM.

**Hardware generation** (§4.2, §5, PDF p.7–8):
- The extended Halide compiler emits C++ for Catapult HLS, which produces Verilog RTL.
- Synthesis uses Synopsys Design Compiler in **28 nm**, with commercial standard cells and memories.
- **16-bit** arithmetic; all designs close at **400 MHz**.

**Analytical model** (§5, PDF p.8–9):
- SRAM is modeled with **CACTI 6.5**, tuned to the 28 nm library.
- Small arrays and RFs use energies from the Cadence Xtensa Processor Generator.
- Table 3 (PDF p.9) gives energy per 16-bit access:
  - RF: 16 B = 0.03 pJ up to 512 B = 0.96 pJ.
  - SRAM: 32 KB = 6 pJ up to 512 KB = 30.375 pJ.
  - MAC 0.075 pJ, one hop 0.035 pJ, DRAM 200 pJ.
- Energy is E = Σ #acc_i × e_i over memory levels. Neighbor PEs count as an extra level.

**Configs studied:**
- Fig. 8 Eyeriss-like: 512 B RF, 128 KB SRAM, 16×16 PEs.
- Table 4 validation designs: OS4 (1D 4 PEs, 32 B RF, 32 KB SRAM), OS8 (1D 8 PEs, 64 B RF, 64 KB), WS16 (2D 4×4 PEs, 64 B RF, 32 KB).
- Fig. 14: Small (16×16) and Large (128×128, 8 B RF, 64 KB + 28 MB).
- Opt: a 16 B / 128 B two-level RF with a 256 KB global SRAM double buffer (PDF p.13).

## (d) Search method and objective
**Design space** (§3, PDF p.3–4) has three axes:
- Dataflow: which loops are spatially unrolled, written U | V, with replication.
- Loop blocking: split and reorder.
- Resource allocation: number of MACs and memory size per level.

These are expressed as Halide schedule primitives: split/reorder, in/compute_at, unroll/systolic, and accelerate (Table 2, PDF p.6).

**Search, §5 (PDF p.9):** "we simply perform a conservatively pruned search over the full design space guided by domain-specific knowledge."
- Each dataflow is evaluated with its "optimal loop blocking scheme" (§6.1). This implies an exhaustive or pruned blocking search per dataflow; the exact enumeration is not stated.

**Auto-optimizer, §6.3 (PDF p.12):** a heuristic, pruned search.
- Inputs are the DNN topology, the energy cost model and constraints such as total chip area.
- The dataflow is fixed to C | K, based on Observation 1.
- Only memory hierarchies whose adjacent levels differ in size by about **4–16×** are evaluated (Observation 2).
- The output is a Halide schedule that feeds the HLS flow.

**Objective:** minimize total energy E ("Since all designs today are power constrained", PDF p.9). Throughput is held constant (abstract), and PE utilization is reported separately (Fig. 9).

**Search budget and runtime:** not stated.

## (e) Code availability
Stated in the paper (§5, PDF p.9): "This analytical model is available at https://github.com/xuanyoya/Interstellar-CNN-scheduler". The paper only says the analytical model and scheduler are released. It does not say whether the Halide hardware-generation backend is public.

## (f) GPU / CPU numbers reported
None reported. There are no GPU or CPU performance numbers. The only non-ASIC platform is the FPGA backend, used for functional and efficiency validation against [33, 40] with no numbers given. The paper does not say which machine ran the search or analysis.

## Notes for the survey
- **Workloads (§6.3, PDF p.12–13)**, all 16-bit:
  - CNNs at batch 16: AlexNet, VGG-16, MobileNet, GoogleNet.
  - LSTMs: LSTM-M and LSTM-L (seq2seq [41], embedding sizes 500 and 1000) and RHN [50].
  - MLPs at batch 128: MLP-M and MLP-L, from PRIME [11].
  - Metric: energy efficiency in TOPs/W and energy breakdowns. Latency and throughput appear only as PE utilization.
- **Reproducibility:** the public repo, simple closed-form energy model (Table 3) and explicit cost numbers make Interstellar easy to rerun as an energy-only mapping/DSE baseline. It targets conventional spatial accelerators, not PIM or CIM, so using it for PIM would need a new cost model.
- **Caveat:** the comparison "baselines" are hand-built configurations (Eyeriss-like and TPU-like) inside Interstellar's own model, not other mapping tools. Interstellar does not compare against Timeloop or other mappers; it only cites Timeloop [30] as related work and as a source of the energy-model form. The search is heuristically pruned (fixed C | K, 4–16× size ratios), so it is not a global optimum.
- OverlaPIM (DATE 2023) cites Interstellar as an "exhaustive search" mapping framework [12].
