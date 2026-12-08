# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "fixed", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| alexnet | magic | 122.2 | resident, 311,780 PEs (30%), E 1.000x opt, 1.09 ms; T>1 on 0/8 layers, max T 1, uniform T 1 | resident, 234,180 PEs (89%), E 1.000x opt, 1.28 ms; T>1 on 2/8 layers, max T 5, uniform T 5 |
| alexnet | majority | 122.2 | resident, 313,780 PEs (30%), E 1.001x opt, 39.83 ms; T>1 on 0/8 layers, max T 1, uniform T 1 | resident, 253,190 PEs (97%), E 1.016x opt, 42.37 ms; T>1 on 2/8 layers, max T 5, uniform T 5 |
