# GUIDE — ComPASS

## Paper facts
- **Title:** *ComPASS: A Compatible PIM Protocol Architecture and Scheduling Solution for Processor-PIM Collaboration*
- **Authors:** Seunghyuk Yu, Hyeonu Kim, Kyoungho Jeun, Sunyoung Hwang, Seongmin Cho, Eojin Lee (Inha University; Eojin Lee is corresponding author)
- **Venue:** MICRO 2025 (58th IEEE/ACM International Symposium on Microarchitecture), Seoul, pp. 49–62
- **DOI:** [10.1145/3725843.3756017](https://doi.org/10.1145/3725843.3756017)
- **Code:** no ComPASS repository given. The paper builds on Samsung's PIMSimulator (https://github.com/SAITPublic/PIMSimulator), the AiM simulator and Ramulator.
- **Files:** `ComPASS.pdf` (ACM publisher version, free access, 14 pages), `paper_text.txt`, `Figures/Figure_01.png` … `Figure_11.png`
- **Not to confuse with:** COMPASS (Park et al., arXiv 2025), a compiler for crossbar IMC in `New-Project/papers/COMPASS/`. It is a different paper.

## The paper in plain words

**The problem.** Each DRAM-PIM product talks to the host in its own way:
- **HBM-PIM** must switch the whole memory between "PIM mode" and "normal mode" (about 350 ns per round trip, with all memory access stalled).
- **GDDR6-AiM** adds a dozen custom commands that need a custom memory controller.
- **LPDDR-PIM** adds other commands of its own.

PIM operations also activate many banks for a long time (for example a 4K×4K GEMV on LPDDR-PIM takes over 100 µs), which blocks normal CPU memory requests. Favour PIM and the CPU stalls; favour the CPU and PIM misses its QoS target.

**The method.**
1. **PIM-ACT command.** One new DRAM command, encoded in *unused* command/address space of the JEDEC standards (DDR5, GDDR6, LPDDR5, HBM3; Fig. 3). It activates multiple banks and starts the PIM operation at once, so normal and PIM requests can interleave without mode switches.
2. **PIM request generator in the memory controller.** Software sends *macro* PIM requests through a small API. The generator expands them into micro PIM read/write requests for any PIM-ACT-compliant device (Figs. 4, 5), so no device-specific host logic is needed.
3. **Architecture-aware optimization (AAO).** Each device can customize its PIM-ACT fields (for example ACT granularity or row timing) without breaking compatibility.
4. **Scheduling.**
   - The **static throughput balancer (ST-BLC)** alternates N PIM requests with P normal ones.
   - The **adaptive throughput balancer (AT-BLC)** adjusts N at runtime from PIM progress against its QoS deadline, then hands the spare bandwidth to the CPU (Fig. 6).

**Hardware targeted.** DRAM-PIMs on the memory bus: Samsung HBM-PIM, SK hynix GDDR6-AiM, LPDDR-PIM and LPDDR-AiM. Evaluation is by simulation:
- PIMSimulator for HBM-PIM;
- the AiM simulator for GDDR6-AiM;
- modified Ramulator for full-system runs, with GPT-3 GEMV on PIM alongside SPEC CPU / BFS / PR workloads on the host.

**Main results.**
- Existing HBM-PIM and GDDR6-AiM designs adapt to PIM-ACT without fundamental changes. Removing mode switches speeds up PIM microbenchmarks; for example HBM-PIM gains 2.54% to 11.38% across GEMV, ADD, MUL and ReLU (Fig. 7).
- With AT-BLC, LPDDR-PIM meets its PIM QoS target while CPU workloads still get bandwidth. **Up to 10.75× GEMV speedup** over a system without PIM, even with memory-intensive CPU workloads running at the same time (Figs. 8–11).
- AAO adds about a 1.2%–1.5% system performance gain (Fig. 10b).

## Figure list
| Fig | Shows |
|---|---|
| 1 | Existing PIM architectures: UPMEM, HBM-PIM, GDDR6-AiM |
| 2 | GEMV time on PIM vs DRAM refresh and SSD read latency |
| 3 | PIM-ACT encodings in DDR5, GDDR6, LPDDR5, HBM3 |
| 4 | Memory controller with the PIM request generator |
| 5 | API and pseudo-code for GEMV on HBM-PIM and GDDR6-AiM |
| 6 | Scheduling policies compared (FR-FCFS, Batch, TCM, ST-BLC) |
| 7 | Microbenchmarks with PIM-ACT and AAO |
| 8 | PIM and CPU performance and bandwidth under each scheduler |
| 9 | GEMV time mean and std across memory controllers |
| 10 | Cycle breakdown: AT-BLC vs ST-BLC, with and without AAO |
| 11 | Share of PIM ops meeting QoS vs the δ and λ parameters |
