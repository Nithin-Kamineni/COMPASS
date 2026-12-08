# P3b: option A vs option B (measured)

Archives `results_rev1/archives_p3b_ga1024` (GA population 1024, 200 generations, 2 restarts per budget, passes on). A = `results_rev1/fit_report_p3b_A.json` (archives_v2, passes off, same cost model). B = allocator default (least latency within 0.1% of the minimum energy, D21). BERT under B is not in these tables: its run was stopped (2026-12-08); its strict-rule and fixed-T rows are in the last table.

### 8 GiB

| Model | Substrate | Fits A | Fits B | Energy B/A | Energy B / per-layer opt | Latency B/A fixed T -> searched T | EDP B/A fixed -> searched | Layers with T>1 | max T | ReRAM reload writes A -> B (GB/inf) |
|---|---|---|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | yes | yes | 1.000 | 1.000 | 1.00 (T=1) -> 1.00 | 1.00 -> 1.00 | 0/8 | 1 | 0.0 -> 0.0 |
| alexnet | SIM-DRAM | yes | yes | 1.001 | 1.001 | 0.99 (T=1) -> 0.99 | 0.99 -> 0.99 | 0/8 | 1 | - -> - |
| efficientnet_b0 | MAGIC | yes | yes | 1.001 | 1.001 | 0.96 (T=1) -> 0.96 | 0.96 -> 0.96 | 0/50 | 1 | 0.0 -> 0.0 |
| efficientnet_b0 | SIM-DRAM | yes | yes | 1.001 | 1.001 | 0.92 (T=1) -> 0.94 | 0.93 -> 0.94 | 1/50 | 2 | - -> - |
| mobilenet_v2 | MAGIC | yes | yes | 1.001 | 1.001 | 0.88 (T=1) -> 0.88 | 0.89 -> 0.89 | 0/53 | 1 | 0.0 -> 0.0 |
| mobilenet_v2 | SIM-DRAM | yes | yes | 1.001 | 1.001 | 0.89 (T=1) -> 0.90 | 0.90 -> 0.90 | 1/53 | 2 | - -> - |
| resnet152 | MAGIC | no (14 groups) | yes | 0.753 | 1.000 | 2.08 (T=7) -> 1.72 | 1.56 -> 1.30 | 155/156 | 8 | 16.9 -> 0.0 |
| resnet152 | SIM-DRAM | no (12 groups) | yes | 0.803 | 1.001 | 1.32 (T=7) -> 1.00 | 1.06 -> 0.80 | 155/156 | 14 | - -> - |
| resnet50 | MAGIC | no (5 groups) | yes | 0.742 | 1.001 | 1.38 (T=4) -> 1.11 | 1.02 -> 0.82 | 45/54 | 7 | 6.2 -> 0.0 |
| resnet50 | SIM-DRAM | no (4 groups) | yes | 0.793 | 1.000 | 0.98 (T=4) -> 0.97 | 0.80 -> 0.77 | 47/54 | 7 | - -> - |
| unet | MAGIC | no (7 groups) | yes | 0.832 | 1.000 | 0.99 (T=7) -> 0.87 | 0.82 -> 0.72 | 21/23 | 8 | 5.6 -> 0.0 |
| unet | SIM-DRAM | no (8 groups) | yes | 0.870 | 1.001 | 2.02 (T=49) -> 0.98 | 1.76 -> 0.86 | 21/23 | 56 | - -> - |
| vgg16 | MAGIC | no (8 groups) | yes | 0.835 | 1.001 | 0.80 (T=8) -> 0.79 | 0.67 -> 0.66 | 13/16 | 8 | 8.6 -> 0.0 |
| vgg16 | SIM-DRAM | no (12 groups) | yes | 0.871 | 1.001 | 1.14 (T=49) -> 1.00 | 1.04 -> 0.87 | 13/16 | 112 | - -> - |

### 2 GiB

| Model | Substrate | Fits A | Fits B | Energy B/A | Energy B / per-layer opt | Latency B/A fixed T -> searched T | EDP B/A fixed -> searched | Layers with T>1 | max T | ReRAM reload writes A -> B (GB/inf) |
|---|---|---|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | no (4 groups) | yes | 0.719 | 1.000 | 0.92 (T=5) -> 0.92 | 0.66 -> 0.66 | 2/8 | 5 | 1.1 -> 0.0 |
| alexnet | SIM-DRAM | no (4 groups) | yes | 0.775 | 1.001 | 1.05 (T=5) -> 1.03 | 0.83 -> 0.80 | 1/8 | 9 | - -> - |
| efficientnet_b0 | MAGIC | yes | yes | 1.001 | 1.001 | 0.96 (T=1) -> 0.96 | 0.96 -> 0.96 | 0/50 | 1 | 0.0 -> 0.0 |
| efficientnet_b0 | SIM-DRAM | yes | yes | 1.001 | 1.001 | 0.92 (T=1) -> 0.94 | 0.93 -> 0.94 | 1/50 | 2 | - -> - |
| mobilenet_v2 | MAGIC | yes | yes | 1.001 | 1.001 | 0.88 (T=1) -> 0.88 | 0.89 -> 0.89 | 0/53 | 1 | 0.0 -> 0.0 |
| mobilenet_v2 | SIM-DRAM | yes | yes | 1.001 | 1.001 | 0.89 (T=1) -> 0.90 | 0.90 -> 0.90 | 1/53 | 2 | - -> - |
| resnet152 | MAGIC | no (47 groups) | yes | 0.753 | 1.001 | 6.10 (T=28) -> 5.19 | 4.59 -> 3.91 | 155/156 | 49 | 16.9 -> 0.0 |
| resnet152 | SIM-DRAM | no (41 groups) | yes | 0.803 | 1.001 | 4.99 (T=28) -> 4.17 | 4.01 -> 3.35 | 155/156 | 49 | - -> - |
| resnet50 | MAGIC | no (17 groups) | yes | 0.742 | 1.001 | 2.28 (T=7) -> 2.21 | 1.69 -> 1.64 | 53/54 | 14 | 6.2 -> 0.0 |
| resnet50 | SIM-DRAM | no (16 groups) | yes | 0.793 | 1.001 | 1.49 (T=8) -> 1.39 | 1.19 -> 1.10 | 53/54 | 16 | - -> - |
| unet | MAGIC | no | yes | A cannot run | 1.000 | | | 22/23 | 28 | - -> 0.0 |
| unet | SIM-DRAM | no | yes | A cannot run | 1.000 | | | 22/23 | 56 | - -> - |
| vgg16 | MAGIC | no | yes | A cannot run | 1.000 | | | 13/16 | 49 | - -> 0.0 |
| vgg16 | SIM-DRAM | no | yes | A cannot run | 1.001 | | | 13/16 | 112 | - -> - |

### Ablation `strict` (8 GiB): energy and latency relative to B (default)

| Model | Substrate | Fits | Energy x/B | Latency x/B | max T |
|---|---|---|---|---|---|
| alexnet | MAGIC | yes | 1.000 | 1.00 | 1 |
| alexnet | SIM-DRAM | yes | 0.999 | 1.01 | 1 |
| efficientnet_b0 | MAGIC | yes | 0.999 | 1.02 | 1 |
| efficientnet_b0 | SIM-DRAM | yes | 0.999 | 1.03 | 2 |
| mobilenet_v2 | MAGIC | yes | 0.999 | 1.04 | 1 |
| mobilenet_v2 | SIM-DRAM | yes | 0.999 | 1.05 | 2 |
| resnet152 | MAGIC | yes | 1.000 | 1.00 | 8 |
| resnet152 | SIM-DRAM | yes | 0.999 | 1.00 | 14 |
| resnet50 | MAGIC | yes | 0.999 | 1.02 | 7 |
| resnet50 | SIM-DRAM | yes | 1.000 | 1.00 | 7 |
| unet | MAGIC | yes | 1.000 | 1.00 | 8 |
| unet | SIM-DRAM | yes | 0.999 | 1.00 | 56 |
| vgg16 | MAGIC | yes | 0.999 | 1.00 | 8 |
| vgg16 | SIM-DRAM | yes | 0.999 | 1.00 | 112 |

### BERT (strict energy-first and fixed T; tolerance run pending)

### 8 GiB

| Model | Substrate | Fits A | Fits B | Energy B/A | Energy B / per-layer opt | Latency B/A fixed T -> searched T | EDP B/A fixed -> searched | Layers with T>1 | max T | ReRAM reload writes A -> B (GB/inf) |
|---|---|---|---|---|---|---|---|---|---|---|
| bert | MAGIC | no (12 groups) | yes | 0.700 | 1.000 | 2.02 (T=8) -> 6.31 | 1.42 -> 4.42 | 96/97 | 128 | 21.7 -> 0.0 |
| bert | SIM-DRAM | no (12 groups) | yes | 0.757 | 1.000 | 1.63 (T=8) -> 5.56 | 1.24 -> 4.21 | 96/97 | 128 | - -> - |

### 2 GiB

| Model | Substrate | Fits A | Fits B | Energy B/A | Energy B / per-layer opt | Latency B/A fixed T -> searched T | EDP B/A fixed -> searched | Layers with T>1 | max T | ReRAM reload writes A -> B (GB/inf) |
|---|---|---|---|---|---|---|---|---|---|---|
| bert | MAGIC | no (48 groups) | yes | 0.700 | 1.000 | 5.63 (T=32) -> 7.87 | 3.95 -> 5.51 | 96/97 | 128 | 21.7 -> 0.0 |
| bert | SIM-DRAM | no (49 groups) | yes | 0.757 | 1.000 | 4.23 (T=32) -> 6.20 | 3.21 -> 4.70 | 96/97 | 128 | - -> - |
