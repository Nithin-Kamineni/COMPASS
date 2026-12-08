# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": 4, "t_mode": "searched", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| alexnet | magic | 122.2 | resident, 311,780 PEs (30%), E 1.000x opt, 1.09 ms; T>1 on 0/8 layers, max T 1 | 3 groups, reload 122 MB/inf link, 1030 MB/inf into arrays (+36% energy), 1.37 ms, 19% hidden; T>1 on 1/8 layers, max T 3 |
| alexnet | majority | 122.2 | resident, 313,780 PEs (30%), E 1.001x opt, 39.83 ms; T>1 on 0/8 layers, max T 1 | 3 groups, reload 122 MB/inf link, 1030 MB/inf into arrays (+27% energy), 41.85 ms, 4% hidden; T>1 on 1/8 layers, max T 3 |
| vgg16 | magic | 276.7 | 4 groups, reload 277 MB/inf link, 4431 MB/inf into arrays (+7% energy), 26.72 ms, 6% hidden; T>1 on 13/16 layers, max T 4 | 12 groups, reload 277 MB/inf link, 4431 MB/inf into arrays (+7% energy), 27.29 ms, 3% hidden; T>1 on 13/16 layers, max T 4 |
| vgg16 | majority | 276.7 | 4 groups, reload 277 MB/inf link, 4431 MB/inf into arrays (+5% energy), 836.62 ms, 1% hidden; T>1 on 13/16 layers, max T 4 | 12 groups, reload 277 MB/inf link, 4431 MB/inf into arrays (+5% energy), 837.72 ms, 1% hidden; T>1 on 13/16 layers, max T 4 |
| resnet50 | magic | 51.0 | resident, 1,047,072 PEs (100%), E 1.001x opt, 8.23 ms; T>1 on 44/54 layers, max T 4 | 17 groups, reload 51 MB/inf link, 2905 MB/inf into arrays (+15% energy), 11.04 ms, 10% hidden; T>1 on 44/54 layers, max T 4 |
| resnet50 | majority | 51.0 | resident, 1,048,368 PEs (100%), E 1.001x opt, 250.82 ms; T>1 on 36/54 layers, max T 4 | 8 groups, reload 51 MB/inf link, 2905 MB/inf into arrays (+12% energy), 284.54 ms, 2% hidden; T>1 on 44/54 layers, max T 4 |
| resnet152 | magic | 120.1 | 33 groups, reload 120 MB/inf link, 6502 MB/inf into arrays (+12% energy), 32.08 ms, 20% hidden; T>1 on 146/156 layers, max T 4 | 36 groups, reload 120 MB/inf link, 6502 MB/inf into arrays (+12% energy), 32.09 ms, 8% hidden; T>1 on 146/156 layers, max T 4 |
| resnet152 | majority | 120.1 | 4 groups, reload 120 MB/inf link, 6502 MB/inf into arrays (+9% energy), 767.98 ms, 1% hidden; T>1 on 146/156 layers, max T 4 | 14 groups, reload 120 MB/inf link, 6502 MB/inf into arrays (+9% energy), 767.98 ms, 1% hidden; T>1 on 146/156 layers, max T 4 |
| mobilenet_v2 | magic | 6.9 | resident, 147,898 PEs (14%), E 1.001x opt, 1.78 ms; T>1 on 0/53 layers, max T 1 | resident, 147,898 PEs (56%), E 1.001x opt, 1.78 ms; T>1 on 0/53 layers, max T 1 |
| mobilenet_v2 | majority | 6.9 | resident, 143,656 PEs (14%), E 1.001x opt, 42.82 ms; T>1 on 1/53 layers, max T 2 | resident, 143,656 PEs (55%), E 1.001x opt, 42.82 ms; T>1 on 1/53 layers, max T 2 |
| efficientnet_b0 | magic | 9.2 | resident, 187,807 PEs (18%), E 1.001x opt, 1.88 ms; T>1 on 0/50 layers, max T 1 | resident, 187,807 PEs (72%), E 1.001x opt, 1.88 ms; T>1 on 0/50 layers, max T 1 |
| efficientnet_b0 | majority | 9.2 | resident, 184,941 PEs (18%), E 1.001x opt, 43.49 ms; T>1 on 1/50 layers, max T 2 | resident, 184,941 PEs (71%), E 1.001x opt, 43.49 ms; T>1 on 1/50 layers, max T 2 |
| unet | magic | 15.5 | resident, 1,048,208 PEs (100%), E 1.003x opt, 14.86 ms; T>1 on 22/23 layers, max T 4 | 8 groups, reload 16 MB/inf link, 2587 MB/inf into arrays (+6% energy), 18.16 ms, 3% hidden; T>1 on 23/23 layers, max T 4 |
| unet | majority | 15.5 | resident, 1,048,208 PEs (100%), E 1.002x opt, 506.57 ms; T>1 on 22/23 layers, max T 4 | 8 groups, reload 16 MB/inf link, 2587 MB/inf into arrays (+4% energy), 537.55 ms, 1% hidden; T>1 on 23/23 layers, max T 4 |
| bert | magic | 171.0 | 12 groups, reload 171 MB/inf link, 5437 MB/inf into arrays (+11% energy), 24.59 ms, 11% hidden; T>1 on 96/97 layers, max T 4 | 30 groups, reload 171 MB/inf link, 5437 MB/inf into arrays (+11% energy), 24.59 ms, 9% hidden; T>1 on 96/97 layers, max T 4 |
| bert | majority | 171.0 | 4 groups, reload 171 MB/inf link, 5437 MB/inf into arrays (+8% energy), 827.70 ms, 1% hidden; T>1 on 96/97 layers, max T 4 | 12 groups, reload 171 MB/inf link, 5437 MB/inf into arrays (+8% energy), 827.70 ms, 1% hidden; T>1 on 96/97 layers, max T 4 |
