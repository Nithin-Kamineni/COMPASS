# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_v2`. Knobs: `{"capacity_GiB": [8, 2], "passes": false, "max_T": null, "t_mode": "searched", "allocator_objective": "energy_then_latency", "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| alexnet | magic | 122.2 | resident, 311,780 PEs (30%), E 1.000x opt, 1.09 ms; T>1 on 0/8 layers, max T 1 | 4 groups, reload 122 MB/inf link, 1130 MB/inf into arrays (+39% energy), 1.39 ms, 15% hidden; T>1 on 0/8 layers, max T 1 |
| alexnet | majority | 122.2 | resident, 311,780 PEs (30%), E 1.000x opt, 40.25 ms; T>1 on 0/8 layers, max T 1 | 4 groups, reload 122 MB/inf link, 1130 MB/inf into arrays (+29% energy), 40.25 ms, 6% hidden; T>1 on 0/8 layers, max T 1 |
| vgg16 | magic | 276.7 | 8 groups, reload 277 MB/inf link, 8614 MB/inf into arrays (+11% energy), 27.26 ms, 1% hidden; T>1 on 0/16 layers, max T 1 | no layer mapping fits (602,112 PEs needed) |
| vgg16 | majority | 276.7 | 12 groups, reload 277 MB/inf link, 8614 MB/inf into arrays (+9% energy), 813.72 ms, 2% hidden; T>1 on 0/16 layers, max T 1 | no layer mapping fits (602,112 PEs needed) |
| resnet50 | magic | 51.0 | 5 groups, reload 51 MB/inf link, 6211 MB/inf into arrays (+32% energy), 7.40 ms, 14% hidden; T>1 on 0/54 layers, max T 1 | 17 groups, reload 51 MB/inf link, 6211 MB/inf into arrays (+32% energy), 7.42 ms, 14% hidden; T>1 on 0/54 layers, max T 1 |
| resnet50 | majority | 51.0 | 4 groups, reload 51 MB/inf link, 6226 MB/inf into arrays (+24% energy), 247.51 ms, 3% hidden; T>1 on 0/54 layers, max T 1 | 16 groups, reload 51 MB/inf link, 6226 MB/inf into arrays (+24% energy), 247.51 ms, 4% hidden; T>1 on 0/54 layers, max T 1 |
| resnet152 | magic | 120.1 | 14 groups, reload 120 MB/inf link, 16898 MB/inf into arrays (+31% energy), 21.47 ms, 14% hidden; T>1 on 0/156 layers, max T 1 | 47 groups, reload 120 MB/inf link, 16898 MB/inf into arrays (+31% energy), 21.49 ms, 13% hidden; T>1 on 0/156 layers, max T 1 |
| resnet152 | majority | 120.1 | 12 groups, reload 120 MB/inf link, 16913 MB/inf into arrays (+23% energy), 703.53 ms, 4% hidden; T>1 on 0/156 layers, max T 1 | 41 groups, reload 120 MB/inf link, 16913 MB/inf into arrays (+23% energy), 703.53 ms, 3% hidden; T>1 on 0/156 layers, max T 1 |
| mobilenet_v2 | magic | 6.9 | resident, 143,600 PEs (14%), E 1.000x opt, 2.01 ms; T>1 on 0/53 layers, max T 1 | resident, 143,600 PEs (55%), E 1.000x opt, 2.01 ms; T>1 on 0/53 layers, max T 1 |
| mobilenet_v2 | majority | 6.9 | resident, 144,489 PEs (14%), E 1.000x opt, 47.56 ms; T>1 on 0/53 layers, max T 1 | resident, 144,489 PEs (55%), E 1.000x opt, 47.56 ms; T>1 on 0/53 layers, max T 1 |
| efficientnet_b0 | magic | 9.2 | resident, 185,696 PEs (18%), E 1.000x opt, 1.96 ms; T>1 on 0/50 layers, max T 1 | resident, 185,696 PEs (71%), E 1.000x opt, 1.96 ms; T>1 on 0/50 layers, max T 1 |
| efficientnet_b0 | majority | 9.2 | resident, 185,717 PEs (18%), E 1.000x opt, 46.66 ms; T>1 on 0/50 layers, max T 1 | resident, 185,717 PEs (71%), E 1.000x opt, 46.66 ms; T>1 on 0/50 layers, max T 1 |
| unet | magic | 15.5 | 7 groups, reload 16 MB/inf link, 5585 MB/inf into arrays (+12% energy), 15.91 ms, 5% hidden; T>1 on 0/23 layers, max T 1 | no layer mapping fits (301,056 PEs needed) |
| unet | majority | 15.5 | 8 groups, reload 16 MB/inf link, 5585 MB/inf into arrays (+9% energy), 495.90 ms, 2% hidden; T>1 on 0/23 layers, max T 1 | no layer mapping fits (301,056 PEs needed) |
| bert | magic | 171.0 | 12 groups, reload 171 MB/inf link, 21744 MB/inf into arrays (+41% energy), 17.48 ms, 14% hidden; T>1 on 0/97 layers, max T 1 | 48 groups, reload 171 MB/inf link, 21744 MB/inf into arrays (+41% energy), 17.78 ms, 12% hidden; T>1 on 0/97 layers, max T 1 |
| bert | majority | 171.0 | 12 groups, reload 171 MB/inf link, 21744 MB/inf into arrays (+31% energy), 604.09 ms, 5% hidden; T>1 on 0/97 layers, max T 1 | 49 groups, reload 171 MB/inf link, 21744 MB/inf into arrays (+31% energy), 612.88 ms, 4% hidden; T>1 on 0/97 layers, max T 1 |
