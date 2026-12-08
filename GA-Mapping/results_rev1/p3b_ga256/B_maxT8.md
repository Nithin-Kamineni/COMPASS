# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": 8, "t_mode": "searched", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| alexnet | magic | 122.2 | resident, 311,780 PEs (30%), E 1.000x opt, 1.09 ms; T>1 on 0/8 layers, max T 1 | resident, 234,180 PEs (89%), E 1.000x opt, 1.28 ms; T>1 on 2/8 layers, max T 5 |
| alexnet | majority | 122.2 | resident, 313,780 PEs (30%), E 1.001x opt, 39.83 ms; T>1 on 0/8 layers, max T 1 | resident, 236,180 PEs (90%), E 1.001x opt, 43.95 ms; T>1 on 2/8 layers, max T 5 |
| vgg16 | magic | 276.7 | resident, 1,047,264 PEs (100%), E 1.001x opt, 21.63 ms; T>1 on 13/16 layers, max T 8 | 9 groups, reload 277 MB/inf link, 2190 MB/inf into arrays (+3% energy), 29.52 ms, 4% hidden; T>1 on 13/16 layers, max T 8 |
| vgg16 | majority | 276.7 | resident, 1,025,088 PEs (98%), E 1.001x opt, 812.26 ms; T>1 on 13/16 layers, max T 8 | 8 groups, reload 277 MB/inf link, 2190 MB/inf into arrays (+3% energy), 881.08 ms, 1% hidden; T>1 on 13/16 layers, max T 8 |
| resnet50 | magic | 51.0 | resident, 1,046,960 PEs (100%), E 1.001x opt, 8.18 ms; T>1 on 45/54 layers, max T 7 | resident, 261,792 PEs (100%), E 1.002x opt, 16.51 ms; T>1 on 53/54 layers, max T 8 |
| resnet50 | majority | 51.0 | resident, 500,688 PEs (48%), E 1.000x opt, 241.06 ms; T>1 on 47/54 layers, max T 7 | resident, 261,596 PEs (100%), E 1.002x opt, 349.36 ms; T>1 on 53/54 layers, max T 8 |
| resnet152 | magic | 120.1 | resident, 1,048,480 PEs (100%), E 1.000x opt, 36.96 ms; T>1 on 155/156 layers, max T 8 | 36 groups, reload 120 MB/inf link, 2471 MB/inf into arrays (+5% energy), 52.48 ms, 4% hidden; T>1 on 155/156 layers, max T 8 |
| resnet152 | majority | 120.1 | resident, 1,048,508 PEs (100%), E 1.001x opt, 705.65 ms; T>1 on 155/156 layers, max T 8 | 6 groups, reload 120 MB/inf link, 2471 MB/inf into arrays (+4% energy), 1106.45 ms, 0% hidden; T>1 on 155/156 layers, max T 8 |
| mobilenet_v2 | magic | 6.9 | resident, 147,898 PEs (14%), E 1.001x opt, 1.78 ms; T>1 on 0/53 layers, max T 1 | resident, 147,898 PEs (56%), E 1.001x opt, 1.78 ms; T>1 on 0/53 layers, max T 1 |
| mobilenet_v2 | majority | 6.9 | resident, 143,656 PEs (14%), E 1.001x opt, 42.82 ms; T>1 on 1/53 layers, max T 2 | resident, 143,656 PEs (55%), E 1.001x opt, 42.82 ms; T>1 on 1/53 layers, max T 2 |
| efficientnet_b0 | magic | 9.2 | resident, 187,807 PEs (18%), E 1.001x opt, 1.88 ms; T>1 on 0/50 layers, max T 1 | resident, 187,807 PEs (72%), E 1.001x opt, 1.88 ms; T>1 on 0/50 layers, max T 1 |
| efficientnet_b0 | majority | 9.2 | resident, 184,997 PEs (18%), E 1.001x opt, 43.49 ms; T>1 on 1/50 layers, max T 2 | resident, 184,941 PEs (71%), E 1.001x opt, 43.49 ms; T>1 on 1/50 layers, max T 2 |
| unet | magic | 15.5 | resident, 1,044,960 PEs (100%), E 1.000x opt, 13.83 ms; T>1 on 21/23 layers, max T 8 | 5 groups, reload 16 MB/inf link, 1223 MB/inf into arrays (+3% energy), 22.04 ms, 1% hidden; T>1 on 23/23 layers, max T 8 |
| unet | majority | 15.5 | resident, 867,216 PEs (83%), E 1.001x opt, 488.06 ms; T>1 on 21/23 layers, max T 8 | 4 groups, reload 16 MB/inf link, 1223 MB/inf into arrays (+2% energy), 608.03 ms, 0% hidden; T>1 on 23/23 layers, max T 8 |
| bert | magic | 171.0 | resident, 1,045,632 PEs (100%), E 1.001x opt, 27.39 ms; T>1 on 96/97 layers, max T 8 | 20 groups, reload 171 MB/inf link, 2719 MB/inf into arrays (+6% energy), 35.42 ms, 4% hidden; T>1 on 96/97 layers, max T 8 |
| bert | majority | 171.0 | resident, 1,045,248 PEs (100%), E 1.001x opt, 852.58 ms; T>1 on 96/97 layers, max T 8 | 6 groups, reload 171 MB/inf link, 2719 MB/inf into arrays (+4% energy), 990.33 ms, 0% hidden; T>1 on 96/97 layers, max T 8 |
