# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": 16, "t_mode": "searched", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| alexnet | magic | 122.2 | resident, 311,780 PEs (30%), E 1.000x opt, 1.09 ms; T>1 on 0/8 layers, max T 1 | resident, 234,180 PEs (89%), E 1.000x opt, 1.28 ms; T>1 on 2/8 layers, max T 5 |
| alexnet | majority | 122.2 | resident, 313,780 PEs (30%), E 1.001x opt, 39.83 ms; T>1 on 0/8 layers, max T 1 | resident, 261,940 PEs (100%), E 1.001x opt, 41.42 ms; T>1 on 1/8 layers, max T 9 |
| vgg16 | magic | 276.7 | resident, 1,047,264 PEs (100%), E 1.001x opt, 21.63 ms; T>1 on 13/16 layers, max T 8 | 7 groups, reload 277 MB/inf link, 1508 MB/inf into arrays (+3% energy), 31.22 ms, 3% hidden; T>1 on 13/16 layers, max T 16 |
| vgg16 | majority | 276.7 | resident, 565,440 PEs (54%), E 1.001x opt, 812.26 ms; T>1 on 13/16 layers, max T 16 | 4 groups, reload 277 MB/inf link, 1508 MB/inf into arrays (+2% energy), 927.19 ms, 0% hidden; T>1 on 13/16 layers, max T 16 |
| resnet50 | magic | 51.0 | resident, 1,046,960 PEs (100%), E 1.001x opt, 8.18 ms; T>1 on 45/54 layers, max T 7 | resident, 262,000 PEs (100%), E 1.001x opt, 16.42 ms; T>1 on 53/54 layers, max T 14 |
| resnet50 | majority | 51.0 | resident, 500,688 PEs (48%), E 1.000x opt, 241.06 ms; T>1 on 47/54 layers, max T 7 | resident, 261,946 PEs (100%), E 1.001x opt, 343.86 ms; T>1 on 53/54 layers, max T 16 |
| resnet152 | magic | 120.1 | resident, 1,048,480 PEs (100%), E 1.000x opt, 36.96 ms; T>1 on 155/156 layers, max T 8 | 26 groups, reload 120 MB/inf link, 1389 MB/inf into arrays (+3% energy), 84.94 ms, 2% hidden; T>1 on 155/156 layers, max T 16 |
| resnet152 | majority | 120.1 | resident, 1,048,424 PEs (100%), E 1.001x opt, 701.00 ms; T>1 on 155/156 layers, max T 14 | 4 groups, reload 120 MB/inf link, 1389 MB/inf into arrays (+2% energy), 2085.19 ms, 0% hidden; T>1 on 155/156 layers, max T 16 |
| mobilenet_v2 | magic | 6.9 | resident, 147,898 PEs (14%), E 1.001x opt, 1.78 ms; T>1 on 0/53 layers, max T 1 | resident, 147,898 PEs (56%), E 1.001x opt, 1.78 ms; T>1 on 0/53 layers, max T 1 |
| mobilenet_v2 | majority | 6.9 | resident, 143,656 PEs (14%), E 1.001x opt, 42.82 ms; T>1 on 1/53 layers, max T 2 | resident, 143,656 PEs (55%), E 1.001x opt, 42.82 ms; T>1 on 1/53 layers, max T 2 |
| efficientnet_b0 | magic | 9.2 | resident, 187,807 PEs (18%), E 1.001x opt, 1.88 ms; T>1 on 0/50 layers, max T 1 | resident, 187,807 PEs (72%), E 1.001x opt, 1.88 ms; T>1 on 0/50 layers, max T 1 |
| efficientnet_b0 | majority | 9.2 | resident, 184,941 PEs (18%), E 1.001x opt, 43.49 ms; T>1 on 1/50 layers, max T 2 | resident, 184,941 PEs (71%), E 1.001x opt, 43.49 ms; T>1 on 1/50 layers, max T 2 |
| unet | magic | 15.5 | resident, 1,044,960 PEs (100%), E 1.000x opt, 13.83 ms; T>1 on 21/23 layers, max T 8 | resident, 262,080 PEs (100%), E 1.004x opt, 22.50 ms; T>1 on 23/23 layers, max T 16 |
| unet | majority | 15.5 | resident, 617,232 PEs (59%), E 1.001x opt, 488.06 ms; T>1 on 21/23 layers, max T 14 | resident, 262,108 PEs (100%), E 1.003x opt, 590.11 ms; T>1 on 23/23 layers, max T 16 |
| bert | magic | 171.0 | resident, 1,045,632 PEs (100%), E 1.001x opt, 28.69 ms; T>1 on 96/97 layers, max T 8 | 8 groups, reload 171 MB/inf link, 1360 MB/inf into arrays (+3% energy), 57.10 ms, 1% hidden; T>1 on 96/97 layers, max T 16 |
| bert | majority | 171.0 | resident, 1,040,640 PEs (99%), E 1.001x opt, 891.54 ms; T>1 on 96/97 layers, max T 8 | 4 groups, reload 171 MB/inf link, 1360 MB/inf into arrays (+2% energy), 1640.83 ms, 0% hidden; T>1 on 96/97 layers, max T 16 |
