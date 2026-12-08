# Imported baselines vs ours, per model (baselines as published)

Git `018dfa67e2`. Baselines: own mapping per layer, weights loaded before every layer every inference, no allocator, no passes; inter-subarray copies counted per operation (rows 0-255 = subarray 0). Ours: whole model resident (`results_rev1/p3b_ga1024/B_<model>.json`). Ratio = baseline / ours (> 1: ours better). Left out for now: bert.


## OptiPIM

| Model | Substrate | Objective | Layers | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | latency (ILP over cycle terms) | 8/8 | 1.68 | 4.06 | 1.68 | 2.58 |
| vgg16 | MAGIC | latency (ILP over cycle terms) | 16/16 | 1.15 | 2.14 | 1.15 | 1.43 |
| resnet50 | MAGIC | latency (ILP over cycle terms) | 54/54 | 1.81 | 3.05 | 1.81 | 1.45 |
| resnet152 | MAGIC | latency (ILP over cycle terms) | 156/156 | 1.84 | 1.92 | 1.84 | 0.61 |
| mobilenet_v2 | MAGIC | latency (ILP over cycle terms) | 53/53 | 2.02 | 2.73 | 2.02 | 2.32 |
| efficientnet_b0 | MAGIC | latency (ILP over cycle terms) | 50/50 | 2.05 | 3.18 | 2.05 | 2.76 |
| unet | MAGIC | latency (ILP over cycle terms) | 23/23 | 1.30 | 2.36 | 1.30 | 1.51 |
| alexnet | SIM-DRAM | latency (ILP over cycle terms) | 8/8 | 1.88 | 2.12 | 1.88 | 1.77 |
| vgg16 | SIM-DRAM | latency (ILP over cycle terms) | 16/16 | 1.40 | 1.04 | 1.40 | 1.03 |
| resnet50 | SIM-DRAM | latency (ILP over cycle terms) | 54/54 | 1.82 | 1.14 | 1.82 | 0.77 |
| resnet152 | SIM-DRAM | latency (ILP over cycle terms) | 156/156 | 1.83 | 1.05 | 1.83 | 0.24 |
| mobilenet_v2 | SIM-DRAM | latency (ILP over cycle terms) | 53/53 | 1.91 | 1.84 | 1.91 | 1.68 |
| efficientnet_b0 | SIM-DRAM | latency (ILP over cycle terms) | 50/50 | 2.00 | 2.32 | 2.00 | 2.14 |
| unet | SIM-DRAM | latency (ILP over cycle terms) | 23/23 | 1.49 | 1.06 | 1.49 | 1.04 |

## ASIC/CoSA

| Model | Substrate | Objective | Layers | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | utilization + traffic (CoSA) | 8/8 | 1.85 | 4.84 | 1.85 | 3.37 |
| vgg16 | MAGIC | utilization + traffic (CoSA) | 16/16 | 1.75 | 4.34 | does not fit | - |
| resnet50 | MAGIC | utilization + traffic (CoSA) | 54/54 | 1.94 | 5.43 | 1.94 | 2.65 |
| resnet152 | MAGIC | utilization + traffic (CoSA) | 156/156 | 1.79 | 4.82 | 1.79 | 1.57 |
| mobilenet_v2 | MAGIC | utilization + traffic (CoSA) | 53/53 | 2.00 | 2.93 | 2.00 | 2.58 |
| efficientnet_b0 | MAGIC | utilization + traffic (CoSA) | 50/50 | 2.05 | 4.22 | 2.05 | 3.86 |
| unet | MAGIC | utilization + traffic (CoSA) | 23/23 | 1.76 | 3.65 | does not fit | - |
| alexnet | SIM-DRAM | utilization + traffic (CoSA) | 8/8 | 1.98 | 1.98 | 1.98 | 1.67 |
| vgg16 | SIM-DRAM | utilization + traffic (CoSA) | 16/16 | 2.18 | 1.17 | does not fit | - |
| resnet50 | SIM-DRAM | utilization + traffic (CoSA) | 54/54 | 1.94 | 3.46 | 1.93 | 2.40 |
| resnet152 | SIM-DRAM | utilization + traffic (CoSA) | 156/156 | 1.85 | 5.91 | 1.85 | 1.40 |
| mobilenet_v2 | SIM-DRAM | utilization + traffic (CoSA) | 53/53 | 1.85 | 2.19 | 1.85 | 2.05 |
| efficientnet_b0 | SIM-DRAM | utilization + traffic (CoSA) | 50/50 | 2.02 | 3.74 | 2.02 | 3.58 |
| unet | SIM-DRAM | utilization + traffic (CoSA) | 23/23 | 1.91 | 1.10 | does not fit | - |

## HEUR-1

| Model | Substrate | Objective | Layers | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | none (fixed rule) | 8/8 | 2.01 | 18.59 | 2.01 | 14.86 |
| vgg16 | MAGIC | none (fixed rule) | 16/16 | 1.26 | 26.94 | does not fit | - |
| resnet50 | MAGIC | none (fixed rule) | 54/54 | 1.77 | 19.49 | 1.77 | 9.24 |
| resnet152 | MAGIC | none (fixed rule) | 156/156 | 1.82 | 12.15 | 1.82 | 3.81 |
| mobilenet_v2 | MAGIC | none (fixed rule) | 53/53 | 1.73 | 22.79 | 1.73 | 20.76 |
| efficientnet_b0 | MAGIC | none (fixed rule) | 50/50 | 1.76 | 27.17 | 1.76 | 25.43 |
| unet | MAGIC | none (fixed rule) | 23/23 | 1.41 | 22.77 | does not fit | - |
| alexnet | SIM-DRAM | none (fixed rule) | 8/8 | 4.34 | 15.49 | 4.34 | 14.60 |
| vgg16 | SIM-DRAM | none (fixed rule) | 16/16 | 8.89 | 33.99 | does not fit | - |
| resnet50 | SIM-DRAM | none (fixed rule) | 54/54 | 3.26 | 20.77 | 3.26 | 14.34 |
| resnet152 | SIM-DRAM | none (fixed rule) | 156/156 | 3.37 | 19.98 | 3.37 | 4.69 |
| mobilenet_v2 | SIM-DRAM | none (fixed rule) | 53/53 | 2.31 | 27.46 | 2.31 | 26.62 |
| efficientnet_b0 | SIM-DRAM | none (fixed rule) | 50/50 | 2.66 | 35.16 | 2.66 | 34.42 |
| unet | SIM-DRAM | none (fixed rule) | 23/23 | 5.64 | 24.20 | does not fit | - |

## HEUR-2

| Model | Substrate | Objective | Layers | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | none (fixed rule) | 8/8 | 1.62 | 50.91 | 1.62 | 42.96 |
| vgg16 | MAGIC | none (fixed rule) | 16/16 | 1.42 | 11.56 | does not fit | - |
| resnet50 | MAGIC | none (fixed rule) | 54/54 | 1.64 | 21.88 | 1.64 | 10.54 |
| resnet152 | MAGIC | none (fixed rule) | 156/156 | 1.63 | 15.43 | 1.63 | 4.95 |
| mobilenet_v2 | MAGIC | none (fixed rule) | 53/53 | 1.79 | 22.17 | 1.79 | 20.16 |
| efficientnet_b0 | MAGIC | none (fixed rule) | 50/50 | 1.83 | 26.24 | 1.83 | 24.62 |
| unet | MAGIC | none (fixed rule) | 23/23 | 1.43 | 11.20 | does not fit | - |
| alexnet | SIM-DRAM | none (fixed rule) | 8/8 | 3.80 | 47.43 | 3.80 | 45.48 |
| vgg16 | SIM-DRAM | none (fixed rule) | 16/16 | 5.73 | 11.27 | does not fit | - |
| resnet50 | SIM-DRAM | none (fixed rule) | 54/54 | 2.88 | 23.59 | 2.88 | 16.36 |
| resnet152 | SIM-DRAM | none (fixed rule) | 156/156 | 2.97 | 25.96 | 2.97 | 6.14 |
| mobilenet_v2 | SIM-DRAM | none (fixed rule) | 53/53 | 2.35 | 26.77 | 2.35 | 25.95 |
| efficientnet_b0 | SIM-DRAM | none (fixed rule) | 50/50 | 2.70 | 34.15 | 2.70 | 33.46 |
| unet | SIM-DRAM | none (fixed rule) | 23/23 | 3.32 | 10.36 | does not fit | - |
