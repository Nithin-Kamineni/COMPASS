# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "fixed", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| unet | magic | 15.5 | resident, 646,016 PEs (62%), E 1.000x opt, 15.73 ms; T>1 on 23/23 layers, max T 7, uniform T 7 | resident, 161,000 PEs (61%), E 1.000x opt, 29.35 ms; T>1 on 23/23 layers, max T 28, uniform T 28 |
| unet | majority | 15.5 | resident, 80,544 PEs (8%), E 1.004x opt, 1002.47 ms; T>1 on 23/23 layers, max T 49, uniform T 49 | resident, 80,544 PEs (31%), E 1.004x opt, 1002.47 ms; T>1 on 23/23 layers, max T 49, uniform T 49 |
