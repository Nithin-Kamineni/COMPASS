# Imported baselines vs ours, per model (baselines as published)

Git `9b8815a60d`. Baselines: own mapping per layer, weights loaded before every layer every inference, no allocator, no passes; inter-subarray copies counted per operation (rows 0-255 = subarray 0). Ours: whole model resident (`results_rev1/p3b_ga1024/B_<model>.json`). Ratio = baseline / ours (> 1: ours better). Left out for now: bert.


## OptiPIM

| Model | Substrate | Objective | Layers | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | latency (ILP over cycle terms) | 8/8 | 1.69 | 4.07 | 1.69 | 2.59 |
| vgg16 | MAGIC | latency (ILP over cycle terms) | 16/16 | 1.14 | 2.14 | 1.15 | 1.43 |
| resnet50 | MAGIC | latency (ILP over cycle terms) | 54/54 | 1.76 | 3.02 | 1.76 | 1.43 |
| resnet152 | MAGIC | latency (ILP over cycle terms) | 156/156 | 1.78 | 1.90 | 1.78 | 0.60 |
| mobilenet_v2 | MAGIC | latency (ILP over cycle terms) | 53/53 | 2.02 | 2.72 | 2.02 | 2.32 |
| efficientnet_b0 | MAGIC | latency (ILP over cycle terms) | 50/50 | 2.04 | 3.18 | 2.04 | 2.76 |
| unet | MAGIC | latency (ILP over cycle terms) | 23/23 | 1.28 | 2.36 | 1.28 | 1.51 |
| alexnet | SIM-DRAM | latency (ILP over cycle terms) | 8/8 | 1.89 | 2.12 | 1.89 | 1.77 |
| vgg16 | SIM-DRAM | latency (ILP over cycle terms) | 16/16 | 1.40 | 1.04 | 1.40 | 1.03 |
| resnet50 | SIM-DRAM | latency (ILP over cycle terms) | 54/54 | 1.76 | 1.14 | 1.75 | 0.76 |
| resnet152 | SIM-DRAM | latency (ILP over cycle terms) | 156/156 | 1.75 | 1.04 | 1.75 | 0.24 |
| mobilenet_v2 | SIM-DRAM | latency (ILP over cycle terms) | 53/53 | 1.91 | 1.84 | 1.91 | 1.67 |
| efficientnet_b0 | SIM-DRAM | latency (ILP over cycle terms) | 50/50 | 2.00 | 2.32 | 2.00 | 2.14 |
| unet | SIM-DRAM | latency (ILP over cycle terms) | 23/23 | 1.47 | 1.06 | 1.47 | 1.04 |

## ASIC/CoSA

| Model | Substrate | Objective | Layers | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | utilization + traffic (CoSA) | 8/8 | 1.85 | 4.84 | 1.85 | 3.36 |
| vgg16 | MAGIC | utilization + traffic (CoSA) | 16/16 | 1.75 | 4.34 | does not fit | - |
| resnet50 | MAGIC | utilization + traffic (CoSA) | 54/54 | 1.93 | 5.43 | 1.93 | 2.65 |
| resnet152 | MAGIC | utilization + traffic (CoSA) | 156/156 | 1.77 | 4.81 | 1.77 | 1.56 |
| mobilenet_v2 | MAGIC | utilization + traffic (CoSA) | 53/53 | 2.00 | 2.92 | 2.00 | 2.58 |
| efficientnet_b0 | MAGIC | utilization + traffic (CoSA) | 50/50 | 2.04 | 4.21 | 2.04 | 3.85 |
| unet | MAGIC | utilization + traffic (CoSA) | 23/23 | 1.76 | 3.66 | 1.76 | 2.38 |
| alexnet | SIM-DRAM | utilization + traffic (CoSA) | 8/8 | 1.98 | 1.97 | 1.98 | 1.67 |
| vgg16 | SIM-DRAM | utilization + traffic (CoSA) | 16/16 | 2.15 | 1.17 | does not fit | - |
| resnet50 | SIM-DRAM | utilization + traffic (CoSA) | 54/54 | 1.92 | 3.45 | 1.91 | 2.39 |
| resnet152 | SIM-DRAM | utilization + traffic (CoSA) | 156/156 | 1.82 | 5.91 | 1.82 | 1.40 |
| mobilenet_v2 | SIM-DRAM | utilization + traffic (CoSA) | 53/53 | 1.84 | 2.19 | 1.84 | 2.05 |
| efficientnet_b0 | SIM-DRAM | utilization + traffic (CoSA) | 50/50 | 2.01 | 3.73 | 2.01 | 3.58 |
| unet | SIM-DRAM | utilization + traffic (CoSA) | 23/23 | 1.89 | 1.10 | 1.90 | 1.09 |

## HEUR-1

| Model | Substrate | Objective | Layers | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | none (fixed rule) | 8/8 | 2.01 | 18.66 | 2.01 | 14.88 |
| vgg16 | MAGIC | none (fixed rule) | 16/16 | 1.26 | 26.94 | 1.27 | 18.32 |
| resnet50 | MAGIC | none (fixed rule) | 54/54 | 1.77 | 19.53 | 1.77 | 9.25 |
| resnet152 | MAGIC | none (fixed rule) | 156/156 | 1.82 | 12.17 | 1.82 | 3.81 |
| mobilenet_v2 | MAGIC | none (fixed rule) | 53/53 | 1.75 | 23.22 | 1.75 | 20.82 |
| efficientnet_b0 | MAGIC | none (fixed rule) | 50/50 | 1.78 | 27.39 | 1.78 | 25.48 |
| unet | MAGIC | none (fixed rule) | 23/23 | 1.41 | 22.79 | does not fit | - |
| alexnet | SIM-DRAM | none (fixed rule) | 8/8 | 4.21 | 15.41 | 4.21 | 14.51 |
| vgg16 | SIM-DRAM | none (fixed rule) | 16/16 | 8.42 | 33.22 | 8.42 | 33.20 |
| resnet50 | SIM-DRAM | none (fixed rule) | 54/54 | 3.18 | 20.69 | 3.18 | 14.28 |
| resnet152 | SIM-DRAM | none (fixed rule) | 156/156 | 3.29 | 19.90 | 3.29 | 4.67 |
| mobilenet_v2 | SIM-DRAM | none (fixed rule) | 53/53 | 2.31 | 27.57 | 2.31 | 26.58 |
| efficientnet_b0 | SIM-DRAM | none (fixed rule) | 50/50 | 2.65 | 35.14 | 2.65 | 34.33 |
| unet | SIM-DRAM | none (fixed rule) | 23/23 | 5.39 | 23.91 | does not fit | - |

## HEUR-2

| Model | Substrate | Objective | Layers | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | none (fixed rule) | 8/8 | 1.63 | 50.93 | 1.63 | 42.97 |
| vgg16 | MAGIC | none (fixed rule) | 16/16 | 1.42 | 11.56 | does not fit | - |
| resnet50 | MAGIC | none (fixed rule) | 54/54 | 1.64 | 21.90 | 1.64 | 10.55 |
| resnet152 | MAGIC | none (fixed rule) | 156/156 | 1.64 | 15.44 | 1.64 | 4.96 |
| mobilenet_v2 | MAGIC | none (fixed rule) | 53/53 | 1.80 | 22.59 | 1.80 | 20.22 |
| efficientnet_b0 | MAGIC | none (fixed rule) | 50/50 | 1.84 | 26.46 | 1.84 | 24.67 |
| unet | MAGIC | none (fixed rule) | 23/23 | 1.43 | 11.21 | does not fit | - |
| alexnet | SIM-DRAM | none (fixed rule) | 8/8 | 3.68 | 47.06 | 3.68 | 45.13 |
| vgg16 | SIM-DRAM | none (fixed rule) | 16/16 | 5.47 | 11.13 | does not fit | - |
| resnet50 | SIM-DRAM | none (fixed rule) | 54/54 | 2.82 | 23.49 | 2.82 | 16.29 |
| resnet152 | SIM-DRAM | none (fixed rule) | 156/156 | 2.91 | 25.85 | 2.90 | 6.12 |
| mobilenet_v2 | SIM-DRAM | none (fixed rule) | 53/53 | 2.34 | 26.88 | 2.34 | 25.90 |
| efficientnet_b0 | SIM-DRAM | none (fixed rule) | 50/50 | 2.68 | 34.13 | 2.68 | 33.37 |
| unet | SIM-DRAM | none (fixed rule) | 23/23 | 3.21 | 10.30 | does not fit | - |
