# GUIDE — ARES

## Paper facts
- **Title:** *ARES: A Mapping Framework of DNNs towards Diverse PIMs with General Abstractions*
- **Authors:** Xiuping Cui, Size Zheng, Tianyu Jia, Le Ye, Yun Liang (Peking University)
- **Venue:** ICCAD 2023 (IEEE/ACM International Conference on Computer-Aided Design)
- **DOI:** [10.1109/ICCAD57390.2023.10323777](https://doi.org/10.1109/ICCAD57390.2023.10323777)
- **Code:** none given in the paper
- **Files:** `ARES.pdf` (IEEE version, 9 pages; copy from the second author's site, sizezheng.github.io), `paper_text.txt`, `Figures/Figure_01.png` … `Figure_06.png`
- **Note on the request:** it said to find this paper through the bib key `pimdl` in `references.bib`. That file was not found in the workspace, and `pimdl` would normally be the key for PIM-DL, not ARES. This copy was found by its title.

## The paper in plain words

**The problem.** PIM hardware comes in very different kinds: bit-wise logic in memory arrays, analog matrix-vector crossbars, and small compute units near memory. Each existing DNN mapper is written for one kind, with fixed templates, so it can't be reused and it misses better mappings.

**The method.** Describe every PIM with two general abstractions:
1. **Compute abstraction:** a *tensorized compute function*, i.e. what one hardware primitive computes, written as a small tensor operation.
2. **Memory abstraction:** *data layout constraints*, i.e. how operands must be placed in the memory array (for example, column-aligned operands for logic PIM).

From the user's operator description and hardware description, ARES builds a mapping space and searches it (Fig. 2):
- **tensor mapping:** which loops map to the hardware primitive;
- **binding space:** which loop dimensions go to which array dimension;
- **binding and address mapping;**
- **dataflow scheduling:** resource allocation, computation order, data transfer.

**Hardware targeted.** Three PIM classes (Fig. 1), modelled on real designs:
- Logic-based PUM: logic-DRAM (SIMDRAM-like) and logic-SRAM (Neural Cache-like).
- MVM-based PUM: ReRAM crossbars (PUMA-like).
- Processing-near-memory: HBM-PIM-like.

**Main results.** Baselines are the fixed templates from Neural Cache, PUMA (channel-wise binding) and HBM-PIM (fixed binding). Workloads: ResNet50, ResNeXt-50, MobileNet, BERT, GoogleNet, DenseNet, plus single conv2d and GEMM operators.

| Platform | Single-operator gain (average) |
|---|---|
| logic-SRAM / logic-DRAM | 20.13% / 27.98% |
| MVM-ReRAM | 69.2% |
| Near-memory (PNM) | 11.98% |

Headline: up to 70% faster for single operators and up to 50% faster for whole networks.

## Figure list
| Fig | Shows |
|---|---|
| 1 | PIM hardware overview: logic PUM, MVM PUM, PNM |
| 2 | ARES working flow |
| 3 | Conv2D workload and an MVM-based PIM architecture |
| 4 | Example bindings of conv2d onto MVM-based PIM |
| 5 | Single-operator performance on the four platforms |
| 6 | End-to-end network performance vs baseline |
