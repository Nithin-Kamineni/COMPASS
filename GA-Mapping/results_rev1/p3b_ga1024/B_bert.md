# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "searched", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| bert | magic | 171.0 | resident, 1,046,784 PEs (100%), E 1.001x opt, 31.79 ms; T>1 on 96/97 layers, max T 16 | resident, 261,120 PEs (100%), E 1.001x opt, 62.72 ms; T>1 on 96/97 layers, max T 32 |
| bert | majority | 171.0 | resident, 1,046,400 PEs (100%), E 1.001x opt, 930.51 ms; T>1 on 96/97 layers, max T 16 | resident, 260,736 PEs (99%), E 1.001x opt, 1423.47 ms; T>1 on 96/97 layers, max T 32 |
