# TriCIM — notes

Page refs: "p.N" = PDF page N of the IEEE PDF (journal pages 2187–2200, so PDF p.1 = journal p.2187).

## (a) Citation + DOI
Jin Wang, Yufu Zhang, Longyang Lin, "TriCIM: A General CIM-Capacity-Aware Framework for Optimizing Model, Layer, and Tile-Stationary Dataflows in CIM Accelerators," *IEEE Trans. Very Large Scale Integration (VLSI) Systems*, vol. 34, no. 7, pp. 2187–2200, Jul. 2026. DOI: 10.1109/TVLSI.2026.3688907.
- Checked against the PDF first page (p.1): the header says "VOL. 34, NO. 7, JULY 2026", which **matches** the volume and issue the user gave. DOI, authors and title match too. Received 23 Dec 2025; accepted 21 Apr 2026; published online 7 May 2026. Wang and Zhang contributed equally. Affiliation: School of Microelectronics, SUSTech. Corresponding author: L. Lin.
- **CIMWise (ICCAD 2025, same group):** not cited anywhere in TriCIM. It is absent from the 40-entry reference list and from the comparisons, and TriCIM neither builds on it nor compares against it. TriCIM instead says it "is built on CiMLoop [29]" (Sec. III, p.3). The group's own hardware (AdaPIM [20]/[21], an ICTA 2025 SRAM CIM [23]) is used as a target and for validation.

## (b) Baselines it compares against
Where the paper names them, Sec. VII-C (p.10): "We select three existing dataflow frameworks as baselines for comparison".

| Baseline (as written) | Reference-list entry | Paper's characterization |
|---|---|---|
| **CiMLoop** [29] | T. Andrulis, J. S. Emer, V. Sze, "CiMLoop: A flexible, accurate, and fast compute-in-memory modeling tool," Proc. ISPASS, May 2024, pp. 10–23 | Tile-stationary only, one layer at a time, no inter-layer overlap. It is also the base TriCIM extends and the normalization baseline in Figs. 14 and 16 |
| **OverlaPIM** [31] | M. Zhou, X. Wang, T. Rosing, "OverlaPIM: Overlap optimization for processing in-memory neural network acceleration," Proc. DATE, Apr. 2023 | Adds inter-layer overlap to CiMLoop but has limited pipeline optimization and no layer-stationary support |
| **MNSim** [33] (written "MNSIM" in Sec. VIII) | Z. Zhu et al., "MNSIM 2.0: A behavior-level modeling tool for processing-in-memory architectures," IEEE TCAD, vol. 42, no. 11, Nov. 2023 | Supports all three regions but has no load balancing or layer grouping |

The paper adds that "all three frameworks neglect weight update overheads", and that "these overheads are included in the evaluated performance results" (p.10–11). Table I (p.3) also compares features with ARES [30] and PIMCOMP [32], but these two are not evaluated.

Where the baselines appear: Fig. 13 (latency and energy, all three regions, p.11), Fig. 14 (ablation vs CiMLoop, Bert-base, p.11), Fig. 16 (batch-size sweep vs CiMLoop and MNSIM, ResNet-18 on ISAAC-Small, p.12).

Headline numbers (Sec. VIII-B, p.11):
- Overall: "1.1× to 13.2× runtime speedup" over the state of the art (abstract and conclusion).
- **Model-stationary on ISAAC-Large (Fig. 13a):**
  - Over CiMLoop: 2.8×–13.2× speedup and 16.2×–86.7× energy reduction.
  - Over OverlaPIM and MNSIM: 1.2×–3.4×.
- **Layer-stationary on ISAAC-Medium/Small (Fig. 13b):**
  - Over CiMLoop and OverlaPIM: 1.1×–2.9× lower latency and 1.2×–2.0× lower energy.
  - MNSIM has 1.6×–2.0× higher latency than TriCIM.
- **Tile-stationary on AdaPIM (Fig. 13c):** 1.2×–2.3× lower latency and 1.0×–1.9× lower energy than the other frameworks.
- **Ablation, Fig. 14 (Bert-base, vs CiMLoop):**
  - ISAAC-Large: overlap gives 2.3×, adding load-balancing gives 4.0×.
  - ISAAC-Medium: multi-layer gives 1.3×, adding grouping 2.2×, adding overlapped weight reloading 2.9×.
  - AdaPIM: tiling gives 2.1×, adding weight-update optimization 2.2×.
- **Table II (p.5), Bayesian optimization (BO) vs greedy-only:**
  - ISAAC-Medium, layer-stationary: 831,047 → 438,190 cycles (−47.3%); search time 40 s → 1489 s.
  - ISAAC-Large, model-stationary: 269,127 → 145,223 cycles (−46.0%); search time 14 s → 721 s.

## (c) Target hardware
- **Classes:** both **ReRAM analog crossbar CIM** (ISAAC [15] and three scaled variants) and **digital SRAM CIM** (AdaPIM). The hierarchy is macro → core → tile → chip (Fig. 2, p.2).
- **Table III (p.10):**

  | Parameter | ISAAC-Large | ISAAC-Medium | ISAAC-Small | AdaPIM |
  |---|---|---|---|---|
  | CIM type | ReRAM | ReRAM | ReRAM | SRAM |
  | Macro size | 128×128 | 128×128 | 128×128 | 256×64 |
  | Macros per core | 8 | 8 | 8 | 9 |
  | Cores | 12 | 12 | 12 | 4 |
  | Tiles | 1,344 | 168 | 32 | 1 |
  | CIM capacity | 504 MB | 63 MB | 12 MB | 0.72 MB |
  | DRAM bandwidth | 4096 GB/s | 512 GB/s | 128 GB/s | 6.4 GB/s |
  | Inter-tile dataflow | Pipeline / Parallel | Pipeline / Parallel | Pipeline / Parallel | N/A |
  | Intra-tile dataflow | Parallel | Parallel | Parallel | Parallel |

  - Technology node for the ISAAC variants: not stated.
  - AdaPIM is a fabricated **22 nm CMOS** chip (Sec. VIII-A, p.11).
  - All workloads run at 8-bit precision.
- **Cost model:** built on **CiMLoop** (Timeloop/Accelergy-based CIM modelling). It adds a spatial-temporal overlap dataset for inter-layer pipelining, a CIM-specific buffer model, and **BookSim** [40] for weight-update and off-chip transfer latency (p.7, p.9).
- **Validation:** checked against the AdaPIM chip on ResNet-18, VGG-16 and Bert-base mappings, with **R² > 0.94** (Fig. 12, p.10–11).
- **Citation inconsistency:** the text and Table III cite AdaPIM as "[20]", but [20] is "A 22 nm 29.3TOPS/W end-to-end CIM-utilization-aware accelerator…" (CICC 2025). The paper titled "AdaPIM…" is [21] (JSSC early access, 2026).

## (d) Search method and objective
- **Region detection (Sec. III, p.3):** compare CIM capacity C_CIM with the model weights W_model and the per-layer weights W_layer. This assigns each part of the model to the model-, layer- or tile-stationary region.
- **Model-stationary (Sec. IV-B, p.5–6):** a three-step load-balancing algorithm.
  1. Minimum tile allocation by weight size (Eq. 3).
  2. Greedy expansion in proportion to MAC intensity.
  3. **Bayesian optimization** with a Gaussian-process surrogate (Matérn 5/2 kernel), expected-improvement acquisition, and bounds set around the greedy warm start (α = 0.2).

  This is followed by two-level cross-layer loop-order alignment (Sec. IV-C).
- **Layer-stationary (Sec. V-A, p.7):** the layer-grouping space is built by **DFS** with pruning: MAC-intensity bounds plus capacity-aware coarsening from layers to blocks, which reduces O(2^L) to O(c^M). Greedy allocation and **BO** then minimize "either the end-to-end network execution latency or the total energy consumption". Overlapped weight reloading is evaluated analytically with BookSim (Sec. V-B).
- **Tile-stationary (Sec. VI, p.8–10):** the tiling and inter-tile ordering search builds on the CiMLoop/Timeloop mapper. The CIM-dimension assignment is made searchable, weights are excluded from SRAM occupancy, and inter-layer activation reuse is added. The paper does not detail the search algorithm for this region beyond saying it is "part of the optimization search". The weight-update mode (sequential, ping-pong or pipeline) is chosen by a Tcomp/Twt rule:
  - ratio < 0.5 → ping-pong
  - ratio > 2 → sequential
  - in between → a cost model decides
- **Objectives:** latency or energy (Sec. V-A). Sec. III mentions "latency, energy consumption, area, and hardware utilization".
- **Budget (Sec. VIII-E, p.12):**
  - Bert-base about 25 min.
  - GPT-3 on ISAAC-Large 41 min with 60 BO iterations; the pruned grouping space has 5.7×10^6 configurations, versus 2^256 unpruned.
  - Table II: 721–1489 s with BO.

## (e) Code availability
Stated in the paper (Sec. I, p.2): https://github.com/yf1024871763/TriCIM

## (f) GPU / CPU numbers reported
No GPU or CPU performance baselines. The only CPU figures are search-time measurements: "profiled the complete joint search process on an Intel Core i5-14450HX CPU (2.40 GHz)" (Sec. VIII-E, p.12). Results: Bert-base about 25 min and GPT-3 41 min; Table II gives offline search times of 14–1489 s.

## Notes for the survey
- **Workloads:** ResNet-18, VGG-16, Bert-base and Bert-large (11.2M–340M parameters), all 8-bit inference. GPT-3 appears only in the search-scalability claim. Fig. 11 (p.10) maps which model × architecture pair falls into which region.
- **Metrics:** latency in cycles and energy in nJ (log-scale Fig. 13), per-optimization ablation, batch-size scaling (Fig. 16), search time, and silicon correlation.
- **Comparison caveat:** baselines are evaluated with weight-update overheads added in by the authors, and on architectures and regions where they are structurally weak. For example, CiMLoop cannot pipeline layers, which inflates the 13.2× and 86.7× model-stationary numbers. The paper omits error bars, claiming sub-1% BO variance.
- **Positioning:** of the three papers, this is the closest to a Timeloop/CiMLoop-family mapper, and the only one with public code and silicon validation. It does not cite or compare with the group's own CIMWise.
