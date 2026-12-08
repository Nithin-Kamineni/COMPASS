# Imported baselines vs ours, per model (baselines as published)

Git `dbae5ef6bd`. Baselines: own mapping per layer, weights loaded before every layer every inference, no allocator, no passes; inter-subarray copies counted per operation (rows 0-255 = subarray 0). Ours: whole model resident (`results_rev1/p3b_ga1024/B_<model>.json`). Ratio = baseline / ours (> 1: ours better). Left out for now: bert.


## OptiPIM

| Model | Substrate | Layers | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|---|
| alexnet | MAGIC | 8/8 | 1.69 | 4.07 | 1.69 | 2.59 |
| vgg16 | MAGIC | 16/16 | 1.14 | 2.14 | 1.15 | 1.43 |
| resnet50 | MAGIC | 54/54 | 1.76 | 3.02 | 1.76 | 1.43 |
| resnet152 | MAGIC | 156/156 | 1.78 | 1.90 | 1.78 | 0.60 |
| mobilenet_v2 | MAGIC | 53/53 | 2.02 | 2.72 | 2.02 | 2.32 |
| efficientnet_b0 | MAGIC | 50/50 | 2.04 | 3.18 | 2.04 | 2.76 |
| unet | MAGIC | 23/23 | 1.28 | 2.36 | 1.28 | 1.51 |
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
| alexnet | MAGIC | 8/8 | 1.85 | 4.84 | 1.85 | 3.36 |
| vgg16 | MAGIC | 16/16 | 1.75 | 4.34 | does not fit | - |
| resnet50 | MAGIC | 54/54 | 1.93 | 5.43 | 1.93 | 2.65 |
| resnet152 | MAGIC | 156/156 | 1.77 | 4.81 | 1.77 | 1.56 |
| mobilenet_v2 | MAGIC | 53/53 | 2.00 | 2.92 | 2.00 | 2.58 |
| efficientnet_b0 | MAGIC | 50/50 | 2.04 | 4.21 | 2.04 | 3.85 |
| unet | MAGIC | 23/23 | 1.76 | 3.66 | 1.76 | 2.38 |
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
| alexnet | MAGIC | 8/8 | 2.01 | 18.66 | 2.01 | 14.88 |
| vgg16 | MAGIC | 16/16 | 1.26 | 26.94 | 1.27 | 18.32 |
| resnet50 | MAGIC | 54/54 | 1.77 | 19.53 | 1.77 | 9.25 |
| resnet152 | MAGIC | 156/156 | 1.82 | 12.17 | 1.82 | 3.81 |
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
| alexnet | MAGIC | 8/8 | 1.63 | 50.93 | 1.63 | 42.97 |
| vgg16 | MAGIC | 16/16 | 1.42 | 11.56 | does not fit | - |
| resnet50 | MAGIC | 54/54 | 1.64 | 21.90 | 1.64 | 10.55 |
| resnet152 | MAGIC | 156/156 | 1.64 | 15.44 | 1.64 | 4.96 |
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
