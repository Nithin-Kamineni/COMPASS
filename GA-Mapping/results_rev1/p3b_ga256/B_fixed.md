# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "fixed", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| alexnet | magic | 122.2 | resident, 311,780 PEs (30%), E 1.000x opt, 1.09 ms; T>1 on 0/8 layers, max T 1, uniform T 1 | resident, 234,180 PEs (89%), E 1.000x opt, 1.28 ms; T>1 on 2/8 layers, max T 5, uniform T 5 |
| alexnet | majority | 122.2 | resident, 313,780 PEs (30%), E 1.001x opt, 39.83 ms; T>1 on 0/8 layers, max T 1, uniform T 1 | resident, 253,190 PEs (97%), E 1.016x opt, 42.37 ms; T>1 on 2/8 layers, max T 5, uniform T 5 |
| vgg16 | magic | 276.7 | resident, 1,024,744 PEs (98%), E 1.001x opt, 21.93 ms; T>1 on 13/16 layers, max T 8, uniform T 8 | resident, 227,776 PEs (87%), E 1.001x opt, 36.65 ms; T>1 on 13/16 layers, max T 49, uniform T 49 |
| vgg16 | majority | 276.7 | resident, 254,400 PEs (24%), E 1.047x opt, 929.67 ms; T>1 on 13/16 layers, max T 49, uniform T 49 | resident, 254,400 PEs (97%), E 1.047x opt, 929.67 ms; T>1 on 13/16 layers, max T 49, uniform T 49 |
| resnet50 | magic | 51.0 | resident, 763,696 PEs (73%), E 1.001x opt, 10.20 ms; T>1 on 44/54 layers, max T 4, uniform T 4 | resident, 261,392 PEs (100%), E 1.004x opt, 16.89 ms; T>1 on 53/54 layers, max T 7, uniform T 7 |
| resnet50 | majority | 51.0 | resident, 1,035,880 PEs (99%), E 1.025x opt, 242.29 ms; T>1 on 42/54 layers, max T 7, uniform T 4 | resident, 261,952 PEs (100%), E 1.008x opt, 368.74 ms; T>1 on 53/54 layers, max T 8, uniform T 8 |
| resnet152 | magic | 120.1 | resident, 809,056 PEs (77%), E 1.001x opt, 44.61 ms; T>1 on 155/156 layers, max T 7, uniform T 7 | resident, 243,976 PEs (93%), E 1.001x opt, 131.07 ms; T>1 on 155/156 layers, max T 28, uniform T 28 |
| resnet152 | majority | 120.1 | resident, 825,184 PEs (79%), E 1.003x opt, 928.19 ms; T>1 on 155/156 layers, max T 7, uniform T 7 | resident, 246,616 PEs (94%), E 1.001x opt, 3511.92 ms; T>1 on 155/156 layers, max T 28, uniform T 28 |
| mobilenet_v2 | magic | 6.9 | resident, 147,898 PEs (14%), E 1.001x opt, 1.78 ms; T>1 on 0/53 layers, max T 1, uniform T 1 | resident, 147,898 PEs (56%), E 1.001x opt, 1.78 ms; T>1 on 0/53 layers, max T 1, uniform T 1 |
| mobilenet_v2 | majority | 6.9 | resident, 157,768 PEs (15%), E 1.011x opt, 42.39 ms; T>1 on 0/53 layers, max T 1, uniform T 1 | resident, 157,768 PEs (60%), E 1.011x opt, 42.39 ms; T>1 on 0/53 layers, max T 1, uniform T 1 |
| efficientnet_b0 | magic | 9.2 | resident, 187,807 PEs (18%), E 1.001x opt, 1.88 ms; T>1 on 0/50 layers, max T 1, uniform T 1 | resident, 187,807 PEs (72%), E 1.001x opt, 1.88 ms; T>1 on 0/50 layers, max T 1, uniform T 1 |
| efficientnet_b0 | majority | 9.2 | resident, 199,053 PEs (19%), E 1.009x opt, 43.07 ms; T>1 on 0/50 layers, max T 1, uniform T 1 | resident, 199,053 PEs (76%), E 1.009x opt, 43.07 ms; T>1 on 0/50 layers, max T 1, uniform T 1 |
| unet | magic | 15.5 | resident, 646,016 PEs (62%), E 1.000x opt, 15.73 ms; T>1 on 23/23 layers, max T 7, uniform T 7 | resident, 161,000 PEs (61%), E 1.000x opt, 29.35 ms; T>1 on 23/23 layers, max T 28, uniform T 28 |
| unet | majority | 15.5 | resident, 80,544 PEs (8%), E 1.004x opt, 1002.47 ms; T>1 on 23/23 layers, max T 49, uniform T 49 | resident, 80,544 PEs (31%), E 1.004x opt, 1002.47 ms; T>1 on 23/23 layers, max T 49, uniform T 49 |
| bert | magic | 171.0 | resident, 685,824 PEs (65%), E 1.002x opt, 35.31 ms; T>1 on 96/97 layers, max T 8, uniform T 8 | resident, 173,184 PEs (66%), E 1.001x opt, 100.17 ms; T>1 on 96/97 layers, max T 32, uniform T 32 |
| bert | majority | 171.0 | resident, 685,312 PEs (65%), E 1.002x opt, 984.34 ms; T>1 on 96/97 layers, max T 8, uniform T 8 | resident, 173,056 PEs (66%), E 1.001x opt, 2594.67 ms; T>1 on 96/97 layers, max T 32, uniform T 32 |
