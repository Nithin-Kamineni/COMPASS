# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "searched", "allocator_objective": "energy_then_latency", "energy_tolerance": 0, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| resnet50 | magic | 51.0 | resident, 1,041,424 PEs (99%), E 1.000x opt, 8.31 ms; T>1 on 45/54 layers, max T 7 | resident, 261,736 PEs (100%), E 1.000x opt, 16.51 ms; T>1 on 53/54 layers, max T 14 |
| resnet50 | majority | 51.0 | resident, 493,688 PEs (47%), E 1.000x opt, 241.80 ms; T>1 on 47/54 layers, max T 7 | resident, 261,736 PEs (100%), E 1.000x opt, 347.67 ms; T>1 on 53/54 layers, max T 14 |
