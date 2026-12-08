# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "fixed", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| vgg16 | magic | 276.7 | resident, 1,024,744 PEs (98%), E 1.001x opt, 21.93 ms; T>1 on 13/16 layers, max T 8, uniform T 8 | resident, 227,776 PEs (87%), E 1.001x opt, 36.65 ms; T>1 on 13/16 layers, max T 49, uniform T 49 |
| vgg16 | majority | 276.7 | resident, 254,400 PEs (24%), E 1.047x opt, 929.67 ms; T>1 on 13/16 layers, max T 49, uniform T 49 | resident, 254,400 PEs (97%), E 1.047x opt, 929.67 ms; T>1 on 13/16 layers, max T 49, uniform T 49 |
