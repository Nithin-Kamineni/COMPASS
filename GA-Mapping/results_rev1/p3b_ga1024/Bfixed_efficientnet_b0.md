# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "fixed", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| efficientnet_b0 | magic | 9.2 | resident, 187,807 PEs (18%), E 1.001x opt, 1.88 ms; T>1 on 0/50 layers, max T 1, uniform T 1 | resident, 187,807 PEs (72%), E 1.001x opt, 1.88 ms; T>1 on 0/50 layers, max T 1, uniform T 1 |
| efficientnet_b0 | majority | 9.2 | resident, 198,576 PEs (19%), E 1.009x opt, 43.07 ms; T>1 on 0/50 layers, max T 1, uniform T 1 | resident, 198,576 PEs (76%), E 1.009x opt, 43.07 ms; T>1 on 0/50 layers, max T 1, uniform T 1 |
