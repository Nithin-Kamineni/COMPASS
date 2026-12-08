# HARMONY — notes

Page refs: "p.N" = PDF page N of the IEEE PDF (journal pages 3572–3585, so PDF p.1 = journal p.3572).

Not the same paper as the ISQED 2026 "Harmony: A Hardware-Mapping Co-Exploration Framework for Hybrid CIM-based Vision Transformer Accelerator" (Zuo et al., HKUST-GZ). This one is an RL-driven compiler from Shanghai Jiao Tong University for ReRAM crossbar CIM.

## (a) Citation + DOI
Xinmo Li, Weidong Yang, Naifeng Jing, Qin Wang, Zhigang Mao, Weiguang Sheng, "HARMONY: A Hardware-Aware Mapping and Optimizing Framework for Computing-in-Memory Accelerators," *IEEE Trans. Computer-Aided Design of Integrated Circuits and Systems (TCAD)*, vol. 45, no. 8, pp. 3572–3585, Aug. 2026. DOI: 10.1109/TCAD.2025.3641044.
- Checked against the PDF first page (p.1): the header says "VOL. 45, NO. 8, AUGUST 2026", which **matches** the volume and issue the user gave. DOI, authors and title match too. Received 10 Jul 2025; published online 5 Dec 2025; current version 20 Jul 2026. Affiliation: Dept. of Micro-Nano Electronics, Shanghai Jiao Tong University. Corresponding author: W. Sheng.

## (b) Baselines it compares against
Where the paper names them, Sec. VII-A (p.9): "we faithfully implement the scheduling strategies of OCC [17] and PIMCOMP [12] within the HARMONY framework". The baselines are **re-implemented inside HARMONY's own simulator**, not run from their original tools.

| Baseline (as written) | Reference-list entry | Where used |
|---|---|---|
| **OCC** [17] | A. Siemieniuk et al., "OCC: An automated end-to-end machine learning optimizing compiler for computing-in-memory," IEEE TCAD, vol. 41, no. 6, pp. 1674–1686, Jun. 2022 | Fig. 7 (operators, p.9), Fig. 8 (YOLO-v1 conv layers, p.11), Fig. 9 (end-to-end, p.11), Fig. 10 (memory accesses / energy, p.11), Fig. 12 (exploration curve reference line, p.12), Fig. 13 (FORMS, p.12) |
| **PIMCOMP** [12] | X. Sun, X. Wang, W. Li, L. Wang, Y. Han, X. Chen, "PIMCOMP: A universal compilation framework for crossbar-based PIM DNN accelerators," Proc. 60th DAC, 2023 (journal version [13]: "PIMCOMP: An end-to-end DNN compiler for processing-in-memory accelerators," IEEE TCAD vol. 44, no. 5, May 2025) | Same figures as OCC. PIMCOMP natively supports only Conv2D and GEMM. The authors "manually extended PIMCOMP's support for Conv1D and GEMV" (p.10) |
| **ReTransformer** [55] | X. Yang, B. Yan, H. Li, Y. Chen, "ReTransformer: ReRAM-based processing-in-memory architecture for transformer acceleration," Proc. ICCAD, 2020 | LLM multi-head attention (MHA) decode only, Fig. 11 (p.12). Chosen because "OCC and PIMCOMP do not provide CIM-specialized optimizations for the attention operator" (p.11) |

PUMA [11] (Ankit et al., ASPLOS 2019) is not a mapping baseline. It supplies the target architecture and the simulator the authors built on. Table I (p.3) also lists NeuroSim, Ambrosi et al., TDO-CIM and TC-CIM as related work, but these are not evaluated.

Headline numbers (all from the paper):
- Operators, Fig. 7 (text p.10): geometric-mean speedup of **8.5× over OCC** across all operators and **1.5× over PIMCOMP** on the operators PIMCOMP supports. "Performance" means 1/latency.
- YOLO-v1's 15 conv layers, Table IV / Fig. 8 (p.10–11): **6.8× over OCC** and **1.6× over PIMCOMP** (geometric mean).
- End-to-end, Fig. 9 (p.10–11): for CNNs, **3.1× over OCC** and **1.5× over PIMCOMP** (geometric mean). For BERT-base, 1.3× over OCC and 1.2× over PIMCOMP. Bar labels in Fig. 9 give HARMONY's speedup over OCC:
  - BS=1: ResNet18 2.17, ResNet50 1.79, MobileNet-v1 5.08, ShuffleNet 2.63, BERT-base 1.36.
  - BS=512: 2.65, 2.15, 5.55, 3.51, 1.22.
  - The text says batch sizes "1, 64, and 512", but the figure also has a BS=256 panel.
- Memory and energy at BS=256, Fig. 10 (p.11):
  - Memory accesses are about 29% lower than OCC and about 22% lower than PIMCOMP.
  - Energy is 52% lower than OCC and 31% lower than PIMCOMP.
  - The weight-hoist pass alone accounts for about 9% extra energy saving.
- MHA vs ReTransformer, Fig. 11 (p.12): speedups range from 1.60× (cfg4, Lc=1) to 123.90× (cfg1, Lc=500), growing with generated length Lc. The Fig. 11 caption says "PIMCOMP and ReTransformer", but the legend shows ReTransformer vs HARMONY, so the caption looks like an error.
- FORMS portability, Fig. 13 (p.12): the text gives no numbers, only "significant performance improvements", with speedups "slightly lower than on the PUMA-like baseline".

## (c) Target hardware
- **Class:** memristor (ReRAM/NVM) analog crossbar CIM. The abstract architecture is tile → core → crossbar, plus shared memory and vector functional units (VFUs) per tile and a global memory (Fig. 2, p.3). The main target is a PUMA-like architecture ("state-of-the-art general-purpose architectures [11]", p.9).
- **Config (Table III, p.9):**
  - crossbar 64×64 (0.3 mW, 6.25 µm²)
  - VFU width 1
  - register file 256 B
  - shared memory 64 KB
  - global memory 4 MB
  - on-chip network flit size 32
  - HyperTransport 6.4 GB/s
- **Precision:** single-bit cells; inputs, outputs and weights 8-bit fixed point (p.9).
- **Not stated in the paper:** tiles per chip, cores per tile, crossbars per core and technology node. They are presumably inherited from PUMA, but the paper does not say so.
- **Simulator / cost model:** an in-house cycle-level simulator "based on the PUMA simulator" that runs HARMONY's instruction stream (p.9).
  - Area and power come from PUMA.
  - Crossbar write cost follows Yoon et al. [44] (40-nm RRAM CIM macro, JSSC 2022), because PUMA assumes preloaded weights.
  - Memory is modelled with CACTI 7.0 and routers with Orion 3.0.
- **Second architecture:** FORMS [60] (Yuan et al., ISCA 2021) for portability (Sec. VII-G, p.12–13). It uses 128×128 crossbars and a two-level tile → crossbar hierarchy.

## (d) Search method and objective
- **Pipeline:** the hardware IR is written in a TVM-based DSL (Sec. IV). Automatic mapping happens in two steps (Sec. V, p.5–7):
  - Idealized mapping (Algorithm 1) enumerates software-axis to hardware-axis assignments as the Cartesian product of the non-empty power sets of the candidate axes.
  - Concrete mapping then splits the axes to crossbar size, adds padding, and tensorizes.
- **Schedule space (Sec. VI-A, Table II, p.7–8):** the primitives are split, reorder, fuse, bind (tile/core/crossbar) and cache, plus the CIM-specific weight-hoist pass. compute-at is fixed implicitly. For LLMs there is also a kv-lower pass (via the MLC-LLM frontend). Each primitive's parameter vector is treated as an orthogonal axis of a high-dimensional space.
- **Search (Sec. VI-B, p.8–9; Fig. 6):** reinforcement learning with a **deep Q-network (DQN)**.
  - Uses a target network, an experience-replay buffer and ε-greedy selection of both starting points and actions.
  - Actions move to a neighbouring point, e.g. changing one split factor.
  - Whole networks are split into subgraph tasks: a global encoder network feeds per-subgraph policy networks.
- **Objective / reward:** "the reduction in execution latency" measured by the simulator or real hardware (p.8). The objective is **latency only**; energy is reported but not optimized.
- **Budget:** "On average, HARMONY achieves 90% of the optimal performance within 200 search episodes" (p.12). Table VI (p.12) lists ~200 episodes at "~seconds" per episode, plus per-stage compile times:
  - operator identification 0.13 s
  - idealized mapping 1.20 s
  - concrete mapping 0.45 s
  - code generation 0.38 s

  Fig. 12 (p.12) shows the exploration curves for ResNet-50 (~300 episodes) and ResNet-18 (~600 episodes).

## (e) Code availability
Not stated in the paper. A quick web search found no public repository ("none found").

## (f) GPU / CPU numbers reported
None of the performance comparisons involve a GPU or CPU. The only machine statement is in Sec. VII-F (p.12): "an Intel i9-14900K CPU and an NVIDIA RTX-4090 GPU". The CPU runs the compiler lowering pipeline (times in Table VI) and the GPU trains the DQN. No GPU inference baseline appears.

## Notes for the survey
- **Workloads and metrics:**
  - Operators: GEMV, Conv1D/2D/3D, ConvTranspose1D/2D/3D, GEMM; the 15 YOLO-v1 conv layers (Table IV).
  - Networks: MobileNet-V1, ShuffleNet, ResNet-18/50, BERT-base at BS 1/64/256/512.
  - MHA configurations from Llama-2, Mistral 7B and Qwen2 (Table V), prompt length L0=50, Lc ∈ {1, 10, 100, 500}.
  - Metrics: latency (as normalized performance), memory-access count, energy.
- **Reproducibility caveat:** both baselines are re-implementations of their scheduling strategies inside HARMONY's own PUMA-derived simulator, not the original tools. PIMCOMP was also manually extended to Conv1D and GEMV. Absolute numbers are not reported; nearly everything is normalized.
- RL search costs about 200 episodes. The paper states each on-chip episode takes "several seconds", but it reports no measured wall-clock time for the whole search and no real-chip results.
- **Figure-labelling issues to keep in mind:**
  - The Fig. 11 caption mislabels the compared methods (see above).
  - The Fig. 12 subcaptions (a)/(b) vs. panel order look swapped.
  - The text lists batch sizes 1/64/512, but Fig. 9 also has 256.
