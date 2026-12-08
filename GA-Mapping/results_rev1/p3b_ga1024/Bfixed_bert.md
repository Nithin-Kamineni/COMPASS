# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "fixed", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| bert | magic | 171.0 | resident, 685,824 PEs (65%), E 1.002x opt, 35.31 ms; T>1 on 96/97 layers, max T 8, uniform T 8 | resident, 173,184 PEs (66%), E 1.001x opt, 100.17 ms; T>1 on 96/97 layers, max T 32, uniform T 32 |
| bert | majority | 171.0 | resident, 685,312 PEs (65%), E 1.002x opt, 984.34 ms; T>1 on 96/97 layers, max T 8, uniform T 8 | resident, 173,056 PEs (66%), E 1.001x opt, 2594.67 ms; T>1 on 96/97 layers, max T 32, uniform T 32 |
