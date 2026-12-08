# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "fixed", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| mobilenet_v2 | magic | 6.9 | resident, 147,898 PEs (14%), E 1.001x opt, 1.78 ms; T>1 on 0/53 layers, max T 1, uniform T 1 | resident, 147,898 PEs (56%), E 1.001x opt, 1.78 ms; T>1 on 0/53 layers, max T 1, uniform T 1 |
| mobilenet_v2 | majority | 6.9 | resident, 157,747 PEs (15%), E 1.011x opt, 42.39 ms; T>1 on 0/53 layers, max T 1, uniform T 1 | resident, 157,747 PEs (60%), E 1.011x opt, 42.39 ms; T>1 on 0/53 layers, max T 1, uniform T 1 |
