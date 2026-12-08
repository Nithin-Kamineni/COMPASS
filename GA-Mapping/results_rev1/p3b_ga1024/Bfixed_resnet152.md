# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "fixed", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| resnet152 | magic | 120.1 | resident, 809,056 PEs (77%), E 1.001x opt, 44.61 ms; T>1 on 155/156 layers, max T 7, uniform T 7 | resident, 243,976 PEs (93%), E 1.001x opt, 131.07 ms; T>1 on 155/156 layers, max T 28, uniform T 28 |
| resnet152 | majority | 120.1 | resident, 825,184 PEs (79%), E 1.003x opt, 928.19 ms; T>1 on 155/156 layers, max T 7, uniform T 7 | resident, 246,616 PEs (94%), E 1.001x opt, 3511.92 ms; T>1 on 155/156 layers, max T 28, uniform T 28 |
