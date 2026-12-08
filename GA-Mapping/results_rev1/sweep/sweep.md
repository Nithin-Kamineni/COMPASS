# P7 hardware sweep: our gain over the best baseline per configuration

Tool `tools/hw_sweep.py`. Models ResNet-50 and EfficientNet-B0, seed 0. Baselines as published (D27): TriCIM (own CiMLoop template + its allocator) and PIM-DL (PACT'21, its candidates + DP), the lowest-energy baselines against ours at the default hardware (P6c). One factor changed at a time from the default. Ours: whole model, passes, allocator (D21), GA archive re-run on each configuration. **Gain = best baseline energy / our energy** (> 1: ours better; best = the baseline with the least energy for that cell); latency ratio = that baseline's latency / ours. Configuration = channels / rows per PE / input buffer; every configuration keeps 32 banks per channel, 256 columns per PE, 409.6 bit/ns per channel and the capacity (PEs per bank follow). Default: ch8_r256_bufon.


## 8 GiB

| Configuration | PEs/bank | resnet50 MAGIC: gain (best) | latency ratio | resnet50 SIM-DRAM: gain (best) | latency ratio | efficientnet_b0 MAGIC: gain (best) | latency ratio | efficientnet_b0 SIM-DRAM: gain (best) | latency ratio | Geomean gain |
|---|---|---|---|---|---|---|---|---|---|---|
| ch8_r256_bufon **(default)** | 4096 | 1.17 (TriCIM) | 1.11 | 1.23 (TriCIM) | 1.23 | 1.19 (PIM-DL) | 0.72 | 1.24 (TriCIM) | 0.82 | 1.205 |
| ch4_r256_bufon | 8192 | 1.17 (TriCIM) | 1.01 | 1.23 (TriCIM) | 1.25 | 1.19 (PIM-DL) | 0.78 | 1.24 (TriCIM) | 0.95 | 1.205 |
| ch16_r256_bufon | 2048 | 1.17 (TriCIM) | 1.23 | 1.23 (TriCIM) | 1.34 | 1.19 (PIM-DL) | 0.68 | 1.24 (TriCIM) | 0.62 | 1.205 |
| ch8_r512_bufon | 2048 | 1.26 (TriCIM) | 1.31 | 1.11 (TriCIM) | 1.14 | 1.25 (PIM-DL) | 0.67 | 1.33 (PIM-DL) | 0.57 | 1.232 |
| ch8_r256_bufoff | 4096 | 1.40 (TriCIM) | 1.65 | 1.40 (TriCIM) | 1.26 | 1.36 (PIM-DL) | 1.11 | 1.41 (TriCIM) | 0.82 | 1.393 |

## 2 GiB

| Configuration | PEs/bank | resnet50 MAGIC: gain (best) | latency ratio | resnet50 SIM-DRAM: gain (best) | latency ratio | efficientnet_b0 MAGIC: gain (best) | latency ratio | efficientnet_b0 SIM-DRAM: gain (best) | latency ratio | Geomean gain |
|---|---|---|---|---|---|---|---|---|---|---|
| ch8_r256_bufon **(default)** | 1024 | 1.17 (TriCIM) | 1.81 | 1.23 (TriCIM) | 2.23 | 1.20 (TriCIM) | 1.77 | 1.24 (TriCIM) | 2.06 | 1.209 |
| ch4_r256_bufon | 2048 | 1.17 (TriCIM) | 1.58 | 1.23 (TriCIM) | 1.83 | 1.20 (TriCIM) | 1.61 | 1.24 (TriCIM) | 1.69 | 1.209 |
| ch16_r256_bufon | 512 | 1.17 (TriCIM) | 1.98 | 1.23 (TriCIM) | 2.24 | 1.20 (TriCIM) | 1.89 | 1.24 (TriCIM) | 2.07 | 1.209 |
| ch8_r512_bufon | 512 | 1.26 (TriCIM) | 1.92 | 1.11 (TriCIM) | 2.06 | 1.28 (TriCIM) | 1.44 | 1.34 (TriCIM) | 1.58 | 1.243 |
| ch8_r256_bufoff | 1024 | 1.40 (TriCIM) | 1.93 | 1.40 (TriCIM) | 2.24 | 1.41 (TriCIM) | 1.85 | 1.41 (TriCIM) | 2.00 | 1.405 |
