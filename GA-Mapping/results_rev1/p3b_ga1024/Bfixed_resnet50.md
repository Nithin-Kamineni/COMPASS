# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "fixed", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| resnet50 | magic | 51.0 | resident, 763,696 PEs (73%), E 1.001x opt, 10.20 ms; T>1 on 44/54 layers, max T 4, uniform T 4 | resident, 261,392 PEs (100%), E 1.004x opt, 16.89 ms; T>1 on 53/54 layers, max T 7, uniform T 7 |
| resnet50 | majority | 51.0 | resident, 1,035,880 PEs (99%), E 1.025x opt, 242.29 ms; T>1 on 42/54 layers, max T 7, uniform T 4 | resident, 261,952 PEs (100%), E 1.008x opt, 368.74 ms; T>1 on 53/54 layers, max T 8, uniform T 8 |
