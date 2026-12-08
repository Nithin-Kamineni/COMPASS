# Ramulator 2 check of the analytical cost model (session C5, P7b)

160 simulated points (SIM-DRAM; random pool of DC5-5: 160 of 969 unique (method, shape, capacity, mapping) points of ResNet-50 + EfficientNet-B0). Analytical = current cost model (ours: weights resident; baselines: + weight load before the layer, D27). Error = (simulated - analytical) / analytical.

| Metric | n | R² (log10, 1:1 line) | MAPE | median abs. error | p95 abs. error | mean signed error | max abs. error |
|---|---|---|---|---|---|---|---|
| latency | 160 | 0.8981 | 20.8% | 17.6% | 53.9% | -14.1% | 67.0% |
| energy | 160 | 0.9928 | 7.7% | 1.8% | 32.4% | +7.7% | 82.1% |
| EDP | 160 | 0.9818 | 23.4% | 17.5% | 54.9% | -7.1% | 90.2% |

**Agreement band (DC5-6):** median |error| <= 5%, p95 <= 15% per metric. latency: **outside**; energy: **outside**; EDP: **outside**. Outside: the analytical model gets a cited term for the mechanism that carries the gap (table below); the simulator settings stay at the published device values.


## Non-idealities (C5-4b): share of the simulated - analytical gap per mechanism

Gap = simulated (all mechanisms on, published values) - analytical, summed over points. A mechanism's share = (simulated all on - simulated with that mechanism off) / gap; shares need not add to 100% (mechanisms interact, and part of the gap is the device timing itself, e.g. an AAP = PRE + ACT + SASEL + BKRD instead of 49 ns). Median per-point effect = median over points of (all on - off) / analytical.

| Mechanism | what is switched off | latency: share of gap | latency: median per-point effect | energy: share of gap | energy: median per-point effect |
|---|---|---|---|---|---|
| activation | activation limits tRRD, tFAW (off: 0) | +0.0% | +0.00% | +0.0% | +0.00% |
| address_map | host data placed by Ramulator's ChRaBaRoCo mapping (off: every burst a row hit, banks in turn) | -0.7% | +0.64% | +0.0% | +0.00% |
| backpressure | finite controller queue: Ramulator's 32-entry request buffer (off: 1024, never full) | -0.1% | +0.21% | +0.0% | +0.00% |
| bus | channel-bus turnaround and column spacing: RD<->WR turnaround, tWTR, tCCD_S/L (off: 0 / one burst) | -0.4% | +0.87% | +0.0% | +0.00% |
| _bank |  | +25.1% | -21.54% | -0.0% | +0.00% |
| refresh | off by default (knob `ramulator.refresh` in experiment.json; tREFI 3.9 us cited, tRFC 350 ns only from a secondary source, dram.sources.md C5-T5) | - | - | - | - |

## Per method

| Method | n | latency median err. | latency mean signed | energy median err. | energy mean signed | EDP median err. |
|---|---|---|---|---|---|---|
| ARES | 18 | 14.4% | +0.3% | 7.6% | +17.4% | 18.8% |
| CIMWise | 18 | 26.7% | -25.5% | 1.7% | +6.0% | 30.0% |
| GAMMA | 19 | 27.2% | -24.8% | 1.6% | +4.5% | 18.9% |
| MEDEA | 18 | 24.1% | -26.6% | 1.7% | +4.6% | 17.6% |
| OptiPIM | 14 | 23.3% | -21.4% | 1.5% | +7.4% | 20.2% |
| Ours | 18 | 8.0% | +7.9% | 2.2% | +5.5% | 10.9% |
| PIM-DL | 19 | 9.4% | +3.7% | 1.8% | +5.8% | 11.2% |
| Random | 18 | 22.1% | -19.2% | 1.7% | +11.0% | 17.3% |
| Timeloop | 18 | 22.1% | -23.7% | 1.7% | +7.0% | 18.6% |

## 10 worst points: latency

| Method | Model | Layer | GiB | PEs | cols/PE | T | analytical | simulated | error | term that differs most |
|---|---|---|---|---|---|---|---|---|---|---|
| MEDEA | resnet50 | layerinfo.resnet50.l1.conv1.linalg.mlir | 8 | 6272 | 256 | 1 | 3.071e+06 | 1.014e+06 | -67.0% | load: 2.21e+06 -> 8.22e+04 |
| CIMWise | efficientnet_b0 | 039_efficientnet_b0_features_6_1_block_3_0.mlir | 8 | 5292 | 256 | 1 | 2.724e+06 | 9.974e+05 | -63.4% | load: 1.86e+06 -> 7.54e+04 |
| Timeloop | efficientnet_b0 | 001_efficientnet_b0_features_0_0.mlir | 8 | 3528 | 256 | 1 | 3.145e+06 | 1.396e+06 | -55.6% | load: 1.86e+06 -> 4.04e+04 |
| Random | efficientnet_b0 | 001_efficientnet_b0_features_0_0.mlir | 8 | 3528 | 256 | 1 | 3.145e+06 | 1.396e+06 | -55.6% | load: 1.86e+06 -> 4.04e+04 |
| GAMMA | efficientnet_b0 | 001_efficientnet_b0_features_0_0.mlir | 8 | 3528 | 256 | 1 | 3.145e+06 | 1.396e+06 | -55.6% | load: 1.86e+06 -> 4.04e+04 |
| CIMWise | efficientnet_b0 | 001_efficientnet_b0_features_0_0.mlir | 8 | 3528 | 256 | 1 | 3.145e+06 | 1.396e+06 | -55.6% | load: 1.86e+06 -> 4.04e+04 |
| MEDEA | efficientnet_b0 | 001_efficientnet_b0_features_0_0.mlir | 8 | 3528 | 256 | 1 | 3.145e+06 | 1.396e+06 | -55.6% | load: 1.86e+06 -> 4.04e+04 |
| Timeloop | efficientnet_b0 | 013_efficientnet_b0_features_3_1_block_0_0.mlir | 8 | 3675 | 256 | 1 | 2.15e+06 | 9.585e+05 | -55.4% | load: 1.29e+06 -> 2.52e+04 |
| Random | efficientnet_b0 | 006_efficientnet_b0_features_2_0_block_3_0.mlir | 8 | 3528 | 256 | 1 | 2.099e+06 | 9.668e+05 | -53.9% | load: 1.24e+06 -> 3.67e+04 |
| Timeloop | efficientnet_b0 | 028_efficientnet_b0_features_5_1_block_0_0.mlir | 8 | 7203 | 256 | 1 | 2.133e+06 | 1.026e+06 | -51.9% | load: 1.27e+06 -> 4.61e+04 |

## 10 worst points: energy

| Method | Model | Layer | GiB | PEs | cols/PE | T | analytical | simulated | error | term that differs most |
|---|---|---|---|---|---|---|---|---|---|---|
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 8 | 16000 | 80 | 1 | 4.022e+08 | 7.325e+08 | +82.1% | outputs: 8.13e+07 -> 2.62e+08 |
| ARES | efficientnet_b0 | 038_efficientnet_b0_features_6_1_block_1_0.mlir | 8 | 14112 | 100 | 1 | 3.512e+08 | 6.146e+08 | +75.0% | outputs: 8.96e+07 -> 2.33e+08 |
| Random | efficientnet_b0 | 020_efficientnet_b0_features_4_1_block_1_0.mlir | 8 | 280 | 252 | 1 | 8.798e+07 | 1.492e+08 | +69.6% | compute: 4.51e+07 -> 8.26e+07 |
| CIMWise | efficientnet_b0 | 017_efficientnet_b0_features_4_0_block_1_0.mlir | 8 | 280 | 252 | 1 | 5.384e+07 | 8.73e+07 | +62.2% | compute: 2.26e+07 -> 4.13e+07 |
| Random | efficientnet_b0 | 017_efficientnet_b0_features_4_0_block_1_0.mlir | 2 | 280 | 252 | 1 | 5.384e+07 | 8.73e+07 | +62.2% | compute: 2.26e+07 -> 4.13e+07 |
| Timeloop | efficientnet_b0 | 017_efficientnet_b0_features_4_0_block_1_0.mlir | 8 | 280 | 252 | 1 | 5.384e+07 | 8.73e+07 | +62.2% | compute: 2.26e+07 -> 4.13e+07 |
| ARES | resnet50 | layerinfo.resnet50.l53.fc0.linalg.mlir | 8 | 16000 | 128 | 1 | 5.197e+08 | 7.614e+08 | +46.5% | outputs: 1.3e+08 -> 2.62e+08 |
| OptiPIM | efficientnet_b0 | 028_efficientnet_b0_features_5_1_block_0_0.mlir | 8 | 12544 | 147 | 1 | 2.522e+09 | 3.429e+09 | +36.0% | outputs: 9.37e+08 -> 1.63e+09 |
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 2 | 8000 | 160 | 1 | 2.99e+08 | 3.958e+08 | +32.4% | outputs: 8.13e+07 -> 1.33e+08 |
| PIM-DL | efficientnet_b0 | 008_efficientnet_b0_features_2_1_block_1_0.mlir | 8 | 4704 | 144 | 1 | 5.538e+08 | 6.977e+08 | +26.0% | outputs: 8.61e+07 -> 1.58e+08 |

## 10 worst points: EDP

| Method | Model | Layer | GiB | PEs | cols/PE | T | analytical | simulated | error | term that differs most |
|---|---|---|---|---|---|---|---|---|---|---|
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 8 | 16000 | 80 | 1 | 1.306e+14 | 2.485e+14 | +90.2% | outputs: 8.13e+07 -> 2.62e+08 |
| Random | efficientnet_b0 | 020_efficientnet_b0_features_4_1_block_1_0.mlir | 8 | 280 | 252 | 1 | 1.178e+14 | 2.028e+14 | +72.1% | compute: 4.51e+07 -> 8.26e+07 |
| MEDEA | resnet50 | layerinfo.resnet50.l1.conv1.linalg.mlir | 8 | 6272 | 256 | 1 | 4.265e+15 | 1.437e+15 | -66.3% | compute: 6.78e+08 -> 6.91e+08 |
| CIMWise | efficientnet_b0 | 039_efficientnet_b0_features_6_1_block_3_0.mlir | 8 | 5292 | 256 | 1 | 3.203e+15 | 1.191e+15 | -62.8% | compute: 5.72e+08 -> 5.81e+08 |
| CIMWise | efficientnet_b0 | 017_efficientnet_b0_features_4_0_block_1_0.mlir | 8 | 280 | 252 | 1 | 3.804e+13 | 6.063e+13 | +59.4% | compute: 2.26e+07 -> 4.13e+07 |
| Random | efficientnet_b0 | 017_efficientnet_b0_features_4_0_block_1_0.mlir | 2 | 280 | 252 | 1 | 3.804e+13 | 6.063e+13 | +59.4% | compute: 2.26e+07 -> 4.13e+07 |
| Timeloop | efficientnet_b0 | 017_efficientnet_b0_features_4_0_block_1_0.mlir | 8 | 280 | 252 | 1 | 3.804e+13 | 6.063e+13 | +59.4% | compute: 2.26e+07 -> 4.13e+07 |
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 2 | 8000 | 160 | 1 | 5.043e+13 | 7.967e+13 | +58.0% | outputs: 8.13e+07 -> 1.33e+08 |
| Timeloop | efficientnet_b0 | 001_efficientnet_b0_features_0_0.mlir | 8 | 3528 | 256 | 1 | 3.339e+15 | 1.505e+15 | -54.9% | compute: 5.69e+08 -> 5.78e+08 |
| Random | efficientnet_b0 | 001_efficientnet_b0_features_0_0.mlir | 8 | 3528 | 256 | 1 | 3.339e+15 | 1.505e+15 | -54.9% | compute: 5.69e+08 -> 5.78e+08 |

## Term totals (sum over points)

| Term | analytical | simulated | sim / analytical |
|---|---|---|---|
| energy: inputs | 8.552e+10 | 8.682e+10 | 1.015 |
| energy: weights | 8.717e+10 | 8.794e+10 | 1.009 |
| energy: outputs | 1.229e+11 | 1.257e+11 | 1.023 |
| energy: compute | 2.779e+11 | 2.794e+11 | 1.005 |
| latency: load | 1.067e+08 | 2.413e+07 | 0.226 |
| latency: copies+outputs | 9.445e+06 | 2.979e+07 | 3.154 |
| latency: compute | 3.425e+08 | 3.538e+08 | 1.033 |

## Data the simulator's layout code counts vs the cost model (per column)

in_col: 160/160 equal, fil_col: 160/160 equal, out_col: 160/160 equal. Points sampled (steps or load): 0/160.

