# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "searched", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| unet | magic | 15.5 | resident, 1,044,960 PEs (100%), E 1.000x opt, 13.83 ms; T>1 on 21/23 layers, max T 8 | resident, 262,080 PEs (100%), E 1.000x opt, 21.02 ms; T>1 on 22/23 layers, max T 28 |
| unet | majority | 15.5 | resident, 472,080 PEs (45%), E 1.001x opt, 488.06 ms; T>1 on 21/23 layers, max T 56 | resident, 179,088 PEs (68%), E 1.000x opt, 488.34 ms; T>1 on 22/23 layers, max T 56 |
