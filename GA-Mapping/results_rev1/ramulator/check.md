# Ramulator 2 check of the analytical cost model (session C5, P7b)

160 simulated points (SIM-DRAM; random pool of DC5-5: 160 of 969 unique (method, shape, capacity, mapping) points of ResNet-50 + EfficientNet-B0). Analytical = current cost model (ours: weights resident; baselines: + weight load before the layer, D27). Error = (simulated - analytical) / analytical.

| Metric | n | R² (log10, 1:1 line) | MAPE | median abs. error | p95 abs. error | mean signed error | max abs. error |
|---|---|---|---|---|---|---|---|
| latency | 160 | 0.9754 | 14.4% | 11.6% | 29.7% | +14.4% | 88.7% |
| energy | 160 | 0.9971 | 3.3% | 0.4% | 17.8% | +3.3% | 80.8% |
| EDP | 160 | 0.9925 | 18.8% | 12.7% | 61.5% | +18.8% | 181.0% |

**Agreement band (DC5-6):** median |error| <= 5%, p95 <= 15% per metric. latency: **outside**; energy: **outside**; EDP: **outside**. Outside: the analytical model gets a cited term for the mechanism that carries the gap (table below); the simulator settings stay at the published device values.


## Non-idealities (C5-4b): share of the simulated - analytical gap per mechanism

Gap = simulated (all mechanisms on, published values) - analytical, summed over points. A mechanism's share = (simulated all on - simulated with that mechanism off) / gap; shares need not add to 100% (mechanisms interact, and part of the gap is the device timing itself, e.g. an AAP = PRE + ACT + SASEL + BKRD instead of 49 ns). Median per-point effect = median over points of (all on - off) / analytical.

| Mechanism | what is switched off | latency: share of gap | latency: median per-point effect | energy: share of gap | energy: median per-point effect |
|---|---|---|---|---|---|
| activation | activation limits tRRD, tFAW (off: 0) | -0.0% | +0.00% | +0.0% | +0.00% |
| address_map | host data placed by Ramulator's ChRaBaRoCo mapping (off: every burst a row hit, banks in turn) | +0.8% | +0.78% | +0.0% | +0.00% |
| backpressure | finite controller queue: Ramulator's 32-entry request buffer (off: 1024, never full) | +0.1% | +0.44% | +0.0% | +0.00% |
| bus | channel-bus turnaround and column spacing: RD<->WR turnaround, tWTR, tCCD_S/L (off: 0 / one burst) | +0.5% | +0.94% | +0.0% | +0.00% |
| (design alternative) per-bank AAP commands | instead of HBM-PIM all-bank mode (default): every bank gets its own PRE/ACT/SASEL/BKRD on the channel's one command bus | - | +33.5% latency vs. all-bank (median, 9 points) | - | +0.00% |
| refresh | off by default (knob `ramulator.refresh` in experiment.json; tREFI 3.9 us cited, tRFC 350 ns only from a secondary source, dram.sources.md C5-T5) | - | - | - | - |

## Per method

| Method | n | latency median err. | latency mean signed | energy median err. | energy mean signed | EDP median err. |
|---|---|---|---|---|---|---|
| ARES | 18 | 20.3% | +30.8% | 6.6% | +16.6% | 30.7% |
| CIMWise | 18 | 10.7% | +10.6% | 0.3% | +0.5% | 10.8% |
| GAMMA | 19 | 10.6% | +10.8% | 0.3% | +0.5% | 11.6% |
| MEDEA | 18 | 11.3% | +11.0% | 0.3% | +0.4% | 11.8% |
| OptiPIM | 14 | 14.2% | +30.1% | 1.4% | +6.8% | 21.5% |
| Ours | 18 | 6.2% | +6.4% | 0.2% | +0.5% | 6.9% |
| PIM-DL | 19 | 11.9% | +12.8% | 0.3% | +4.3% | 15.7% |
| Random | 18 | 9.5% | +10.0% | 0.3% | +0.6% | 9.5% |
| Timeloop | 18 | 11.4% | +11.2% | 0.3% | +0.4% | 12.3% |

## 10 worst points: latency

| Method | Model | Layer | GiB | PEs | cols/PE | T | analytical | simulated | error | term that differs most |
|---|---|---|---|---|---|---|---|---|---|---|
| OptiPIM | resnet50 | layerinfo.resnet50.l53.fc0.linalg.mlir | 2 | 8192 | 250 | 1 | 1.266e+05 | 2.39e+05 | +88.7% | load: 1.28e+04 -> 1.12e+05 |
| OptiPIM | resnet50 | layerinfo.resnet50.l53.fc0.linalg.mlir | 8 | 8192 | 250 | 1 | 1.266e+05 | 2.39e+05 | +88.7% | load: 1.28e+04 -> 1.12e+05 |
| ARES | resnet50 | layerinfo.resnet50.l53.fc0.linalg.mlir | 2 | 8000 | 256 | 1 | 1.268e+05 | 2.39e+05 | +88.5% | load: 1.28e+04 -> 1.12e+05 |
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 2 | 8000 | 160 | 1 | 1.172e+05 | 2.013e+05 | +71.8% | load: 8.02e+03 -> 7.4e+04 |
| ARES | resnet50 | layerinfo.resnet50.l53.fc0.linalg.mlir | 8 | 16000 | 128 | 1 | 2.278e+05 | 3.769e+05 | +65.5% | load: 1.28e+04 -> 1.23e+05 |
| OptiPIM | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 8 | 5120 | 250 | 1 | 1.191e+05 | 1.899e+05 | +59.4% | load: 9.01e+03 -> 7e+04 |
| OptiPIM | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 2 | 5120 | 250 | 1 | 1.191e+05 | 1.899e+05 | +59.4% | load: 9.01e+03 -> 7e+04 |
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 8 | 16000 | 80 | 1 | 2.182e+05 | 3.393e+05 | +55.5% | load: 7.98e+03 -> 8.51e+04 |
| ARES | efficientnet_b0 | 038_efficientnet_b0_features_6_1_block_1_0.mlir | 8 | 14112 | 100 | 1 | 2.138e+05 | 2.773e+05 | +29.7% | copies+outputs: 8.79e+03 -> 4.01e+04 |
| PIM-DL | efficientnet_b0 | 005_efficientnet_b0_features_2_0_block_1_0.mlir | 8 | 4704 | 192 | 1 | 3.328e+05 | 4.158e+05 | +25.0% | load: 5.99e+03 -> 6.01e+04 |

## 10 worst points: energy

| Method | Model | Layer | GiB | PEs | cols/PE | T | analytical | simulated | error | term that differs most |
|---|---|---|---|---|---|---|---|---|---|---|
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 8 | 16000 | 80 | 1 | 4.022e+08 | 7.271e+08 | +80.8% | outputs: 8.13e+07 -> 2.6e+08 |
| ARES | efficientnet_b0 | 038_efficientnet_b0_features_6_1_block_1_0.mlir | 8 | 14112 | 100 | 1 | 3.512e+08 | 6.051e+08 | +72.3% | outputs: 8.96e+07 -> 2.29e+08 |
| ARES | resnet50 | layerinfo.resnet50.l53.fc0.linalg.mlir | 8 | 16000 | 128 | 1 | 5.197e+08 | 7.56e+08 | +45.5% | outputs: 1.3e+08 -> 2.6e+08 |
| OptiPIM | efficientnet_b0 | 028_efficientnet_b0_features_5_1_block_0_0.mlir | 8 | 12544 | 147 | 1 | 2.522e+09 | 3.429e+09 | +36.0% | outputs: 9.37e+08 -> 1.63e+09 |
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 2 | 8000 | 160 | 1 | 2.99e+08 | 3.876e+08 | +29.6% | outputs: 8.13e+07 -> 1.3e+08 |
| PIM-DL | efficientnet_b0 | 008_efficientnet_b0_features_2_1_block_1_0.mlir | 8 | 4704 | 144 | 1 | 5.538e+08 | 6.753e+08 | +22.0% | outputs: 8.61e+07 -> 1.53e+08 |
| ARES | efficientnet_b0 | 012_efficientnet_b0_features_3_0_block_3_0.mlir | 2 | 23040 | 196 | 1 | 8.226e+08 | 9.821e+08 | +19.4% | outputs: 2.87e+08 -> 3.75e+08 |
| PIM-DL | efficientnet_b0 | 039_efficientnet_b0_features_6_1_block_3_0.mlir | 2 | 8064 | 192 | 1 | 1.7e+09 | 2.023e+09 | +19.0% | outputs: 6.88e+08 -> 9.18e+08 |
| ARES | efficientnet_b0 | 014_efficientnet_b0_features_3_1_block_1_0.mlir | 8 | 23520 | 200 | 1 | 8.555e+08 | 1.007e+09 | +17.8% | outputs: 2.99e+08 -> 3.82e+08 |
| OptiPIM | efficientnet_b0 | 011_efficientnet_b0_features_3_0_block_1_0.mlir | 8 | 3528 | 200 | 1 | 4.718e+08 | 5.488e+08 | +16.3% | outputs: 1.79e+08 -> 2.29e+08 |

## 10 worst points: EDP

| Method | Model | Layer | GiB | PEs | cols/PE | T | analytical | simulated | error | term that differs most |
|---|---|---|---|---|---|---|---|---|---|---|
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 8 | 16000 | 80 | 1 | 8.777e+13 | 2.467e+14 | +181.0% | outputs: 8.13e+07 -> 2.6e+08 |
| ARES | resnet50 | layerinfo.resnet50.l53.fc0.linalg.mlir | 8 | 16000 | 128 | 1 | 1.184e+14 | 2.85e+14 | +140.7% | outputs: 1.3e+08 -> 2.6e+08 |
| ARES | efficientnet_b0 | 038_efficientnet_b0_features_6_1_block_1_0.mlir | 8 | 14112 | 100 | 1 | 7.507e+13 | 1.678e+14 | +123.5% | outputs: 8.96e+07 -> 2.29e+08 |
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 2 | 8000 | 160 | 1 | 3.504e+13 | 7.803e+13 | +122.7% | outputs: 8.13e+07 -> 1.3e+08 |
| OptiPIM | resnet50 | layerinfo.resnet50.l53.fc0.linalg.mlir | 2 | 8192 | 250 | 1 | 5.307e+13 | 1.015e+14 | +91.2% | outputs: 1.3e+08 -> 1.33e+08 |
| OptiPIM | resnet50 | layerinfo.resnet50.l53.fc0.linalg.mlir | 8 | 8192 | 250 | 1 | 5.307e+13 | 1.015e+14 | +91.2% | outputs: 1.3e+08 -> 1.33e+08 |
| ARES | resnet50 | layerinfo.resnet50.l53.fc0.linalg.mlir | 2 | 8000 | 256 | 1 | 5.281e+13 | 9.954e+13 | +88.5% | load: 1.28e+04 -> 1.12e+05 |
| OptiPIM | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 8 | 5120 | 250 | 1 | 3.12e+13 | 5.04e+13 | +61.5% | outputs: 8.13e+07 -> 8.33e+07 |
| OptiPIM | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 2 | 5120 | 250 | 1 | 3.12e+13 | 5.04e+13 | +61.5% | outputs: 8.13e+07 -> 8.33e+07 |
| OptiPIM | efficientnet_b0 | 028_efficientnet_b0_features_5_1_block_0_0.mlir | 8 | 12544 | 147 | 1 | 4.301e+15 | 6.621e+15 | +53.9% | outputs: 9.37e+08 -> 1.63e+09 |

## Term totals (sum over points)

| Term | analytical | simulated | sim / analytical |
|---|---|---|---|
| energy: inputs | 8.552e+10 | 8.64e+10 | 1.010 |
| energy: weights | 8.717e+10 | 8.763e+10 | 1.005 |
| energy: outputs | 1.229e+11 | 1.252e+11 | 1.019 |
| energy: compute | 2.779e+11 | 2.781e+11 | 1.001 |
| latency: load | 5.671e+06 | 2.413e+07 | 4.254 |
| latency: copies+outputs | 1.465e+07 | 2.979e+07 | 2.034 |
| latency: compute | 3.425e+08 | 3.538e+08 | 1.033 |

## Data the simulator's layout code counts vs the cost model (per column)

in_col: 160/160 equal, fil_col: 160/160 equal, out_col: 160/160 equal. Points sampled (steps or load): 0/160.

