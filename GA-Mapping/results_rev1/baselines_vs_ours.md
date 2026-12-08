# Imported baselines vs ours, per model (baselines as published)

Git `bb47fede50`. Baselines: own mapping per layer, weights loaded before every layer every inference, no allocator, no passes; inter-subarray copies counted per operation (rows 0-255 = subarray 0). Ours: whole model resident (`results_rev1/p3b_ga1024/B_<model>.json`). Ratio = baseline / ours (> 1: ours better). Left out for now: bert.


## OptiPIM

| Model | Substrate | Layers | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|---|
| alexnet | MAGIC | 8/8 | 1.36 | 4.07 | 1.36 | 2.59 |
| vgg16 | MAGIC | 16/16 | 0.85 | 2.14 | 0.85 | 1.43 |
| resnet50 | MAGIC | 54/54 | 1.55 | 3.02 | 1.55 | 1.43 |
| resnet152 | MAGIC | 156/156 | 1.57 | 1.90 | 1.57 | 0.60 |
| mobilenet_v2 | MAGIC | 53/53 | 1.94 | 2.72 | 1.94 | 2.32 |
| efficientnet_b0 | MAGIC | 50/50 | 1.94 | 3.18 | 1.94 | 2.76 |
| unet | MAGIC | 23/23 | 1.00 | 2.36 | 1.00 | 1.51 |
| alexnet | SIM-DRAM | 8/8 | 1.89 | 2.12 | 1.89 | 1.77 |
| vgg16 | SIM-DRAM | 16/16 | 1.40 | 1.04 | 1.40 | 1.03 |
| resnet50 | SIM-DRAM | 54/54 | 1.76 | 1.14 | 1.75 | 0.76 |
| resnet152 | SIM-DRAM | 156/156 | 1.75 | 1.04 | 1.75 | 0.24 |
| mobilenet_v2 | SIM-DRAM | 53/53 | 1.91 | 1.84 | 1.91 | 1.67 |
| efficientnet_b0 | SIM-DRAM | 50/50 | 2.00 | 2.32 | 2.00 | 2.14 |
| unet | SIM-DRAM | 23/23 | 1.47 | 1.06 | 1.47 | 1.04 |

## ASIC/CoSA

| Model | Substrate | Layers | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|---|
| alexnet | MAGIC | 8/8 | 1.56 | 4.84 | 1.56 | 3.36 |
| vgg16 | MAGIC | 16/16 | 1.45 | 4.34 | does not fit | - |
| resnet50 | MAGIC | 54/54 | 1.69 | 5.43 | 1.69 | 2.65 |
| resnet152 | MAGIC | 156/156 | 1.52 | 4.81 | 1.52 | 1.56 |
| mobilenet_v2 | MAGIC | 53/53 | 1.92 | 2.92 | 1.92 | 2.58 |
| efficientnet_b0 | MAGIC | 50/50 | 1.90 | 4.21 | 1.90 | 3.85 |
| unet | MAGIC | 23/23 | 1.47 | 3.66 | 1.47 | 2.38 |
| alexnet | SIM-DRAM | 8/8 | 1.98 | 1.97 | 1.98 | 1.67 |
| vgg16 | SIM-DRAM | 16/16 | 2.15 | 1.17 | does not fit | - |
| resnet50 | SIM-DRAM | 54/54 | 1.92 | 3.45 | 1.91 | 2.39 |
| resnet152 | SIM-DRAM | 156/156 | 1.82 | 5.91 | 1.82 | 1.40 |
| mobilenet_v2 | SIM-DRAM | 53/53 | 1.84 | 2.19 | 1.84 | 2.05 |
| efficientnet_b0 | SIM-DRAM | 50/50 | 2.01 | 3.73 | 2.01 | 3.58 |
| unet | SIM-DRAM | 23/23 | 1.89 | 1.10 | 1.90 | 1.09 |

## HEUR-1

| Model | Substrate | Layers | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|---|
| alexnet | MAGIC | 8/8 | 1.64 | 18.66 | 1.64 | 14.88 |
| vgg16 | MAGIC | 16/16 | 0.96 | 26.94 | 0.96 | 18.32 |
| resnet50 | MAGIC | 54/54 | 1.44 | 19.53 | 1.44 | 9.25 |
| resnet152 | MAGIC | 156/156 | 1.48 | 12.17 | 1.48 | 3.81 |
| mobilenet_v2 | MAGIC | 0/53 | n/a (53 layers unmapped) | - | n/a (53 layers unmapped) | - |
| efficientnet_b0 | MAGIC | 0/50 | n/a (50 layers unmapped) | - | n/a (50 layers unmapped) | - |
| unet | MAGIC | 19/23 | n/a (4 layers unmapped) | - | n/a (4 layers unmapped) | - |
| alexnet | SIM-DRAM | 8/8 | 4.21 | 15.41 | 4.21 | 14.51 |
| vgg16 | SIM-DRAM | 16/16 | 8.42 | 33.22 | 8.42 | 33.20 |
| resnet50 | SIM-DRAM | 54/54 | 3.18 | 20.69 | 3.18 | 14.28 |
| resnet152 | SIM-DRAM | 156/156 | 3.29 | 19.90 | 3.29 | 4.67 |
| mobilenet_v2 | SIM-DRAM | 0/53 | n/a (53 layers unmapped) | - | n/a (53 layers unmapped) | - |
| efficientnet_b0 | SIM-DRAM | 0/50 | n/a (50 layers unmapped) | - | n/a (50 layers unmapped) | - |
| unet | SIM-DRAM | 19/23 | n/a (4 layers unmapped) | - | n/a (4 layers unmapped) | - |

## HEUR-2

| Model | Substrate | Layers | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|---|
| alexnet | MAGIC | 8/8 | 1.29 | 50.93 | 1.29 | 42.97 |
| vgg16 | MAGIC | 16/16 | 1.12 | 11.56 | does not fit | - |
| resnet50 | MAGIC | 54/54 | 1.32 | 21.90 | 1.32 | 10.55 |
| resnet152 | MAGIC | 156/156 | 1.31 | 15.44 | 1.31 | 4.96 |
| mobilenet_v2 | MAGIC | 0/53 | n/a (53 layers unmapped) | - | n/a (53 layers unmapped) | - |
| efficientnet_b0 | MAGIC | 0/50 | n/a (50 layers unmapped) | - | n/a (50 layers unmapped) | - |
| unet | MAGIC | 19/23 | n/a (4 layers unmapped) | - | n/a (4 layers unmapped) | - |
| alexnet | SIM-DRAM | 8/8 | 3.68 | 47.06 | 3.68 | 45.13 |
| vgg16 | SIM-DRAM | 16/16 | 5.47 | 11.13 | does not fit | - |
| resnet50 | SIM-DRAM | 54/54 | 2.82 | 23.49 | 2.82 | 16.29 |
| resnet152 | SIM-DRAM | 156/156 | 2.91 | 25.85 | 2.90 | 6.12 |
| mobilenet_v2 | SIM-DRAM | 0/53 | n/a (53 layers unmapped) | - | n/a (53 layers unmapped) | - |
| efficientnet_b0 | SIM-DRAM | 0/50 | n/a (50 layers unmapped) | - | n/a (50 layers unmapped) | - |
| unet | SIM-DRAM | 19/23 | n/a (4 layers unmapped) | - | n/a (4 layers unmapped) | - |
