# GUIDE — PIM-DL

## Paper facts
- **Title:** *PIM-DL: Expanding the Applicability of Commodity DRAM-PIMs for Deep Learning via Algorithm-System Co-Optimization*
- **Authors:** Cong Li, Zhe Zhou, Yang Wang, Fan Yang, Ting Cao, Mao Yang, Yun Liang, Guangyu Sun (Peking University, Microsoft Research, Nankai University)
- **Venue:** ASPLOS 2024 (29th ACM ASPLOS, Volume 2), La Jolla, CA, pp. 879–896
- **DOI:** [10.1145/3620665.3640376](https://doi.org/10.1145/3620665.3640376)
- **Code:** https://github.com/leesou/PIM-DL-ASPLOS (stated in §1 and Artifact Appendix A.3.1). The MIT license and the Zenodo archive (DOI 10.5281/zenodo.10531532) are **not in the paper**; they come from outside sources.
- **COMPASS bib key:** `li2024pim` (in `ESO/Overleaf/references.bib`). This is **not** the PIM-DL that COMPASS uses as a baseline; see the next section.
- **Files:** `PIM-DL.pdf` (ACM publisher version, 18 pages incl. artifact appendix), `paper_text.txt`, `Figures/Figure_01.png` … `Figure_15.png`
- **Page numbers:** printed pages 879–896. PDF page N = printed page 878 + N. Section 5 (mapping and auto-tuner) is on printed pp. 884–888 (PDF pp. 6–10).
- **Text copy:** math symbols and italic variable names are lost (Eqs. 3–10, Table 2 and Algorithm 1 are unreadable in text). Read them from the PDF.

## Warning: two different papers are called "PIM-DL"
- **This folder:** Li et al., ASPLOS 2024 (LUT-NN on commodity DRAM-PIMs). Its search is an **exhaustive traversal with an analytical latency model**. It has **no genetic algorithm**, no population, no generations and no mutation.
- **OptiPIM's "PIMDL" baseline** is reference [65] in OptiPIM: Zhou, Chen, Imani, Gupta, Zhang, Rosing, *"PIM-DL: Boosting DNN Inference on Digital Processing In-Memory Architectures via Data Layout Optimizations"*, **PACT 2021**. OptiPIM §6.4.2 says it is "based on a genetic algorithm", capped "at 1 hour for each operator". OptiPIM §7.2.1 and §7.3.2 also call it "PIM-DL's random search". The OptiPIM artifact (A.1) calls it "pseudo-exhaustive (random) search" that needs about 100 hours, and ships pre-searched results.
- **COMPASS cites the PACT 2021 paper** as `pimdlGA` (`main.tex` L651, L849, L858). That paper is **not in this folder**. Its GA settings (population, generations, mutation, crossover, fitness) cannot be taken from here.
- **COMPASS `main.tex` L751** describes PIM-DL as "enumerating the legal tiling factors and loop orders ... scoring each candidate with an analytical latency model, retaining the minimum-latency configuration". That text matches **this** paper's Algorithm 1 (ASPLOS 2024), not a GA. L751 also cites the key `pimdl`, which is ARES in `references.bib`.
- ARES (ICCAD 2023) also cites the PACT 2021 paper (ARES ref [15]).

## The paper in plain words

**The problem.** Commercial DRAM-PIMs (UPMEM, Samsung HBM-PIM, SK hynix AiM) have only weak compute units next to the banks. They speed up memory-bound operators such as element-wise ops and GEMV. But in most DNNs the time goes to compute-heavy GEMMs (the linear layers), so a strong host CPU/GPU is still needed.

**The method.** Swap most of the multiplications for table lookups, which DRAM-PIM handles well:
1. **LUT-NN conversion.** Each linear layer's input is cut into short sub-vectors. Each sub-vector is matched to its nearest *centroid* from a small learned codebook. The products of every centroid with the weights are precomputed into lookup tables (LUTs). Inference then becomes "find nearest centroid, then look up and add", instead of a full GEMM.
2. **eLUT-NN calibration.** An improved training recipe that converts a pretrained model into a LUT-NN with little accuracy loss.
3. **PIM-DL Engine.** Runs the LUT operator on the PIM and the remaining operators (including the closest-centroid search) on the host (Figs. 6, 8).
4. **Auto-Tuner.** Searches the mapping parameters for each PIM platform with an analytical latency model (§5.3, Algorithm 1). The parameters are how the LUT work is split over PEs, how each PE tiles its work in its on-chip buffer, the tile order, and how LUT entries are loaded into that buffer.

**Hardware targeted.** Commodity DRAM-PIMs, abstracted as "host + many PEs, each next to its own memory" (Fig. 7):
- Real UPMEM PIM-DIMMs: 8 DIMMs, DPUs at 350 MHz, dual-socket Xeon 4210 host.
- Simulated Samsung HBM-PIM and SK hynix GDDR6-AiM, each with an NVIDIA A2 GPU host.

**Main results.**
| Comparison | Speedup |
|---|---|
| vs GEMM-based inference on the same DRAM-PIMs | 22.6×–37.1× (up to 22.57× UPMEM, 37.06× HBM-PIM, 27.25× AiM) |
| vs CPU-based inference | up to 3.54× |
| vs GPU-based inference | up to 1.20× |

Workloads: BERT-Base, BERT-Large and ViT-Huge on UPMEM (Figs. 10–13). The HBM-PIM/AiM runs (Figs. 14–15) use a Transformer with sequence length 128, batch 1–8 and hidden dims 1024–4096 (§6.7).

## Facts the baselines need

### A. What is searched
The search is only for the **LUT operator** on the PIM. The closest-centroid search (CCS) runs on the host as a GEMM (§5.2). No GEMM or convolution mapping is searched.

Workload shape of one LUT operator (Table 2, §3):
- `N` = rows of the index matrix (tokens × batch).
- `CB` = number of codebooks = `H / V` (`H` = input feature length, `V` = sub-vector length).
- `CT` = centroids per codebook.
- `F` = output feature length.

Four parameter groups (§5.3):
- **P1. Sub-LUT tiling** `(N_s-tile, F_s-tile)`. The index matrix is split along `N` and the LUT along `F`. `CB` and `CT` are never split across PEs (§5.2.1).
- **P2. Micro-kernel tiling** `(N_m-tile, F_m-tile, CB_m-tile)`. These tile each PE's work for its on-chip buffer. Index MTile = `(N_m-tile, CB_m-tile)`; output MTile = `(N_m-tile, F_m-tile)` (§5.2.2).
- **P3. Tile traversal order:** a permutation of the three MTile loops `(N_m-tile, F_m-tile, CB_m-tile)`.
- **P4. LUT load scheme:** one of three (Fig. 9):
  1. *Static:* the whole PE's LUT stays in the buffer. Needs `CB_s-tile × CT × F_s-tile` elements in the buffer (printed as `CB_s-tile`; Table 2 defines no s-tile for `CB`).
  2. *Coarse-grain:* load `CB_load-tile × CT × F_load-tile` elements at a time and keep them until those codebooks are reduced.
  3. *Fine-grain:* load `F_load-tile` values per index on demand; one such buffer per parallel request slot (e.g., per UPMEM hardware thread).

### B. Mapping rule (sub-LUT partition, §5.2.1, Fig. 8(a))
1. PEs are split into `N / N_s-tile` groups.
2. Group `i` gets index tile `i` (broadcast to all PEs of the group).
3. PE `j` of every group gets LUT tile `j` (the same LUT tile goes to PE `j` of all groups).
4. PE `j` of group `i` computes output tile `(i, j)` in full. No partial sums leave a PE, and PEs never talk to each other.
5. Constraint (Eq. 5): `#PE = (N / N_s-tile) × (F / F_s-tile)`.
6. Per-PE tiles: index `(N_s-tile, CB)`, LUT `(CB, CT, F_s-tile)`, output `(N_s-tile, F_s-tile)` (§5.2.2).
7. Inside a PE: load one index MTile and its output MTile, look up the LUTs, accumulate. For each output MTile, traverse all index MTiles with the same `N_m-tile` so all codebooks are reduced (§5.2.2).

### C. Objective: latency only (analytical model, §5.2)
- `t_total = t_sub-lut + t_micro-kernel` (Algorithm 1, line 10).
- `t_sub-lut = t_index^sub + t_lut^sub + t_output^sub` (Eq. 3).
- `t_x^sub = STileSize_x × #PE / BW_x^host`, for x ∈ {index, lut, output} (Eq. 4). The bandwidth differs per tensor because transfer patterns differ.
- `t_micro-kernel = t_transfer + t_reduce` (Eq. 6).
- `t_transfer = t_index^ld + t_lut^ld + t_output^ld + t_output^st` (Eq. 7).
- `t_x^ld = LCount_x × MTileSize_x / BW_x^pim` (Eq. 8); `t_output^st = SCount_output × MTileSize_output / BW_output^pim` (Eq. 9).
- `t_reduce = RCount × t_single-reduce` (Eq. 10).
- Load/store latency of one tile and `t_single-reduce` are **profiled** per platform (§5.2.2). Counts come from the traversal order.
- No energy term. Energy is only measured afterwards (UPMEM, §6.3).

### D. Search algorithm (Algorithm 1, §5.3)
1. Input: `(N, CB, CT, F)`. Set `Cost = MaxValue`, `MappingParams = {}`.
2. For each **legal** `(N_s-tile, F_s-tile)`:
   1. Compute `t_sub-lut` (Eq. 3).
   2. `t*_micro-kernel, Kernel* = KernelSearch(N_s-tile, F_s-tile, CB, CT)`: search the micro-kernel space (P2 × P3 × P4) and return the minimum-latency kernel.
   3. If `t_sub-lut + t*_micro-kernel < Cost`, keep it.
3. Return `Cost` and `{N_s-tile, F_s-tile, Kernel*}`.
- "Traverses all legal sub-LUT tiling factors". Tuning runs offline, once per model, about 1 s per model on dual Xeon 4210 (§5.3).
- Quality (UPMEM, BERT-large FFN1, §6.6): the chosen mapping is 6% slower than the best measured one. Latency estimate error: 3.44% average, 13.73% maximum.
- **Hyper-parameters:** none. There is no population, generation count, mutation rate or time cap. The paper reports no search budget other than the ~1 s/model.

### E. Hardware assumptions (§5.1)
- Host + PIM modules on host memory channels. Each module has many PEs, each with local banks and optional on-chip buffer/registers (Fig. 7).
- Offload model: host sends inputs → host launches kernel → host fetches results.
- **L1:** PEs in a module share one bus; broadcast from host is the fastest transfer.
- **L2:** no direct PE-to-PE path (UPMEM and HBM-PIM). Data between PEs goes through the host.
- **L3:** the slowest PE sets the finish time, so work is split evenly.
- HBM-PIM/AiM simulation assumes "PIM instructions carry the LUT indices and drive the execution of PEs" (§6.7).

### F. Platform parameters (Tables 1 and 3, §6)
| Item | UPMEM (real) | HBM-PIM (simulated) | AiM (simulated) |
|---|---|---|---|
| Host | 2 × Xeon 4210, 128 GB DDR4 | NVIDIA A2, 16 GB GDDR6 | NVIDIA A2, 16 GB GDDR6 |
| PIM | 8 PIM-DIMMs, 64 GB DDR4 | 4 HBM-PIM cubes, 8 GB HBM2 | 16 AiM chips, 16 GB GDDR6 |
| PEs | 1,024 (8 DIMMs × 2 ranks × 64) | 512 | 512 |
| PE type | RISC core (DPU) at 350 MHz | FP16 MAC | BF16 MAC |
| Peak bandwidth | 80.4 GB/s per DIMM | 2 TB/s per cube | 1 TB/s per chip |
| Peak compute | 43.8 GOP/s per DIMM | 1.2 TFLOPS per cube; 4.8 TFLOPS total (§6.7) | 1 TFLOPS per chip; 16 TFLOPS total (§6.7) |
| Data type | INT8 LUTs | FP16 | BF16 |
| Other | 64 KB on-chip buffer per PE; 8-bit path per PE, 64-bit per rank of 8 PEs; ~13.92 W/DIMM | Samsung's released PIM simulator [71] | Samsung simulator extended for AiM |
- HBM-PIM numbers come from the ISSCC 2021 chip paper (PIM-DL ref [55]), not from the ISCA 2021 paper in `HBM-PIM/`.
- LUT-NN settings: `CT = 16`, `V = 2` or `4` (§6.3). Sensitivity default `V = 4`, `CT = 16`, sequence 512, batch 64 (§6.5).
- Op counts (§3.3): GEMM `2·N·H·F`. LUT-NN: `3·N·H·CT` for index calculation (`N·H·CT` of them multiplications) plus `N·F·H/V` accumulations.

### G. Not stated in the paper
- What makes a sub-LUT factor pair "legal" (exact divisibility, PE count limit, buffer fit) beyond Eq. 5.
- How `KernelSearch` enumerates P2–P4 (exhaustive or pruned), and the candidate values for MTile and load-tile sizes.
- Values of `BW_x^host`, `BW_x^pim`, per-tile load/store latencies and `t_single-reduce` for any platform. They are profiled, not listed.
- How 512 "PEs" map onto HBM-PIM's hardware (banks, pseudo-channels, units per cube), and the HBM-PIM/AiM buffer sizes, row sizes and timing.
- Any energy model or energy numbers for HBM-PIM or AiM.
- Any GA parameters. This paper has no GA. The GA "PIM-DL" (PACT 2021) is not in this folder.

## Figure list
| Fig | Shows |
|---|---|
| 1 | Compute-centric vs PIM-enabled vs PIM-DL (memory-centric) systems |
| 2 | The LUT-NN paradigm: centroids, codebooks, precomputed tables |
| 3 | How many FLOPs LUT-NN saves vs sub-vector length / centroid count (N = H = F = 1024) |
| 4 | Roofline: LUT kernels are memory-bound (0.204–0.288 GOPs/Byte), so they suit PIM |
| 5 | PIM-DL framework overview (converter, auto-tuner, inference engine) |
| 6 | Engine software stack and a Transformer case study |
| 7 | Common architecture abstraction of UPMEM / HBM-PIM / AiM |
| 8 | LUT-NN dataflow: (a) operator mapping and sub-LUT partition, (b) micro-kernel tiling |
| 9 | LUT load schemes (static, coarse-grain, fine-grain) |
| 10 | UPMEM end-to-end: (a) throughput, (b) energy efficiency vs CPU |
| 11 | UPMEM: (a) latency breakdown (LUT / CCS / other), (b) layer-wise speedup |
| 12 | Sensitivity to sub-vector length, centroids, batch, hidden dim |
| 13 | The mapping space around the auto-tuner's choice (UPMEM, BERT-large FFN1) |
| 14–15 | HBM-PIM/AiM: PIM-DL vs GEMM-based PIM inference, and vs V100 GPU |
