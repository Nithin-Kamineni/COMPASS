# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": 2, "t_mode": "searched", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| alexnet | magic | 122.2 | resident, 311,780 PEs (30%), E 1.000x opt, 1.09 ms; T>1 on 0/8 layers, max T 1 | 4 groups, reload 122 MB/inf link, 1130 MB/inf into arrays (+39% energy), 1.39 ms, 15% hidden; T>1 on 0/8 layers, max T 1 |
| alexnet | majority | 122.2 | resident, 313,780 PEs (30%), E 1.001x opt, 39.83 ms; T>1 on 0/8 layers, max T 1 | 4 groups, reload 122 MB/inf link, 1130 MB/inf into arrays (+29% energy), 40.25 ms, 6% hidden; T>1 on 0/8 layers, max T 1 |
| vgg16 | magic | 276.7 | 6 groups, reload 277 MB/inf link, 7921 MB/inf into arrays (+11% energy), 27.29 ms, 4% hidden; T>1 on 13/16 layers, max T 2 | no layer mapping fits (301,056 PEs needed) |
| vgg16 | majority | 276.7 | 7 groups, reload 277 MB/inf link, 7921 MB/inf into arrays (+8% energy), 819.13 ms, 2% hidden; T>1 on 13/16 layers, max T 2 | no layer mapping fits (301,056 PEs needed) |
| resnet50 | magic | 51.0 | 4 groups, reload 51 MB/inf link, 4046 MB/inf into arrays (+21% energy), 8.82 ms, 10% hidden; T>1 on 44/54 layers, max T 2 | 13 groups, reload 51 MB/inf link, 4046 MB/inf into arrays (+21% energy), 8.83 ms, 10% hidden; T>1 on 44/54 layers, max T 2 |
| resnet50 | majority | 51.0 | 4 groups, reload 51 MB/inf link, 4046 MB/inf into arrays (+16% energy), 269.02 ms, 3% hidden; T>1 on 44/54 layers, max T 2 | 10 groups, reload 51 MB/inf link, 4046 MB/inf into arrays (+16% energy), 269.02 ms, 2% hidden; T>1 on 44/54 layers, max T 2 |
| resnet152 | magic | 120.1 | 20 groups, reload 120 MB/inf link, 9505 MB/inf into arrays (+18% energy), 26.24 ms, 15% hidden; T>1 on 146/156 layers, max T 2 | 29 groups, reload 120 MB/inf link, 9505 MB/inf into arrays (+18% energy), 26.25 ms, 7% hidden; T>1 on 146/156 layers, max T 2 |
| resnet152 | majority | 120.1 | 6 groups, reload 120 MB/inf link, 9505 MB/inf into arrays (+13% energy), 768.03 ms, 2% hidden; T>1 on 146/156 layers, max T 2 | 22 groups, reload 120 MB/inf link, 9505 MB/inf into arrays (+13% energy), 768.03 ms, 2% hidden; T>1 on 146/156 layers, max T 2 |
| mobilenet_v2 | magic | 6.9 | resident, 147,898 PEs (14%), E 1.001x opt, 1.78 ms; T>1 on 0/53 layers, max T 1 | resident, 147,898 PEs (56%), E 1.001x opt, 1.78 ms; T>1 on 0/53 layers, max T 1 |
| mobilenet_v2 | majority | 6.9 | resident, 143,656 PEs (14%), E 1.001x opt, 42.82 ms; T>1 on 1/53 layers, max T 2 | resident, 143,656 PEs (55%), E 1.001x opt, 42.82 ms; T>1 on 1/53 layers, max T 2 |
| efficientnet_b0 | magic | 9.2 | resident, 187,807 PEs (18%), E 1.001x opt, 1.88 ms; T>1 on 0/50 layers, max T 1 | resident, 187,807 PEs (72%), E 1.001x opt, 1.88 ms; T>1 on 0/50 layers, max T 1 |
| efficientnet_b0 | majority | 9.2 | resident, 184,941 PEs (18%), E 1.001x opt, 43.49 ms; T>1 on 1/50 layers, max T 2 | resident, 184,941 PEs (71%), E 1.001x opt, 43.49 ms; T>1 on 1/50 layers, max T 2 |
| unet | magic | 15.5 | 4 groups, reload 16 MB/inf link, 4827 MB/inf into arrays (+11% energy), 16.75 ms, 5% hidden; T>1 on 23/23 layers, max T 2 | 14 groups, reload 16 MB/inf link, 4827 MB/inf into arrays (+11% energy), 16.75 ms, 5% hidden; T>1 on 23/23 layers, max T 2 |
| unet | majority | 15.5 | 4 groups, reload 16 MB/inf link, 4827 MB/inf into arrays (+8% energy), 516.57 ms, 2% hidden; T>1 on 23/23 layers, max T 2 | 14 groups, reload 16 MB/inf link, 4827 MB/inf into arrays (+8% energy), 516.57 ms, 2% hidden; T>1 on 23/23 layers, max T 2 |
| bert | magic | 171.0 | 11 groups, reload 171 MB/inf link, 10873 MB/inf into arrays (+21% energy), 19.17 ms, 15% hidden; T>1 on 96/97 layers, max T 2 | 33 groups, reload 171 MB/inf link, 10873 MB/inf into arrays (+21% energy), 19.17 ms, 12% hidden; T>1 on 96/97 layers, max T 2 |
| bert | majority | 171.0 | 6 groups, reload 171 MB/inf link, 10873 MB/inf into arrays (+16% energy), 665.07 ms, 2% hidden; T>1 on 96/97 layers, max T 2 | 24 groups, reload 171 MB/inf link, 10873 MB/inf into arrays (+16% energy), 665.07 ms, 3% hidden; T>1 on 96/97 layers, max T 2 |
