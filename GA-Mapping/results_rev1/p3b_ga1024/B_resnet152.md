# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "searched", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| resnet152 | magic | 120.1 | resident, 1,048,480 PEs (100%), E 1.000x opt, 36.96 ms; T>1 on 155/156 layers, max T 8 | resident, 262,092 PEs (100%), E 1.001x opt, 111.49 ms; T>1 on 155/156 layers, max T 49 |
| resnet152 | majority | 120.1 | resident, 1,048,424 PEs (100%), E 1.001x opt, 701.01 ms; T>1 on 155/156 layers, max T 14 | resident, 262,134 PEs (100%), E 1.001x opt, 2932.63 ms; T>1 on 155/156 layers, max T 49 |
