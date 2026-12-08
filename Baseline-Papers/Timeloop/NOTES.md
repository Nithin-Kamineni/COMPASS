# Timeloop — notes

PDF pages 1–12 correspond to printed proceedings pages 304–315.

## (a) Citation + DOI
Angshuman Parashar, Priyanka Raina, Yakun Sophia Shao, Yu-Hsin Chen, Victor A. Ying, Anurag Mukkara, Rangharajan Venkatesan, Brucek Khailany, Stephen W. Keckler, and Joel Emer (NVIDIA; Massachusetts Institute of Technology; Stanford University). "Timeloop: A Systematic Approach to DNN Accelerator Evaluation." In *2019 IEEE International Symposium on Performance Analysis of Systems and Software (ISPASS)*, pp. 304–315. IEEE, 2019. DOI: 10.1109/ISPASS.2019.00042.
Checked against PDF p.1 (printed p.304): header, author list, footer DOI, and ISBN 978-1-7281-0746-2/19.

## (b) Baselines it compares against
Timeloop is a modeling and mapping infrastructure. **It does not compare its mapper against other search or mapping algorithms**: there is no GA, RL or other mapper baseline. What it compares against falls into two groups.

**1. Validation references** (Sec. VII, pp.7–8; Table I, p.7). The paper states: "we validate Timeloop against two representative DNN accelerator architectures".
- **NVDLA-derived architecture:** the reference numbers come from an in-house RTL design and "a detailed in-house simulator". The cited source is [28] (Nvidia, "NVDLA Open Source Project," 2017). The design is weight-stationary with spatial reduction, at 16 nm.
  - Energy (Fig. 8, p.7): "projections for all 107 workloads within 8% of the baseline" (Sec. VII-C, p.8).
  - Performance (Fig. 9, p.8): accuracy measured as Timeloop cycles divided by reference cycles. It "ranges from 78% to 99% with a mean of 95%", and is 90–99% on all but six outlier workloads.
- **Eyeriss:** compared with published data, using the 65nm model from Table IV of [6] (Y.-H. Chen, J. Emer, V. Sze, "Eyeriss: A Spatial Architecture for Energy-Efficient Dataflow for Convolutional Neural Networks," ISCA 2016, pp. 367–379).
  - Table I also cites [8] (Y.-H. Chen, T. Krishna, J. Emer, V. Sze, "Eyeriss: An Energy-efficient Reconfigurable Accelerator for Deep Convolutional Neural Networks," ISSCC 2016).
  - Fig. 10 (p.8) shows AlexNet per-layer normalized energy against Fig. 10 of [6]. The result is described only qualitatively ("tracks quite closely"); no error number is given.

**2. Architectures compared in the case studies** (Sec. VIII, pp.8–10). These are subjects of the studies, not search baselines.
- **Fig. 14 (p.10)** compares NVDLA (1024 PEs), DianNao (256 and 1024 PEs) and Eyeriss (256 and 1024 PEs). The scaled versions have buffers resized to match NVDLA's area. Citations:
  - NVDLA: [28].
  - DianNao: [5] (T. Chen et al., "DianNao: A Small-footprint High-throughput Accelerator for Ubiquitous Machine-learning," ASPLOS 2014, pp. 269–284).
  - Eyeriss: [6].
  - Outcome: there is "no single architecture ... that is universally better than the others".
- **Fig. 12 (p.9):** Eyeriss with the 65nm versus 16nm energy model. Re-mapping with the 16nm model cuts energy "up to 22%".
- **Fig. 13 (p.9):** three Eyeriss register-file variants. Convolution layers show "an over 40% reduction in energy".
- **Fig. 11 (p.9):** characterizes all DeepBench workloads on NVDLA.

## (c) Target hardware
- **Hardware class:** general spatial DNN accelerators.
  - Modeled as a hierarchical tree of storage levels (any number of them), with MAC arithmetic units at the leaves and DRAM at the root.
  - Networks are inferred from this tree: fan-out/fan-in with multicast and spatial reduction, plus neighbor forwarding (Sec. V-B, p.4).
  - Mapspace constraints model dataflows such as row-stationary or weight-stationary (Sec. V-D, p.5).
- **Concrete configs:**
  - Eyeriss: 256 PEs, a 256-entry register file per PE, a 128KB shared global buffer and DRAM, all 16-bit words (Fig. 4, p.4).
  - The NVDLA-like design in Fig. 1 (p.2) has 1024 MACs.
  - Case-study NVDLA: 1024 PEs. DianNao and Eyeriss: 256 PEs, or 1024 PEs when scaled (Sec. VIII-D, p.10).
- **Cost model:** Timeloop's own analytical model. It computes tile-access counts through delta analysis, without cycle-accurate simulation. Latency is the largest isolated cycle count over all components; energy is access count × energy per access (Sec. VI, pp.6–7).
- **Technology model:** nominally TSMC 16nm FinFET, built from a memory-compiler database (SRAM and register files) and a synthesized MAC database. DRAM uses pJ/bit costs for LPDDR4, HBM, DDR4 or GDDR5, and wires use fJ/bit/mm (Sec. VI-C, pp.6–7). Eyeriss validation uses the 65nm model from [6].
- **Accelergy:** not part of this paper, which predates it.

## (d) Search method and objective
- **Mapspace** (Sec. V-E, p.5):
  - The cross product of three sub-spaces: IndexFactorization, LoopPermutation and LevelBypass.
  - Pruned with simple rules: inner-level permutations and factors of 1 do not matter.
  - Narrowed further by user constraints on factors, permutations and bypass.
  - Capacity constraints are checked after a mapping is sampled, and invalid mappings are rejected.
- **Search:** "either an exhaustive linear search (for small mapspaces) or a random sampling based heuristic (for large mapspaces)". More advanced heuristics are left to future work (Sec. V-E, p.5).
- **Budget:** the number of samples and the search time are not stated. Fig. 1 (p.2) shows 480k mappings for VGG conv3_2 that lie within 5% of peak performance.
- **Objective:** "For most experiments, we use energy-delay product as the goodness metric"; any statistic from the model can be used instead (Sec. V-E, p.5).

## (e) Code availability
- The paper gives no URL, only an intent: "We expect to release Timeloop under an open-source license" (Sec. I, p.2), repeated in Sec. IX (p.10).
- Not stated in the paper; found at https://github.com/NVlabs/timeloop. Docs are at https://timeloop.csail.mit.edu/. Per the repo, later versions add Sparseloop (2.0) and Ruby (3.0).

## (f) GPU / CPU numbers reported
None reported. There are no GPU or CPU performance comparisons, and the paper gives neither the mapper's wall-clock search time nor the machine it ran on. All numbers are modeled energy and performance, plus validation against an in-house NVDLA-derived simulator and published Eyeriss data.

## Notes for the survey
- **Role as a baseline:** Timeloop is mainly a baseline for the cost model and mapper infrastructure. Its exhaustive or random-sampling mapper is the "random/pruned search" reference that later mappers position against. GAMMA's Sec. 6.2 says it relies "on exhaustive/random search", and DiGamma's Fig. 1 labels it "Pruned Search".
- **Workloads:**
  - Validation uses DeepBench (107 workloads: convolution, GEMM and GEMV) plus synthetic kernels, and AlexNet layers for Eyeriss.
  - Only one layer is evaluated at a time, with no cross-layer reuse (Sec. V-A).
- **Metrics:** energy (pJ/MAC breakdowns), normalized performance and EDP. Validation shows energy within 8% and performance accuracy averaging 95% against the in-house NVDLA-derived reference.
- **Reproducibility caveats:**
  - The 16nm technology tables and the NVDLA-derived reference simulator are proprietary or in-house.
  - The public release is likely to differ from the paper's internal setup (this comes from outside knowledge, not the paper). In particular, it pairs with Accelergy for energy, so the paper's absolute numbers may not reproduce exactly.
  - No search budget or runtime is reported.
