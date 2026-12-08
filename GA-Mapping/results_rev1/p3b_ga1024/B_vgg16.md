# Fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Archives: `results_rev1/archives_p3b_ga1024`. Knobs: `{"capacity_GiB": [8, 2], "passes": true, "max_T": null, "t_mode": "searched", "allocator_objective": "energy_then_latency", "energy_tolerance": 0.001, "latency_limit_ns": null, "scheduler": "ESO", "budget_steps": 13, "reload_mode": "pipelined"}`. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | 8 GiB | 2 GiB |
|---|---|---|---|---|
| vgg16 | magic | 276.7 | resident, 1,047,264 PEs (100%), E 1.001x opt, 21.63 ms; T>1 on 13/16 layers, max T 8 | resident, 261,680 PEs (100%), E 1.000x opt, 31.71 ms; T>1 on 13/16 layers, max T 49 |
| vgg16 | majority | 276.7 | resident, 178,368 PEs (17%), E 1.001x opt, 812.26 ms; T>1 on 13/16 layers, max T 112 | resident, 178,368 PEs (68%), E 1.001x opt, 812.26 ms; T>1 on 13/16 layers, max T 112 |
