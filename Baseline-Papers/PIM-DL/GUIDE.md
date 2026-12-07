# GUIDE — PIM-DL

## Paper facts
- **Title:** *PIM-DL: Expanding the Applicability of Commodity DRAM-PIMs for Deep Learning via Algorithm-System Co-Optimization*
- **Authors:** Cong Li, Zhe Zhou, Yang Wang, Fan Yang, Ting Cao, Mao Yang, Yun Liang, Guangyu Sun (Peking University, Microsoft Research, Nankai University)
- **Venue:** ASPLOS 2024 (29th ACM ASPLOS, Volume 2), La Jolla, CA
- **DOI:** [10.1145/3620665.3640376](https://doi.org/10.1145/3620665.3640376)
- **Code:** https://github.com/leesou/PIM-DL-ASPLOS (MIT license; artifact archived at Zenodo, DOI 10.5281/zenodo.10531532)
- **Files:** `PIM-DL.pdf` (ACM publisher version, 18 pages incl. artifact appendix), `paper_text.txt`, `Figures/Figure_01.png` … `Figure_15.png`

## The paper in plain words

**The problem.** Commercial DRAM-PIMs (UPMEM, Samsung HBM-PIM, SK hynix AiM) have only weak compute units next to the banks. They speed up memory-bound operators such as element-wise ops and GEMV, but in most DNNs the time goes to compute-heavy GEMMs (the linear layers), so a strong host CPU/GPU is still needed.

**The method.** Swap most of the multiplications for table lookups, which DRAM-PIM handles well:
1. **LUT-NN conversion.** Each linear layer's input is cut into short sub-vectors. Each sub-vector is matched to its nearest *centroid* from a small learned codebook. The products of every centroid with the weights are precomputed into lookup tables (LUTs). Inference then becomes "find nearest centroid, then look up and add", instead of a full GEMM.
2. **eLUT-NN calibration.** An improved training recipe that converts a pretrained model into a LUT-NN with little accuracy loss.
3. **PIM-DL Engine.** Runs LUT operators on the PIM and the remaining operators on the host (Fig. 6).
4. **Auto-Tuner.** Searches the mapping parameters (tiling, how LUTs are loaded into PIM banks) for each PIM platform with an analytical model (Figs. 9, 13).

**Hardware targeted.** Commodity DRAM-PIMs, abstracted as "host + many PEs, each next to its own memory" (Fig. 7):
- Real UPMEM PIM-DIMMs: 8 DIMMs, DPUs at 350 MHz, dual-socket Xeon 4210 host.
- Simulated Samsung HBM-PIM and SK hynix GDDR6-AiM.

**Main results.**
| Comparison | Speedup |
|---|---|
| vs GEMM-based inference on the same DRAM-PIMs | 22.6×–37.1× (up to 22.57× UPMEM, 37.06× HBM-PIM, 27.25× AiM) |
| vs CPU-based inference | up to 3.54× |
| vs GPU-based inference | up to 1.20× |

Workloads: BERT-Base, BERT-Large and ViT-Huge (Figs. 10–15).

## Figure list
| Fig | Shows |
|---|---|
| 1 | Compute-centric vs PIM-enabled vs PIM-DL (memory-centric) systems |
| 2 | The LUT-NN paradigm: centroids, codebooks, precomputed tables |
| 3 | How many FLOPs LUT-NN saves vs sub-vector length / centroid count |
| 4 | Roofline: LUT kernels are memory-bound, so they suit PIM |
| 5 | PIM-DL framework overview (converter, auto-tuner, inference engine) |
| 6 | Engine software stack and a Transformer case study |
| 7 | Common architecture abstraction of UPMEM / HBM-PIM / AiM |
| 8 | LUT-NN execution dataflow and operator mapping |
| 9 | LUT load schemes |
| 10–11 | End-to-end performance and energy; latency breakdown |
| 12 | Sensitivity to sub-vector length, centroids, batch, hidden dim |
| 13 | The mapping space the auto-tuner searches |
| 14–15 | PIM-DL vs normal PIM inference, and vs GPU |
