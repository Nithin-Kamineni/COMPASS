# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "searched", "allocator_objective": "energy_then_latency", "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| alexnet | magic | 122.2 | resident, 311,780 PEs (30%), E 1.000x opt, 1.09 ms; T>1 on 0/8 layers, max T 1 | resident, 234,180 PEs (89%), E 1.000x opt, 1.28 ms; T>1 on 2/8 layers, max T 5 |
| alexnet | majority | 122.2 | resident, 311,780 PEs (30%), E 1.000x opt, 40.25 ms; T>1 on 0/8 layers, max T 1 | resident, 259,940 PEs (99%), E 1.000x opt, 41.85 ms; T>1 on 1/8 layers, max T 9 |
| vgg16 | magic | 276.7 | resident, 1,048,208 PEs (100%), E 1.000x opt, 21.66 ms; T>1 on 12/16 layers, max T 8 | resident, 261,680 PEs (100%), E 1.000x opt, 31.71 ms; T>1 on 13/16 layers, max T 49 |
| vgg16 | majority | 276.7 | resident, 164,192 PEs (16%), E 1.000x opt, 814.29 ms; T>1 on 13/16 layers, max T 112 | resident, 164,192 PEs (63%), E 1.000x opt, 814.29 ms; T>1 on 13/16 layers, max T 112 |
| resnet50 | magic | 51.0 | resident, 1,041,424 PEs (99%), E 1.000x opt, 8.31 ms; T>1 on 45/54 layers, max T 7 | resident, 261,736 PEs (100%), E 1.000x opt, 16.51 ms; T>1 on 53/54 layers, max T 14 |
| resnet50 | majority | 51.0 | resident, 493,688 PEs (47%), E 1.000x opt, 241.80 ms; T>1 on 47/54 layers, max T 7 | resident, 261,736 PEs (100%), E 1.000x opt, 347.67 ms; T>1 on 53/54 layers, max T 14 |
| resnet152 | magic | 120.1 | resident, 1,048,284 PEs (100%), E 1.000x opt, 37.10 ms; T>1 on 155/156 layers, max T 8 | resident, 262,112 PEs (100%), E 1.000x opt, 111.93 ms; T>1 on 155/156 layers, max T 49 |
| resnet152 | majority | 120.1 | resident, 1,047,752 PEs (100%), E 1.000x opt, 701.52 ms; T>1 on 155/156 layers, max T 14 | resident, 262,112 PEs (100%), E 1.000x opt, 2947.06 ms; T>1 on 155/156 layers, max T 49 |
| mobilenet_v2 | magic | 6.9 | resident, 146,148 PEs (14%), E 1.000x opt, 1.85 ms; T>1 on 0/53 layers, max T 1 | resident, 146,148 PEs (56%), E 1.000x opt, 1.85 ms; T>1 on 0/53 layers, max T 1 |
| mobilenet_v2 | majority | 6.9 | resident, 141,465 PEs (13%), E 1.000x opt, 45.03 ms; T>1 on 1/53 layers, max T 2 | resident, 141,465 PEs (54%), E 1.000x opt, 45.03 ms; T>1 on 1/53 layers, max T 2 |
| efficientnet_b0 | magic | 9.2 | resident, 186,592 PEs (18%), E 1.000x opt, 1.91 ms; T>1 on 0/50 layers, max T 1 | resident, 186,592 PEs (71%), E 1.000x opt, 1.91 ms; T>1 on 0/50 layers, max T 1 |
| efficientnet_b0 | majority | 9.2 | resident, 182,239 PEs (17%), E 1.000x opt, 45.08 ms; T>1 on 1/50 layers, max T 2 | resident, 182,239 PEs (70%), E 1.000x opt, 45.08 ms; T>1 on 1/50 layers, max T 2 |
| unet | magic | 15.5 | resident, 1,043,392 PEs (100%), E 1.000x opt, 13.84 ms; T>1 on 21/23 layers, max T 8 | resident, 262,136 PEs (100%), E 1.000x opt, 21.03 ms; T>1 on 23/23 layers, max T 28 |
| unet | majority | 15.5 | resident, 174,384 PEs (17%), E 1.000x opt, 488.66 ms; T>1 on 22/23 layers, max T 56 | resident, 174,384 PEs (67%), E 1.000x opt, 488.66 ms; T>1 on 22/23 layers, max T 56 |
| bert | magic | 171.0 | resident, 1,042,848 PEs (99%), E 1.000x opt, 110.32 ms; T>1 on 96/97 layers, max T 128 | resident, 261,792 PEs (100%), E 1.000x opt, 139.95 ms; T>1 on 96/97 layers, max T 128 |
| bert | majority | 171.0 | resident, 1,047,456 PEs (100%), E 1.000x opt, 3360.27 ms; T>1 on 96/97 layers, max T 128 | resident, 261,792 PEs (100%), E 1.000x opt, 3802.41 ms; T>1 on 96/97 layers, max T 128 |
