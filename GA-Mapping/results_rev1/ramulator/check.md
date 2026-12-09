# Ramulator 2 check of the analytical cost model (session C5, P7b)

160 simulated points (SIM-DRAM; random pool of DC5-5: 160 of 969 unique (method, shape, capacity, mapping) points of ResNet-50 + EfficientNet-B0). Analytical = current cost model (ours: weights resident; baselines: + weight load before the layer, D27). Error = (simulated - analytical) / analytical.

| Metric | n | R² (log10, 1:1 line) | MAPE | median abs. error | p95 abs. error | mean signed error | max abs. error |
|---|---|---|---|---|---|---|---|
| latency | 160 | 0.9914 | 9.5% | 7.6% | 18.6% | +9.5% | 30.0% |
| energy | 160 | 0.9971 | 3.3% | 0.4% | 17.8% | +3.3% | 80.8% |
| EDP | 160 | 0.9960 | 13.5% | 9.0% | 31.9% | +13.5% | 135.0% |

**Agreement band (DC5-6):** median |error| <= 5%, p95 <= 15% per metric. latency: **outside**; energy: **outside**; EDP: **outside**. Outside: the analytical model gets a cited term for the mechanism that carries the gap (table below); the simulator settings stay at the published device values.


## Non-idealities (C5-4b): share of the simulated - analytical gap per mechanism

Gap = simulated (all mechanisms on, published values) - analytical, summed over points. A mechanism's share = (simulated all on - simulated with that mechanism off) / gap; shares need not add to 100% (mechanisms interact, and part of the gap is the device timing itself, e.g. an AAP = PRE + ACT + SASEL + BKRD instead of 49 ns). Median per-point effect = median over points of (all on - off) / analytical.

| Mechanism | what is switched off | latency: share of gap | latency: median per-point effect | energy: share of gap | energy: median per-point effect |
|---|---|---|---|---|---|
| activation | activation limits tRRD, tFAW (off: 0) | -0.0% | +0.00% | +0.0% | +0.00% |
| address_map | host data placed by Ramulator's address mapping (knob ramulator.host_map) (off: every burst a row hit, banks in turn) | +0.0% | +0.01% | +0.0% | +0.00% |
| backpressure | finite controller queue: Ramulator's 32-entry request buffer (off: 1024, never full) | +0.0% | +0.01% | +0.0% | +0.00% |
| bus | channel-bus turnaround and column spacing: RD<->WR turnaround, tWTR, tCCD_S/L (off: 0 / one burst) | +0.0% | +0.07% | +0.0% | +0.00% |
| (design alternative) per-bank AAP commands | instead of HBM-PIM all-bank mode (default): every bank gets its own PRE/ACT/SASEL/BKRD on the channel's one command bus | - | +34.6% latency vs. all-bank (median, 9 points) | - | +0.00% |
| (address mapping) ChRaBaRoCo instead of the default | Ramulator 2 mapper ChRaBaRoCo (its default): a bank's rows fill one after another | - | +0.7% latency median, +59.4% max (9 points) | - | +0.00% |
| refresh | off by default (knob `ramulator.refresh` in experiment.json; tREFI 3.9 us cited, tRFC 350 ns only from a secondary source, dram.sources.md C5-T5) | - | - | - | - |

## Per method

| Method | n | latency median err. | latency mean signed | energy median err. | energy mean signed | EDP median err. |
|---|---|---|---|---|---|---|
| ARES | 18 | 18.5% | +19.5% | 6.6% | +16.6% | 23.2% |
| CIMWise | 18 | 6.1% | +7.7% | 0.3% | +0.5% | 6.7% |
| GAMMA | 19 | 7.1% | +8.3% | 0.3% | +0.5% | 7.4% |
| MEDEA | 18 | 6.7% | +8.1% | 0.3% | +0.4% | 6.9% |
| OptiPIM | 14 | 12.7% | +12.1% | 1.4% | +6.8% | 17.7% |
| Ours | 18 | 5.4% | +5.8% | 0.2% | +0.5% | 5.9% |
| PIM-DL | 19 | 8.9% | +9.1% | 0.3% | +4.3% | 11.5% |
| Random | 18 | 6.4% | +7.6% | 0.3% | +0.6% | 7.1% |
| Timeloop | 18 | 6.1% | +8.3% | 0.3% | +0.4% | 6.7% |

## 10 worst points: latency

| Method | Model | Layer | GiB | PEs | cols/PE | T | analytical | simulated | error | term that differs most |
|---|---|---|---|---|---|---|---|---|---|---|
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 8 | 16000 | 80 | 1 | 2.182e+05 | 2.837e+05 | +30.0% | copies+outputs: 7.97e+03 -> 4.52e+04 |
| ARES | resnet50 | layerinfo.resnet50.l53.fc0.linalg.mlir | 8 | 16000 | 128 | 1 | 2.278e+05 | 2.879e+05 | +26.4% | copies+outputs: 1.28e+04 -> 4.52e+04 |
| ARES | efficientnet_b0 | 038_efficientnet_b0_features_6_1_block_1_0.mlir | 8 | 14112 | 100 | 1 | 2.138e+05 | 2.701e+05 | +26.4% | copies+outputs: 8.79e+03 -> 4.01e+04 |
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 2 | 8000 | 160 | 1 | 1.172e+05 | 1.457e+05 | +24.4% | copies+outputs: 8.01e+03 -> 2.29e+04 |
| ARES | efficientnet_b0 | 014_efficientnet_b0_features_3_1_block_1_0.mlir | 8 | 23520 | 200 | 1 | 3.402e+05 | 4.141e+05 | +21.7% | copies+outputs: 2.93e+04 -> 6.64e+04 |
| ARES | efficientnet_b0 | 012_efficientnet_b0_features_3_0_block_3_0.mlir | 2 | 23040 | 196 | 1 | 3.382e+05 | 4.114e+05 | +21.6% | copies+outputs: 2.81e+04 -> 6.52e+04 |
| ARES | efficientnet_b0 | 001_efficientnet_b0_features_0_0.mlir | 2 | 48384 | 224 | 1 | 6.896e+05 | 8.308e+05 | +20.5% | copies+outputs: 6.75e+04 -> 1.35e+05 |
| ARES | efficientnet_b0 | 029_efficientnet_b0_features_5_1_block_1_0.mlir | 8 | 14700 | 224 | 1 | 2.283e+05 | 2.733e+05 | +19.7% | copies+outputs: 2.05e+04 -> 4.23e+04 |
| ARES | resnet50 | layerinfo.resnet50.l11.conv11.linalg.mlir | 8 | 401408 | 256 | 1 | 5.737e+06 | 6.804e+06 | +18.6% | copies+outputs: 6.4e+05 -> 1.12e+06 |
| OptiPIM | resnet50 | layerinfo.resnet50.l53.fc0.linalg.mlir | 2 | 8192 | 250 | 1 | 1.266e+05 | 1.499e+05 | +18.4% | copies+outputs: 1.28e+04 -> 2.29e+04 |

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
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 8 | 16000 | 80 | 1 | 8.777e+13 | 2.063e+14 | +135.0% | outputs: 8.13e+07 -> 2.6e+08 |
| ARES | efficientnet_b0 | 038_efficientnet_b0_features_6_1_block_1_0.mlir | 8 | 14112 | 100 | 1 | 7.507e+13 | 1.635e+14 | +117.7% | outputs: 8.96e+07 -> 2.29e+08 |
| ARES | resnet50 | layerinfo.resnet50.l53.fc0.linalg.mlir | 8 | 16000 | 128 | 1 | 1.184e+14 | 2.176e+14 | +83.8% | outputs: 1.3e+08 -> 2.6e+08 |
| ARES | efficientnet_b0 | 050_efficientnet_b0_classifier_1.mlir | 2 | 8000 | 160 | 1 | 3.504e+13 | 5.649e+13 | +61.2% | outputs: 8.13e+07 -> 1.3e+08 |
| OptiPIM | efficientnet_b0 | 028_efficientnet_b0_features_5_1_block_0_0.mlir | 8 | 12544 | 147 | 1 | 4.301e+15 | 6.607e+15 | +53.6% | outputs: 9.37e+08 -> 1.63e+09 |
| ARES | efficientnet_b0 | 012_efficientnet_b0_features_3_0_block_3_0.mlir | 2 | 23040 | 196 | 1 | 2.782e+14 | 4.04e+14 | +45.2% | outputs: 2.87e+08 -> 3.75e+08 |
| ARES | efficientnet_b0 | 014_efficientnet_b0_features_3_1_block_1_0.mlir | 8 | 23520 | 200 | 1 | 2.911e+14 | 4.172e+14 | +43.3% | outputs: 2.99e+08 -> 3.82e+08 |
| PIM-DL | efficientnet_b0 | 039_efficientnet_b0_features_6_1_block_3_0.mlir | 2 | 8064 | 192 | 1 | 1.319e+15 | 1.804e+15 | +36.8% | outputs: 6.88e+08 -> 9.18e+08 |
| ARES | efficientnet_b0 | 001_efficientnet_b0_features_0_0.mlir | 2 | 48384 | 224 | 1 | 1.297e+15 | 1.71e+15 | +31.9% | outputs: 6.88e+08 -> 7.87e+08 |
| PIM-DL | efficientnet_b0 | 008_efficientnet_b0_features_2_1_block_1_0.mlir | 8 | 4704 | 144 | 1 | 3.585e+14 | 4.727e+14 | +31.8% | outputs: 8.61e+07 -> 1.53e+08 |

## Term totals (sum over points)

| Term | analytical | simulated | sim / analytical |
|---|---|---|---|
| energy: inputs | 8.552e+10 | 8.64e+10 | 1.010 |
| energy: weights | 8.717e+10 | 8.763e+10 | 1.005 |
| energy: outputs | 1.229e+11 | 1.252e+11 | 1.019 |
| energy: compute | 2.779e+11 | 2.781e+11 | 1.001 |
| latency: load | 5.671e+06 | 1.909e+07 | 3.367 |
| latency: copies+outputs | 1.465e+07 | 2.979e+07 | 2.034 |
| latency: compute | 3.425e+08 | 3.538e+08 | 1.033 |

## Data the simulator's layout code counts vs the cost model (per column)

in_col: 160/160 equal, fil_col: 160/160 equal, out_col: 160/160 equal. Points sampled (steps or load): 0/160.

