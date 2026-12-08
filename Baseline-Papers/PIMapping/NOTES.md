# PIMapping — notes

Page refs: "p.N" = PDF page N of the IEEE PDF (journal pages 2569–2582, so PDF p.1 = journal p.2569).

## (a) Citation + DOI
Ziqian Zhu, Yifei Zhou, Jinsen Zhu, Yuxuan Wang, Hongbing Pan, "PIMapping: A Tile-Level Dataflow Optimization Framework for PIM Architecture," *IEEE Trans. Computer-Aided Design of Integrated Circuits and Systems (TCAD)*, vol. 45, no. 6, pp. 2569–2582, Jun. 2026. DOI: 10.1109/TCAD.2025.3621513.
- Checked against the PDF first page (p.1): the header says "VOL. 45, NO. 6, JUNE 2026", which **matches** the volume and issue the user gave. DOI, authors and title match too. Received 3 Mar 2025; published online 14 Oct 2025; current version 21 May 2026. Affiliation: Nanjing University. Corresponding authors: Yuxuan Wang and Hongbing Pan.

## (b) Baselines it compares against
Where the paper names them, Sec. VI-B (p.10): "we set three baselines for comparison."

| Baseline (as written) | Reference-list entry | Description in paper |
|---|---|---|
| **MNSIM** (default MNSIM2.0 mapping) [6] | Z. Zhu et al., "MNSIM 2.0: A behavior-level modeling tool for processing-in-memory architectures," IEEE TCAD, vol. 42, no. 11, pp. 4112–4125, Nov. 2023 | "zigzag mapping and XY-routing strategy". This is the normalization reference for every figure |
| **HitM** [50] | B. Li, Y. Wang, Y. Chen, "HitM: High-throughput ReRAM-based PIM for multi-modal neural networks," Proc. 39th ICCAD, Nov. 2020 | Throughput optimization under resource limits via weight replication |
| **SPATEM** [51] | Y.-T. Tsou, K.-H. Chen, C.-L. Yang, H.-Y. Cheng, J.-J. Chen, D.-Y. Tsai, "This is SPATEM! A spatial-temporal optimization framework for efficient inference on ReRAM-based CNN accelerator," Proc. 27th ASP-DAC, Jan. 2022 | OU-based partitioning and packing with communication-aware placement. Here its clustering is "applied at the tile level rather than the crossbar level" for consistency (p.10) |

Figures also show an "Ideal"/theoretical bar: PIMapping without congestion, Fig. 8.

All three baselines appear in Fig. 8 (latency and throughput, p.10), Table III (latency breakdown, p.11), Fig. 9 (communication statistics, p.11), Fig. 10 (NoC bandwidth sweep, p.11), and Fig. 11 (crossbar-size sweep on VGG16, p.12). Table IV (NoC energy, p.11) lists HitM, SPATEM and PIMapping, normalized to MNSIM. Fig. 12 (p.12) compares only MNSIM and PIMapping, in LS vs LP pipeline modes.

PIMCOMP, CIM-MLC, AERO, PUMA, Timeloop and MAESTRO are discussed in related work but **not** evaluated.

Headline numbers (all from the paper):
- **Fig. 8 (text p.10):** "reduces latency by 47%–69% (average of 57.5%) and achieves throughput speedup of 1.39–6.03× (average of 3.17×)". This is against the baseline strategy; all values are normalized to MNSIM. Throughput is defined by the slowest pipeline stage.
- **Table III (p.11), overall latency in ms, PIMapping vs MNSIM:**

  | Model | MNSIM | PIMapping |
  |---|---|---|
  | Inception_v4 | 14.11 | 7.42 (−47.46%) |
  | YOLOv5m | 36.21 | 17.80 (−50.84%) |
  | AlexNet | 0.16 | 0.05 (−68.85%) |
  | ResNet50 | 7.40 | 3.91 (−47.13%) |
  | VGG16 | 4.27 | 1.37 (−67.97%) |
  | DenseNet121 | 9.60 | 3.56 (−62.95%) |

  - HitM overall: 14.95 / 31.13 / 0.07 / 7.25 / 2.25 / 7.80.
  - SPATEM overall: 15.90 / 19.76 / 0.05 / 6.21 / 2.09 / 6.77.
  - Communication latency rises for every method relative to MNSIM. PIMapping's change ranges from +4.12% (YOLOv5m) to +304% (ResNet50); for DenseNet121 it falls by 22.64%.
- **Fig. 9 (p.11):** compared with MNSIM, PIMapping raises the number of communication paths, data volume, hops and congestion by 7.35×, 2.61×, 20.81× and 13.45× on average. Even so, it has the lowest congestion of the three optimizers.
- **Table IV (p.11), NoC energy relative to MNSIM:**

  | Model | HitM | SPATEM | PIMapping |
  |---|---|---|---|
  | Inception_v4 | 24.31× | 46.83× | 2.48× |
  | YOLOv5m | 4.13× | 14.56× | 1.92× |
  | AlexNet | 7.41× | 31.34× | 3.64× |
  | ResNet50 | 123.21× | 295.35× | 36.73× |
  | VGG16 | 23.50× | 73.87× | 4.91× |
  | DenseNet121 | 4.80× | 7.79× | 1.11× |

- **Fig. 10 (p.11–12):** compared with HitM, PIMapping has "34.5%–44.6% lower latency and 1.25×–1.89× higher throughput" across NoC bandwidths of 1–16 GB.

## (c) Target hardware
- **What "PIM" means here:** tile-based **crossbar compute-in-memory**, i.e. NVM/memristor crossbar arrays inside tiles connected by a 2-D-mesh NoC. It is *not* DRAM near-bank or processing-using-DRAM. The framework generates "deployment notations for memristor crossbar mapping, tile-level allocation, and intertile scheduling" (Sec. III, p.3). Experiments use "the built-in 2-D-mesh PIM architectures and hardware parameters in MNSIM2.0" (Sec. VI-A, p.9). Both comparison works (HitM, SPATEM) are ReRAM-based. The evaluation never names the device technology explicitly; the background mentions "various volatile or nonvolatile memory devices" (p.2).
- **Config (Table I, p.10):**
  - Crossbar level: 2-bit cell precision, 8-bit output precision, weight-stationary dataflow.
  - Tile level: 256×256 crossbars, 32 crossbars per tile, 100 MHz analog, 500 MHz digital.
  - Chip level: 2D-mesh NoC, 8 Gb/s bandwidth.
  - The tile count is expanded to fit each DNN. For weight replication, each model gets "tile-based hardware resources equivalent to twice its total parameter count" (p.9).
  - Technology node: not stated. Buffer sizes: not stated.
- **Cost model:** computation latency comes from **MNSIM2.0**, and communication latency and NoC energy from **BookSim2** [44] (p.9, p.11). The framework itself is C++/Python (Pybind11) using ONNX and the Boost Graph Library (p.3).
- **Inconsistency:** Fig. 11 (p.12) normalizes to "the 128 × 128 crossbar MNSIM configuration", while Table I lists 256×256. The sweep reports the optimum at 256×256.

## (d) Search method and objective
These are heuristic graph algorithms. There is no stochastic search and no search budget (Sec. V, p.7–9).
1. **Data-proximity-based physical mapping** (Algorithm 1, p.8):
   - Crossbar-level node decomposition builds the C-VDFG.
   - Greedy clustering builds the tile-level virtual dataflow graph (T-VDFG). It uses a max-heap ordered by an "intensity" metric (α·Intra − β·Inter), seeds each cluster from the heap root and expands to the strongest neighbour until the tile is full.
   - Placement uses **discrete 2-D spectral embedding** on the graph Laplacian L = D − A of the T-VDFG, followed by discretization onto tile coordinates.
   - Objective: minimize the sum of CommData(i, j)·Distance(i, j).
2. **Congestion-aware path scheduling** (Algorithm 2, p.9):
   - Works per pipeline stage on the dynamic hardware connectivity graph (DHCG).
   - Paths are sorted by Manhattan distance (ascending) and data volume (descending).
   - Each path is routed with **Dijkstra**, using edge weight = congestion metric C(e) × edge betweenness centrality (BCE).
   - Objective: minimize the sum of congestion over D-Edges.

The evaluation metrics are single-inference latency and throughput. Neither is optimized directly; both are evaluated after mapping. No runtime or search time is reported for the optimizer.

## (e) Code availability
Not stated in the paper. A quick web search found no public repository ("none found").

## (f) GPU / CPU numbers reported
None reported. There is no GPU or CPU performance baseline and no compile or search time. Experiments ran "on a laptop with an Intel Core i9-13980HX CPU and 64-GB RAM" (Sec. VI-A, p.9).

## Notes for the survey
- **Workloads (Table II, p.10):** AlexNet, VGG16, ResNet50, DenseNet-121, Inception-v4 and YOLOv5m, all 8-bit. All are CNN inference; there are no transformers or LLMs.
- **Metrics:** latency, throughput (slowest stage), inter-tile paths, volume, hops, congestion, NoC energy, plus a crossbar-size and pipeline-mode DSE (LS vs LP, Fig. 12).
- **Scope:** the paper targets inter-tile NoC communication rather than intra-tile loop-nest dataflow. It is closer to a placement and routing paper than to a Timeloop-style mapper. Baselines are mapping strategies run inside one MNSIM2.0 + BookSim2 setup. SPATEM was adapted to tile-level clustering, so it is not the original.
- **Reproducibility:** no code, and the clustering coefficients (α, β, γ, …) are "determined through architectural characteristics", with no values given (p.7–8). Watch the 128×128 vs 256×256 crossbar inconsistency noted above. The MNSIM2.0 first author "Z. Zhu" (ref [6]) shares a surname and initial with PIMapping's first author; the paper does not say whether they are the same person.
