# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "searched", "allocator_objective": "energy_then_latency", "energy_tolerance": 0, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| bert | magic | 171.0 | resident, 1,042,848 PEs (99%), E 1.000x opt, 110.32 ms; T>1 on 96/97 layers, max T 128 | resident, 261,792 PEs (100%), E 1.000x opt, 139.95 ms; T>1 on 96/97 layers, max T 128 |
| bert | majority | 171.0 | resident, 1,047,456 PEs (100%), E 1.000x opt, 3360.27 ms; T>1 on 96/97 layers, max T 128 | resident, 261,792 PEs (100%), E 1.000x opt, 3802.41 ms; T>1 on 96/97 layers, max T 128 |
