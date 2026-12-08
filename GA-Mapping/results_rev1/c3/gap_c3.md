# Session C3 baselines vs ours (P6c, gate D26)

Git `54130ee61c`, dram.json sha256 `b2c7a84459f0`. Ratio = baseline / ours (> 1: ours better). Baselines as published (D27): no passes, no allocator of ours. BERT left out for now.

## Per layer (pilot): search quality, energy per inference and that mapping's latency

CIMWise: 5 seeds at the equal budget (D22), median / worst / best; it minimizes energy + the layer's weight load (it reloads every layer), the table shows energy per inference without the load for both. PIM-DL: deterministic (its least-energy candidate layout). Latency of ours = the allocator's choice for the layer alone (8 GiB).

| Method | Layer | Substrate | Seeds | Energy median | Energy worst | Energy best | Latency median | Latency worst | Latency best |
|---|---|---|---|---|---|---|---|---|---|
| CIMWise | 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PIM-DL | 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 1 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| CIMWise | 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PIM-DL | 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 1 | 1.442 | 1.442 | 1.442 | 1.000 | 1.000 | 1.000 |
| CIMWise | 041_efficientnet_b0_features_6_2_block_1_0.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PIM-DL | 041_efficientnet_b0_features_6_2_block_1_0.mlir | MAGIC | 1 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| CIMWise | 041_efficientnet_b0_features_6_2_block_1_0.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PIM-DL | 041_efficientnet_b0_features_6_2_block_1_0.mlir | SIM-DRAM | 1 | 1.542 | 1.542 | 1.542 | 1.000 | 1.000 | 1.000 |
| CIMWise | layerinfo.resnet50.l22.conv22.linalg.mlir | MAGIC | 5 | 1.083 | 1.083 | 1.083 | 1.359 | 1.359 | 1.359 |
| PIM-DL | layerinfo.resnet50.l22.conv22.linalg.mlir | MAGIC | 1 | 1.083 | 1.083 | 1.083 | 1.235 | 1.235 | 1.235 |
| CIMWise | layerinfo.resnet50.l22.conv22.linalg.mlir | SIM-DRAM | 5 | 1.062 | 1.062 | 1.062 | 1.072 | 1.072 | 1.072 |
| PIM-DL | layerinfo.resnet50.l22.conv22.linalg.mlir | SIM-DRAM | 1 | 1.062 | 1.062 | 1.062 | 1.072 | 1.072 | 1.072 |
| CIMWise | layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 5 | 1.000 | 1.211 | 1.000 | 1.000 | 1.000 | 1.000 |
| PIM-DL | layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 1 | 1.211 | 1.211 | 1.211 | 0.909 | 0.909 | 0.909 |
| CIMWise | layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 5 | 1.159 | 1.159 | 1.000 | 1.000 | 1.000 | 1.000 |
| PIM-DL | layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 1 | 1.159 | 1.159 | 1.159 | 0.930 | 0.930 | 0.930 |
| CIMWise | layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PIM-DL | layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 1 | 1.212 | 1.212 | 1.212 | 0.845 | 0.845 | 0.845 |
| CIMWise | layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PIM-DL | layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 1 | 1.159 | 1.159 | 1.159 | 0.877 | 0.877 | 0.877 |
| CIMWise | layerinfo.vgg16.l11.conv11.linalg.mlir | MAGIC | 5 | 1.012 | 1.012 | 1.012 | 1.341 | 1.341 | 1.341 |
| PIM-DL | layerinfo.vgg16.l11.conv11.linalg.mlir | MAGIC | 1 | 1.083 | 1.083 | 1.083 | 1.305 | 1.305 | 1.305 |
| CIMWise | layerinfo.vgg16.l11.conv11.linalg.mlir | SIM-DRAM | 5 | 1.009 | 1.101 | 1.009 | 1.020 | 1.124 | 1.020 |
| PIM-DL | layerinfo.vgg16.l11.conv11.linalg.mlir | SIM-DRAM | 1 | 1.062 | 1.062 | 1.062 | 0.994 | 0.994 | 0.994 |
| CIMWise | layerinfo.vgg16.l15.fc2.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PIM-DL | layerinfo.vgg16.l15.fc2.linalg.mlir | MAGIC | 1 | 1.212 | 1.212 | 1.212 | 0.576 | 0.576 | 0.576 |
| CIMWise | layerinfo.vgg16.l15.fc2.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.181 | 1.000 | 1.000 | 1.000 | 1.000 |
| PIM-DL | layerinfo.vgg16.l15.fc2.linalg.mlir | SIM-DRAM | 1 | 1.159 | 1.159 | 1.159 | 0.503 | 0.503 | 0.503 |
| CIMWise | 009_mobilenet_v2_features_3_conv_2.mlir | MAGIC | 5 | 1.207 | 1.207 | 1.000 | 1.000 | 1.000 | 1.000 |
| PIM-DL | 009_mobilenet_v2_features_3_conv_2.mlir | MAGIC | 1 | 1.207 | 1.207 | 1.207 | 0.677 | 0.677 | 0.677 |
| CIMWise | 009_mobilenet_v2_features_3_conv_2.mlir | SIM-DRAM | 5 | 1.156 | 1.156 | 1.156 | 1.000 | 1.000 | 1.000 |
| PIM-DL | 009_mobilenet_v2_features_3_conv_2.mlir | SIM-DRAM | 1 | 1.367 | 1.367 | 1.367 | 1.000 | 1.000 | 1.000 |
| CIMWise | layerinfo.alexnet.l2.conv2.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PIM-DL | layerinfo.alexnet.l2.conv2.linalg.mlir | MAGIC | 1 | 1.083 | 1.083 | 1.083 | 1.233 | 1.233 | 1.233 |
| CIMWise | layerinfo.alexnet.l2.conv2.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.120 | 1.000 | 1.000 | 1.140 | 1.000 |
| PIM-DL | layerinfo.alexnet.l2.conv2.linalg.mlir | SIM-DRAM | 1 | 1.097 | 1.097 | 1.097 | 0.962 | 0.962 | 0.962 |
| CIMWise | layerinfo.alexnet.l5.fc0.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PIM-DL | layerinfo.alexnet.l5.fc0.linalg.mlir | MAGIC | 1 | 1.212 | 1.212 | 1.212 | 0.810 | 0.810 | 0.810 |
| CIMWise | layerinfo.alexnet.l5.fc0.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.097 | 1.000 | 1.000 | 1.000 | 0.752 |
| PIM-DL | layerinfo.alexnet.l5.fc0.linalg.mlir | SIM-DRAM | 1 | 1.159 | 1.159 | 1.159 | 0.836 | 0.836 | 0.836 |
| CIMWise | layerinfo.unet.l14.conv14.linalg.mlir | MAGIC | 5 | 1.082 | 1.082 | 1.082 | 1.335 | 1.335 | 1.335 |
| PIM-DL | layerinfo.unet.l14.conv14.linalg.mlir | MAGIC | 1 | 1.082 | 1.082 | 1.082 | 1.317 | 1.317 | 1.317 |
| CIMWise | layerinfo.unet.l14.conv14.linalg.mlir | SIM-DRAM | 5 | 1.153 | 1.153 | 1.062 | 1.124 | 1.124 | 0.994 |
| PIM-DL | layerinfo.unet.l14.conv14.linalg.mlir | SIM-DRAM | 1 | 1.062 | 1.062 | 1.062 | 0.994 | 0.994 | 0.994 |

## Per model, as published

CIMWise: own mapping per layer, weights loaded before every layer, every inference. PIM-DL: its DP (static = resident; hybrid = groups reloaded every inference). TriCIM: its allocator on our T = 1 archive points (model-stationary = resident; layer-stationary = groups with overlapped reload, Eq. 8). Ours: whole model resident, passes, allocator (`p3b_ga1024`).


### CIMWise

| Model | Substrate | 8 GiB: energy | 8 GiB: latency | 8 GiB: mode | 2 GiB: energy | 2 GiB: latency | 2 GiB: mode |
|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | 1.39 | 2.18 | per layer, reload | 1.39 | 1.34 | per layer, reload |
| alexnet | SIM-DRAM | 1.37 | 1.58 | per layer, reload | 1.35 | 1.18 | per layer, reload |
| vgg16 | MAGIC | 1.57 | 2.41 | per layer, reload | a layer has no feasible mapping | - | - |
| vgg16 | SIM-DRAM | 1.49 | 1.11 | per layer, reload | a layer has no feasible mapping | - | - |
| resnet50 | MAGIC | 1.35 | 1.62 | per layer, reload | 1.35 | 0.58 | per layer, reload |
| resnet50 | SIM-DRAM | 1.28 | 1.48 | per layer, reload | 1.31 | 0.83 | per layer, reload |
| resnet152 | MAGIC | 1.33 | 0.96 | per layer, reload | 1.33 | 0.24 | per layer, reload |
| resnet152 | SIM-DRAM | 1.25 | 1.50 | per layer, reload | 1.27 | 0.27 | per layer, reload |
| mobilenet_v2 | MAGIC | 1.39 | 2.34 | per layer, reload | 1.39 | 1.56 | per layer, reload |
| mobilenet_v2 | SIM-DRAM | 1.30 | 2.59 | per layer, reload | 1.30 | 1.61 | per layer, reload |
| efficientnet_b0 | MAGIC | 1.40 | 1.82 | per layer, reload | 1.40 | 1.34 | per layer, reload |
| efficientnet_b0 | SIM-DRAM | 1.30 | 2.39 | per layer, reload | 1.30 | 1.50 | per layer, reload |
| unet | MAGIC | 1.20 | 1.26 | per layer, reload | a layer has no feasible mapping | - | - |
| unet | SIM-DRAM | 1.23 | 1.18 | per layer, reload | a layer has no feasible mapping | - | - |

### PIM-DL

| Model | Substrate | 8 GiB: energy | 8 GiB: latency | 8 GiB: mode | 2 GiB: energy | 2 GiB: latency | 2 GiB: mode |
|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | 1.08 | 1.07 | static | 1.50 | 1.43 | hybrid |
| alexnet | SIM-DRAM | 1.16 | 1.07 | static | 1.45 | 1.10 | hybrid |
| vgg16 | MAGIC | 1.27 | 1.28 | hybrid | a layer has no candidate on the chip | - | - |
| vgg16 | SIM-DRAM | 1.20 | 1.02 | hybrid | a layer has no candidate on the chip | - | - |
| resnet50 | MAGIC | 1.47 | 1.73 | hybrid | 1.46 | 0.66 | hybrid |
| resnet50 | SIM-DRAM | 1.35 | 1.18 | hybrid | 1.35 | 0.75 | hybrid |
| resnet152 | MAGIC | 1.43 | 1.04 | hybrid | 1.43 | 0.28 | hybrid |
| resnet152 | SIM-DRAM | 1.32 | 1.15 | hybrid | 1.32 | 0.25 | hybrid |
| mobilenet_v2 | MAGIC | 1.19 | 0.68 | static | 1.30 | 0.97 | static |
| mobilenet_v2 | SIM-DRAM | 1.31 | 0.80 | static | 1.39 | 0.95 | static |
| efficientnet_b0 | MAGIC | 1.19 | 0.72 | static | 1.51 | 1.29 | static |
| efficientnet_b0 | SIM-DRAM | 1.31 | 0.96 | static | 1.55 | 1.09 | static |
| unet | MAGIC | 1.27 | 1.31 | hybrid | a layer has no candidate on the chip | - | - |
| unet | SIM-DRAM | 1.20 | 1.05 | hybrid | a layer has no candidate on the chip | - | - |

### TriCIM

| Model | Substrate | 8 GiB: energy | 8 GiB: latency | 8 GiB: mode | 2 GiB: energy | 2 GiB: latency | 2 GiB: mode |
|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | 1.00 | 1.00 | model-stationary | 1.39 | 0.99 | layer-stationary |
| alexnet | SIM-DRAM | 1.00 | 1.01 | model-stationary | 1.29 | 0.98 | layer-stationary |
| vgg16 | MAGIC | 1.23 | 1.27 | layer-stationary | a layer does not fit the chip (tile-stationary region) | - | - |
| vgg16 | SIM-DRAM | 1.17 | 1.01 | layer-stationary | a layer does not fit the chip (tile-stationary region) | - | - |
| resnet50 | MAGIC | 1.35 | 1.55 | layer-stationary | 1.36 | 0.48 | layer-stationary |
| resnet50 | SIM-DRAM | 1.27 | 1.04 | layer-stationary | 1.27 | 0.72 | layer-stationary |
| resnet152 | MAGIC | 1.33 | 0.99 | layer-stationary | 1.33 | 0.20 | layer-stationary |
| resnet152 | SIM-DRAM | 1.25 | 1.01 | layer-stationary | 1.25 | 0.24 | layer-stationary |
| mobilenet_v2 | MAGIC | 1.00 | 1.04 | model-stationary | 1.00 | 1.06 | model-stationary |
| mobilenet_v2 | SIM-DRAM | 1.00 | 1.05 | model-stationary | 1.00 | 1.08 | model-stationary |
| efficientnet_b0 | MAGIC | 1.00 | 1.02 | model-stationary | 1.00 | 1.04 | model-stationary |
| efficientnet_b0 | SIM-DRAM | 1.00 | 1.03 | model-stationary | 1.00 | 1.04 | model-stationary |
| unet | MAGIC | 1.23 | 1.16 | layer-stationary | a layer does not fit the chip (tile-stationary region) | - | - |
| unet | SIM-DRAM | 1.16 | 1.02 | layer-stationary | a layer does not fit the chip (tile-stationary region) | - | - |

## Gate D26: cases where a baseline beats ours

| Method | Case | Substrate | Seed | Kind | Energy ratio | Latency ratio |
|---|---|---|---|---|---|---|
| PIM-DL | layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 0 | layer latency | 1.2113 | 0.9092 |
| PIM-DL | layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 0 | layer latency | 1.1586 | 0.9301 |
| PIM-DL | layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 0 | layer latency | 1.2117 | 0.8450 |
| PIM-DL | layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 0 | layer latency | 1.1588 | 0.8773 |
| PIM-DL | layerinfo.vgg16.l11.conv11.linalg.mlir | SIM-DRAM | 0 | layer latency | 1.0617 | 0.9942 |
| PIM-DL | layerinfo.vgg16.l15.fc2.linalg.mlir | MAGIC | 0 | layer latency | 1.2116 | 0.5755 |
| PIM-DL | layerinfo.vgg16.l15.fc2.linalg.mlir | SIM-DRAM | 0 | layer latency | 1.1588 | 0.5029 |
| PIM-DL | 009_mobilenet_v2_features_3_conv_2.mlir | MAGIC | 0 | layer latency | 1.2065 | 0.6768 |
| PIM-DL | layerinfo.alexnet.l2.conv2.linalg.mlir | SIM-DRAM | 0 | layer latency | 1.0972 | 0.9623 |
| PIM-DL | layerinfo.alexnet.l5.fc0.linalg.mlir | MAGIC | 0 | layer latency | 1.2117 | 0.8102 |
| CIMWise | layerinfo.alexnet.l5.fc0.linalg.mlir | SIM-DRAM | 3 | layer latency | 1.0972 | 0.7522 |
| PIM-DL | layerinfo.alexnet.l5.fc0.linalg.mlir | SIM-DRAM | 0 | layer latency | 1.1588 | 0.8363 |
| CIMWise | layerinfo.unet.l14.conv14.linalg.mlir | SIM-DRAM | 2 | layer latency | 1.0616 | 0.9942 |
| CIMWise | layerinfo.unet.l14.conv14.linalg.mlir | SIM-DRAM | 3 | layer latency | 1.0616 | 0.9942 |
| PIM-DL | layerinfo.unet.l14.conv14.linalg.mlir | SIM-DRAM | 0 | layer latency | 1.0616 | 0.9942 |
| TriCIM | MODEL alexnet 2 GiB | MAGIC | 0 | model latency | 1.3912 | 0.9870 |
| TriCIM | MODEL alexnet 8 GiB | SIM-DRAM | 0 | model energy | 0.9991 | 1.0106 |
| TriCIM | MODEL alexnet 2 GiB | SIM-DRAM | 0 | model latency | 1.2909 | 0.9839 |
| CIMWise | MODEL resnet50 2 GiB | MAGIC | 0 | model latency | 1.3472 | 0.5819 |
| PIM-DL | MODEL resnet50 2 GiB | MAGIC | 0 | model latency | 1.4649 | 0.6566 |
| TriCIM | MODEL resnet50 2 GiB | MAGIC | 0 | model latency | 1.3570 | 0.4817 |
| CIMWise | MODEL resnet50 2 GiB | SIM-DRAM | 0 | model latency | 1.3132 | 0.8304 |
| PIM-DL | MODEL resnet50 2 GiB | SIM-DRAM | 0 | model latency | 1.3484 | 0.7470 |
| TriCIM | MODEL resnet50 2 GiB | SIM-DRAM | 0 | model latency | 1.2722 | 0.7245 |
| CIMWise | MODEL resnet152 8 GiB | MAGIC | 0 | model latency | 1.3285 | 0.9643 |
| TriCIM | MODEL resnet152 8 GiB | MAGIC | 0 | model latency | 1.3285 | 0.9875 |
| CIMWise | MODEL resnet152 2 GiB | MAGIC | 0 | model latency | 1.3276 | 0.2434 |
| PIM-DL | MODEL resnet152 2 GiB | MAGIC | 0 | model latency | 1.4259 | 0.2771 |
| TriCIM | MODEL resnet152 2 GiB | MAGIC | 0 | model latency | 1.3311 | 0.1971 |
| CIMWise | MODEL resnet152 2 GiB | SIM-DRAM | 0 | model latency | 1.2681 | 0.2732 |
| PIM-DL | MODEL resnet152 2 GiB | SIM-DRAM | 0 | model latency | 1.3189 | 0.2498 |
| TriCIM | MODEL resnet152 2 GiB | SIM-DRAM | 0 | model latency | 1.2509 | 0.2404 |
| PIM-DL | MODEL mobilenet_v2 8 GiB | MAGIC | 0 | model latency | 1.1882 | 0.6815 |
| TriCIM | MODEL mobilenet_v2 8 GiB | MAGIC | 0 | model energy | 0.9991 | 1.0355 |
| PIM-DL | MODEL mobilenet_v2 2 GiB | MAGIC | 0 | model latency | 1.2992 | 0.9684 |
| TriCIM | MODEL mobilenet_v2 2 GiB | MAGIC | 0 | model energy | 0.9991 | 1.0591 |
| PIM-DL | MODEL mobilenet_v2 8 GiB | SIM-DRAM | 0 | model latency | 1.3120 | 0.7975 |
| TriCIM | MODEL mobilenet_v2 8 GiB | SIM-DRAM | 0 | model energy | 0.9991 | 1.0517 |
| PIM-DL | MODEL mobilenet_v2 2 GiB | SIM-DRAM | 0 | model latency | 1.3937 | 0.9514 |
| TriCIM | MODEL mobilenet_v2 2 GiB | SIM-DRAM | 0 | model energy | 0.9991 | 1.0812 |
| PIM-DL | MODEL efficientnet_b0 8 GiB | MAGIC | 0 | model latency | 1.1852 | 0.7244 |
| TriCIM | MODEL efficientnet_b0 8 GiB | MAGIC | 0 | model energy | 0.9993 | 1.0168 |
| TriCIM | MODEL efficientnet_b0 2 GiB | MAGIC | 0 | model energy | 0.9996 | 1.0377 |
| PIM-DL | MODEL efficientnet_b0 8 GiB | SIM-DRAM | 0 | model latency | 1.3106 | 0.9613 |
| TriCIM | MODEL efficientnet_b0 8 GiB | SIM-DRAM | 0 | model energy | 0.9992 | 1.0289 |
| TriCIM | MODEL efficientnet_b0 2 GiB | SIM-DRAM | 0 | model energy | 0.9994 | 1.0385 |
