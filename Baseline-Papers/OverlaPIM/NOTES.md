# OverlaPIM — notes

Page references are to the local PDF (6 pages, IEEE Xplore copy). The PDF prints no proceedings page numbers. The text extraction garbled §III-C (PDF p.4), so that section, Figs. 6–8 and §IV were checked against renders of PDF p.4–6.

## (a) Citation + DOI
Minxuan Zhou, Xuan Wang, Tajana Rosing (all University of California, San Diego; Zhou and Wang are marked as equal contribution). "OverlaPIM: Overlap Optimization for Processing In-Memory Neural Network Acceleration." In *2023 Design, Automation & Test in Europe Conference (DATE 2023)*. Page numbers are not shown in the PDF. DOI: 10.23919/DATE56975.2023.10137223. The PDF's first page shows the venue line and the ISBN 978-3-9819263-7-8/DATE23 © 2023 EDAA, but no DOI; the DOI comes from the task brief.

**Extended version:** Fast-OverlaPIM, IEEE TCAD 2025, DOI 10.1109/TCAD.2024.3426308 (arXiv 2407.00604). Authors are Xuan Wang, Minxuan Zhou, Tajana Rosing. It replaces the data-space traversal with a faster analytical overlap algorithm. These notes cover only the DATE paper.

## (b) Baselines it compares against
Paper: "We compare OverlaPIM to several baselines based on state-of-the-art PIM mapping optimization [13], implemented in Timeloop [10]" (§IV-A-2, PDF p.5).

**Cited works:**
- [13] M. Zhou et al., "PIM-DL: Boosting DNN inference on digital processing in-memory architectures via data layout optimizations," PACT 2021.
- [10] A. Parashar et al., "Timeloop: A systematic approach to DNN accelerator evaluation," IEEE ISPASS 2019.
- The reference list gives only "et al." for both, so full author lists are not available from this paper.

**The four configurations** (PDF p.5). All come from the same Timeloop-based tool; the first three act as baselines or ablations.
1. **"Best Original"**: the mapping found by the original framework (PIM-DL-style, in Timeloop), which ignores overlap. Latency is end-to-end sequential.
2. **"Best Original Overlap"**: the same mapping as Best Original, but its latency is re-evaluated with overlap, as analyzed by OverlaPIM.
3. **"Best Overlap"**: a mapping searched with the overlap-aware latency as objective, without transformation. This is an ablation.
4. **"Best Transform"**: the proposed method, an overlap-aware search plus the overlap-based mapping transformation.

All methods "explore the same number of valid mappings ... in the main loop". Best Transform also checks extra transformed mappings for each valid mapping.

**Where the baselines appear:**
- Fig. 6, overall (PDF p.5).
- Fig. 7, per layer (PDF p.6).
- Fig. 8, memory-capacity sensitivity (PDF p.6).
- Fig. 2 (PDF p.2) is a motivation result: plain Timeloop [10] per-layer best mappings on ResNet-18 give trivial overlap (< 20%) in 13 of 20 layers.

**Headline numbers:**
- Best Transform is **2.10× to 4.11× faster than Best Original** (abstract and §V). The range covers ResNet-18 to VGG-16.
- ResNet-18 (Fig. 6, §IV-B, PDF p.5):
  - Best Original Overlap is 1.51× faster than Best Original.
  - Best Overlap adds 1.22× over Best Original Overlap.
  - Best Transform adds 1.14× over Best Overlap.
  - The 2.10× figure equals the product of these three steps; the paper does not state that.
- VGG-16 (Fig. 6): Best Original Overlap and Best Overlap are both about 1.36× faster than Best Original. Best Transform is 4.11× faster than Best Original.
- Per layer (Fig. 7, §IV-C, PDF p.6):
  - ResNet-18: the overlap-based methods win on 15 of 20 layers, and on those layers Best Transform is 2.30× better than Best Original Overlap. The text calls the existing method "(Best Overlap)" there, which looks like a typo for Best Original or Best Original Overlap.
  - VGG-16: transformation improves 10 of 13 layers.
  - Outlier bars are labeled 16.0 (ResNet CONV16) and 14.2 and 18.9 (VGG CONV8 and CONV9).
- Memory-capacity sensitivity (Fig. 8, §IV-D, PDF p.6), ResNet-18:
  - 4-channel setting: Best Transform is 2.63×, 1.54× and 1.21× faster than Best Original, Best Original Overlap and Best Overlap.
  - 1-channel setting: 1.94×, 1.36× and 1.21×.

**Other cited mappers.** Interstellar [12] and CoSA [6] are mentioned in the intro (PDF p.1) as prior mapping frameworks, but they are not evaluated.
- [12] X. Yang et al., "Interstellar...", ASPLOS 2020.
- [6] Q. Huang et al., "CoSA: Scheduling by constrained optimization for spatial accelerators," ISCA 2021.

## (c) Target hardware
**Class:** DRAM processing-using-memory. It is bit-serial and row-parallel, with majority-based in-DRAM addition [1] and SIMDRAM/ComputeDRAM-style commands [3], [4] (§II-B, PDF p.2). The whole network is spatially distributed across memory: each layer gets its own memory, and outputs are moved to the next layer's input locations (§III-A, PDF p.3).

**Config** (§IV-A-3, PDF p.5):
- HBM [8] with majority-based bit-serial compute.
- Each layer gets a fixed number of HBM channels, from 1 to 4. The default is 2, implied by Fig. 8 and §IV-D.
- 8 banks per channel, 32 MB per bank.
- System: four 8 GB HBM2 stacks, 128 channels in total, connected through a host over a 256 GB/s bus.
- HBM timing (activate, precharge, internal and external bandwidth) is taken from O'Connor et al. [9], "Fine-grained DRAM," MICRO 2017.

**Cost model:**
- A new PIM performance model inside Timeloop replaces Timeloop's read/write latency model. It covers in-memory compute plus data movement for output→input transfer and partial-sum reduction (§III-A, PDF p.3).
- Overlap is analyzed at **bank** granularity (§III-C, PDF p.4).
- Only latency is modeled; energy is not reported.

## (d) Search method and objective
**Base search:** Timeloop's "near-exhaustive search" over mappings, meaning loop decomposition (temporal and spatial tiling) and permutation (§II-A, §III, PDF p.2–3). It is restricted by hand-made per-layer mapping constraints "to reduce the overall search time" (§IV-A-4, PDF p.5). Search ends at Timeloop-style termination conditions (PDF p.3).

**Additions:**
1. **Fine-grained data-space generation** (§III-B, PDF p.3–4): an analytical O(n) formula replaces Timeloop's recursive calls. Analysis time per mapping drops from about 600 s to under 60 s.
2. **Overlap-based latency** (§III-C, PDF p.4): for each input data space of layer n+1, the tool finds the time step at which layer n has produced it. Computation that becomes ready earlier can overlap with layer n.
3. **Overlap-based mapping transformation** (§III-D, PDF p.4–5): data spaces are sorted by input ready time and memory is reallocated round-robin so partial sums stay together. The paper claims O(log N) cost. It is needed because overlap analysis increases per-mapping evaluation time by 2.06× to 41.49× over plain Timeloop.
4. **Whole-network search** (§III-E, PDF p.5): a greedy, layer-by-layer ("linear") search. Layer n+1 is optimized given the best mapping already found for layer n, which avoids the k^N joint space. Global optimization is left to future work.

**Objective:** whole-network latency with overlap. Baselines use sequential end-to-end latency.

**Search budget:** stated only as "the same number of valid mappings for all methods". The count and the wall-clock search time are not stated.

## (e) Code availability
Not stated in the paper. The paper says the tool is implemented in the open-source Timeloop and mentions a "self-designed toolkit" for generating inputs (PDF p.5), but gives no URL. A quick web search found no official OverlaPIM or Fast-OverlaPIM repository; only the paper pages (arXiv 2407.00604, NSF PAR, DATE archive) turned up. Status: none found.

## (f) GPU / CPU numbers reported
None reported. All results are speedups normalized to Best Original. The paper does not say which machine ran the search. The only timing data are the per-mapping analysis cost (about 600 s with recursive calls vs. under 60 s with the new method) and the 2.06× to 41.49× evaluation overhead.

## Notes for the survey
- **Workloads:** only ResNet-18 [5] and VGG-16 [11]. Conv layers only (20 for ResNet-18, 13 for VGG-16). Batch size is not stated.
- **Metric:** latency speedup only, with no energy. All results are normalized, and no absolute latencies are given.
- **Baselines:** every baseline is the authors' own Timeloop-based PIM-DL [13] re-implementation, including ablations of the same tool. There is no external tool and no measured hardware.
- **Reproducibility caveats:**
  - No public code was found.
  - The hand-built per-layer mapping constraints are not listed.
  - The search budget is not stated.
  - Results depend on the greedy layer-by-layer order.
  - For a stronger and possibly reproducible version, see the TCAD 2025 Fast-OverlaPIM paper.
- **Value to the survey:** it is the clearest example of inter-layer overlap (pipelining) as a mapping objective for DRAM-PIM. Its target hardware is bit-serial DRAM-PIM on HBM.
