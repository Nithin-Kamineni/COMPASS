# Search baselines as published: pilot gap table (P6b, gate D26)

Git `88d36bbfab`, dram.json sha256 `b2c7a84459f0`. Baselines as published (D27): own mapping per layer on the whole chip of each capacity, no passes, no allocator, weights written into the arrays before every layer every inference (energy + `e_filt_once`, latency + load time). Equal budget: our evaluation count for the shape (D22). Ours: whole model resident; per layer the allocator's choice for the layer alone, per model `results_rev1/p3b_ga1024/B_<model>.json`. Ratio = baseline / ours (> 1: ours better); over 5 seeds median / worst (largest) / best (smallest).


## GAMMA

| Layer | Substrate | GiB | Seeds | Energy median | Energy worst | Energy best | Latency median | Latency worst | Latency best | Evals (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| layerinfo.resnet50.l26.conv26.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 1.189 | 1.189 | 1.189 | 4,263,124 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.064 | 1.064 | 1.064 | 4,263,124 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 1.731 | 1.731 | 1.731 | 4,015,030 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.205 | 1.205 | 1.205 | 4,015,030 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 2.782 | 2.782 | 2.782 | 4,111,526 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.485 | 1.485 | 1.485 | 4,111,526 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 1.449 | 1.449 | 1.449 | 3,902,917 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.119 | 1.119 | 1.119 | 3,902,917 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.424 | 1.424 | 1.424 | 5.410 | 5.410 | 5.410 | 4,577,544 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.424 | 1.424 | 1.424 | 2.474 | 2.474 | 2.474 | 4,577,544 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 2.053 | 2.053 | 2.053 | 3,420,993 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.351 | 1.351 | 1.351 | 3,420,993 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.424 | 1.424 | 1.424 | 1.615 | 1.615 | 1.615 | 4,534,377 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.424 | 1.424 | 1.424 | 1.173 | 1.173 | 1.173 | 4,534,377 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 3.929 | 3.929 | 3.929 | 3,350,384 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.367 | 1.367 | 1.367 | 3,350,384 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.310 | 1.310 | 1.310 | 2.498 | 2.498 | 2.498 | 4,311,463 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.310 | 1.310 | 1.310 | 1.502 | 1.502 | 1.502 | 4,311,463 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.249 | 1.249 | 1.249 | 1.550 | 1.550 | 1.550 | 3,332,595 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.249 | 1.249 | 1.249 | 2.546 | 2.546 | 2.546 | 3,332,595 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.357 | 1.357 | 1.357 | 3.488 | 3.488 | 3.488 | 3,986,399 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.357 | 1.357 | 1.357 | 1.834 | 1.834 | 1.834 | 3,986,399 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.278 | 1.278 | 1.278 | 1.910 | 1.910 | 1.910 | 2,631,783 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.278 | 1.278 | 1.278 | 1.455 | 1.455 | 1.455 | 2,631,783 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 5.560 | 5.560 | 5.560 | 4,156,756 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 2.537 | 2.537 | 2.537 | 4,156,756 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 3.167 | 3.167 | 3.167 | 2,817,292 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.723 | 1.723 | 1.723 | 2,817,292 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | MAGIC | 8 | 1 | 1.189 | 1.189 | 1.189 | 1.433 | 1.433 | 1.433 | 4,732,720 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | MAGIC | 2 | 1 | 1.189 | 1.189 | 1.189 | 1.433 | 1.433 | 1.433 | 4,732,720 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | SIM-DRAM | 8 | 1 | 1.142 | 1.142 | 1.142 | 1.236 | 1.236 | 1.236 | 4,549,356 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | SIM-DRAM | 2 | 1 | 1.142 | 1.142 | 1.142 | 1.117 | 1.117 | 1.117 | 4,549,356 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | MAGIC | 8 | 1 | 1.259 | 1.259 | 1.259 | 1.430 | 1.430 | 1.430 | 4,733,198 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | MAGIC | 2 | 1 | 1.259 | 1.259 | 1.259 | 1.499 | 1.499 | 1.499 | 4,733,198 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | SIM-DRAM | 8 | 1 | 1.194 | 1.194 | 1.194 | 1.400 | 1.400 | 1.400 | 4,548,035 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | SIM-DRAM | 2 | 1 | 1.194 | 1.194 | 1.194 | 1.161 | 1.161 | 1.161 | 4,548,035 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 2.375 | 2.375 | 2.375 | 4,601,979 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.388 | 1.388 | 1.388 | 4,601,979 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.731 | 1.731 | 1.731 | 4,482,789 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.205 | 1.205 | 1.205 | 4,482,789 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 1.117 | 1.117 | 1.117 | 4,685,264 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.102 | 1.102 | 1.102 | 4,685,264 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.224 | 1.224 | 1.224 | 4,610,192 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.060 | 1.060 | 1.060 | 4,610,192 |
| 049_efficientnet_b0_features_8_0.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 4.338 | 4.338 | 4.338 | 3,822,715 |
| 049_efficientnet_b0_features_8_0.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.863 | 1.863 | 1.863 | 3,822,715 |
| 049_efficientnet_b0_features_8_0.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 2.339 | 2.339 | 2.339 | 2,844,394 |
| 049_efficientnet_b0_features_8_0.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.403 | 1.403 | 1.403 | 2,844,394 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.186 | 1.186 | 1.186 | 1.053 | 1.053 | 1.053 | 4,636,213 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.186 | 1.186 | 1.186 | 1.604 | 1.604 | 1.604 | 4,636,213 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.143 | 1.143 | 1.143 | 1.455 | 1.455 | 1.455 | 4,123,893 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.143 | 1.143 | 1.143 | 1.227 | 1.227 | 1.227 | 4,123,893 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.092 | 1.092 | 1.092 | 1.345 | 1.345 | 1.345 | 4,649,052 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.092 | 1.092 | 1.092 | 1.115 | 1.115 | 1.115 | 4,649,052 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.071 | 1.071 | 1.071 | 1.274 | 1.274 | 1.274 | 4,034,727 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.071 | 1.071 | 1.071 | 1.137 | 1.137 | 1.137 | 4,034,727 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 3.250 | 3.250 | 3.250 | 4,703,396 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.563 | 1.563 | 1.563 | 4,703,396 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 2.082 | 2.082 | 2.082 | 3,692,892 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.361 | 1.361 | 1.361 | 3,692,892 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | MAGIC | 8 | 1 | 1.408 | 1.408 | 1.408 | 3.933 | 3.933 | 3.933 | 4,687,861 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | MAGIC | 2 | 1 | 1.408 | 1.408 | 1.408 | 1.733 | 1.733 | 1.733 | 4,687,861 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | SIM-DRAM | 8 | 1 | 1.309 | 1.309 | 1.309 | 3.577 | 3.577 | 3.577 | 4,518,313 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | SIM-DRAM | 2 | 1 | 1.309 | 1.309 | 1.309 | 1.644 | 1.644 | 1.644 | 4,518,313 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.434 | 1.434 | 1.434 | 4.032 | 4.032 | 4.032 | 4,160,007 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.434 | 1.434 | 1.434 | 2.028 | 2.028 | 2.028 | 4,160,007 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.326 | 1.326 | 1.326 | 3.166 | 3.166 | 3.166 | 2,869,188 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.326 | 1.326 | 1.326 | 1.723 | 1.723 | 1.723 | 2,869,188 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.434 | 1.434 | 1.434 | 4.058 | 4.058 | 4.058 | 4,199,154 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.434 | 1.434 | 1.434 | 1.778 | 1.778 | 1.778 | 4,199,154 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.326 | 1.326 | 1.326 | 3.543 | 3.543 | 3.543 | 2,778,608 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.326 | 1.326 | 1.326 | 1.636 | 1.636 | 1.636 | 2,778,608 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | MAGIC | 8 | 1 | 1.435 | 1.435 | 1.435 | 1.272 | 1.272 | 1.272 | 3,302,798 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | MAGIC | 2 | 1 | 1.435 | 1.435 | 1.435 | 1.538 | 1.538 | 1.538 | 3,302,798 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.450 | 1.450 | 1.450 | 2,934,069 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.121 | 1.121 | 1.121 | 2,934,069 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 1.406 | 1.406 | 1.406 | 3,252,060 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.144 | 1.144 | 1.144 | 3,252,060 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.733 | 1.733 | 1.733 | 2,785,922 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.206 | 1.206 | 1.206 | 2,785,922 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.413 | 1.413 | 1.413 | 1.719 | 1.719 | 1.719 | 4,700,302 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.413 | 1.413 | 1.413 | 1.180 | 1.180 | 1.180 | 4,700,302 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.312 | 1.312 | 1.312 | 2.080 | 2.080 | 2.080 | 3,751,712 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.312 | 1.312 | 1.312 | 1.720 | 1.720 | 1.720 | 3,751,712 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.413 | 1.413 | 1.413 | 1.117 | 1.117 | 1.117 | 4,702,773 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.413 | 1.413 | 1.413 | 1.117 | 1.117 | 1.117 | 4,702,773 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.312 | 1.312 | 1.312 | 3.897 | 3.897 | 3.897 | 3,970,117 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.312 | 1.312 | 1.312 | 1.724 | 1.724 | 1.724 | 3,970,117 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.142 | 1.142 | 1.142 | 1.324 | 1.324 | 1.324 | 4,534,867 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.142 | 1.142 | 1.142 | 1.324 | 1.324 | 1.324 | 4,534,867 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 3,702,970 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 3,702,970 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.207 | 1.207 | 1.207 | 1.992 | 1.992 | 1.992 | 4,641,052 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.207 | 1.207 | 1.207 | 1.331 | 1.331 | 1.331 | 4,641,052 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.152 | 1.152 | 1.152 | 1.757 | 1.757 | 1.757 | 3,691,437 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.152 | 1.152 | 1.152 | 1.379 | 1.379 | 1.379 | 3,691,437 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.233 | 1.233 | 1.233 | 4,681,277 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.061 | 1.061 | 1.061 | 4,681,277 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 4.021 | 4.021 | 4.021 | 3,584,052 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.755 | 1.755 | 1.755 | 3,584,052 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 1.707 | 1.707 | 1.707 | 4,250,309 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.361 | 1.361 | 1.361 | 4,250,309 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 1.731 | 1.731 | 1.731 | 4,015,846 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.205 | 1.205 | 1.205 | 4,015,846 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | MAGIC | 8 | 1 | 1.227 | 1.227 | 1.227 | 1.696 | 1.696 | 1.696 | 4,626,082 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | MAGIC | 2 | 1 | 1.227 | 1.227 | 1.227 | 1.457 | 1.457 | 1.457 | 4,626,082 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | SIM-DRAM | 8 | 1 | 1.170 | 1.170 | 1.170 | 1.400 | 1.400 | 1.400 | 4,323,806 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | SIM-DRAM | 2 | 1 | 1.170 | 1.170 | 1.170 | 1.161 | 1.161 | 1.161 | 4,323,806 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | MAGIC | 8 | 1 | 1.262 | 1.262 | 1.262 | 1.515 | 1.515 | 1.515 | 4,625,380 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | MAGIC | 2 | 1 | 1.262 | 1.262 | 1.262 | 1.495 | 1.495 | 1.495 | 4,625,380 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | SIM-DRAM | 8 | 1 | 1.196 | 1.196 | 1.196 | 1.400 | 1.400 | 1.400 | 4,326,931 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | SIM-DRAM | 2 | 1 | 1.196 | 1.196 | 1.196 | 1.161 | 1.161 | 1.161 | 4,326,931 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.886 | 1.886 | 1.886 | 4,555,359 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.238 | 1.238 | 1.238 | 4,555,359 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 1.449 | 1.449 | 1.449 | 4,453,998 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.119 | 1.119 | 1.119 | 4,453,998 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.694 | 1.694 | 1.694 | 4,695,380 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.174 | 1.174 | 1.174 | 4,695,380 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.366 | 1.366 | 1.366 | 4,607,934 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.205 | 1.205 | 1.205 | 4,607,934 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | MAGIC | 8 | 1 | 1.092 | 1.092 | 1.092 | 1.627 | 1.627 | 1.627 | 4,644,552 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | MAGIC | 2 | 1 | 1.092 | 1.092 | 1.092 | 1.313 | 1.313 | 1.313 | 4,644,552 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.071 | 1.071 | 1.071 | 1.244 | 1.244 | 1.244 | 4,032,854 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.071 | 1.071 | 1.071 | 1.122 | 1.122 | 1.122 | 4,032,854 |
| 001_efficientnet_b0_features_0_0.mlir | MAGIC | 8 | 1 | 1.201 | 1.201 | 1.201 | 1.222 | 1.222 | 1.222 | 4,715,974 |
| 001_efficientnet_b0_features_0_0.mlir | MAGIC | 2 | 1 | 1.201 | 1.201 | 1.201 | 1.222 | 1.222 | 1.222 | 4,715,974 |
| 001_efficientnet_b0_features_0_0.mlir | SIM-DRAM | 8 | 1 | 1.153 | 1.153 | 1.153 | 2.452 | 2.452 | 2.452 | 4,084,406 |
| 001_efficientnet_b0_features_0_0.mlir | SIM-DRAM | 2 | 1 | 1.153 | 1.153 | 1.153 | 1.363 | 1.363 | 1.363 | 4,084,406 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.435 | 1.435 | 1.435 | 3.517 | 3.517 | 3.517 | 4,053,131 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.435 | 1.435 | 1.435 | 2.070 | 2.070 | 2.070 | 4,053,131 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 2.207 | 2.207 | 2.207 | 2,800,206 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.403 | 1.403 | 1.403 | 2,800,206 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.418 | 1.418 | 1.418 | 5.574 | 5.574 | 5.574 | 4,675,552 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.418 | 1.418 | 1.418 | 1.509 | 1.509 | 1.509 | 4,675,552 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.315 | 1.315 | 1.315 | 1.910 | 1.910 | 1.910 | 4,022,155 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.315 | 1.315 | 1.315 | 1.303 | 1.303 | 1.303 | 4,022,155 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.418 | 1.418 | 1.418 | 1.427 | 1.427 | 1.427 | 4,669,056 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.418 | 1.418 | 1.418 | 1.119 | 1.119 | 1.119 | 4,669,056 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.315 | 1.315 | 1.315 | 2.509 | 2.509 | 2.509 | 3,570,637 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.315 | 1.315 | 1.315 | 1.377 | 1.377 | 1.377 | 3,570,637 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.088 | 1.088 | 1.088 | 2.075 | 2.075 | 2.075 | 4,554,996 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.088 | 1.088 | 1.088 | 1.968 | 1.968 | 1.968 | 4,554,996 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.069 | 1.069 | 1.069 | 2.112 | 2.112 | 2.112 | 3,736,479 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.069 | 1.069 | 1.069 | 2.112 | 2.112 | 2.112 | 3,736,479 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.208 | 1.208 | 1.208 | 1.533 | 1.533 | 1.533 | 4,487,187 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.208 | 1.208 | 1.208 | 1.179 | 1.179 | 1.179 | 4,487,187 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.153 | 1.153 | 1.153 | 1.380 | 1.380 | 1.380 | 3,550,136 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.153 | 1.153 | 1.153 | 1.380 | 1.380 | 1.380 | 3,550,136 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 2.167 | 2.167 | 2.167 | 4,618,887 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.308 | 1.308 | 1.308 | 4,618,887 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 2.511 | 2.511 | 2.511 | 3,497,748 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.378 | 1.378 | 1.378 | 3,497,748 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 1.134 | 1.134 | 1.134 | 4,116,697 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.068 | 1.068 | 1.068 | 4,116,697 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 1.225 | 1.225 | 1.225 | 3,910,357 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.060 | 1.060 | 1.060 | 3,910,357 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | MAGIC | 8 | 1 | 1.424 | 1.424 | 1.424 | 1.700 | 1.700 | 1.700 | 4,604,838 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | MAGIC | 2 | 1 | 1.424 | 1.424 | 1.424 | 1.394 | 1.394 | 1.394 | 4,604,838 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 1.366 | 1.366 | 1.366 | 4,480,858 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.102 | 1.102 | 1.102 | 4,480,858 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 1.120 | 1.120 | 1.120 | 4,558,676 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.055 | 1.055 | 1.055 | 4,558,676 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.449 | 1.449 | 1.449 | 4,445,495 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.119 | 1.119 | 1.119 | 4,445,495 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | MAGIC | 8 | 1 | 1.435 | 1.435 | 1.435 | 1.454 | 1.454 | 1.454 | 3,259,808 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | MAGIC | 2 | 1 | 1.435 | 1.435 | 1.435 | 1.255 | 1.255 | 1.255 | 3,259,808 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.733 | 1.733 | 1.733 | 2,814,310 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.206 | 1.206 | 1.206 | 2,814,310 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 2.759 | 2.759 | 2.759 | 4,341,573 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.491 | 1.491 | 1.491 | 4,341,573 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.469 | 1.469 | 1.469 | 3,797,561 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.119 | 1.119 | 1.119 | 3,797,561 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 2.755 | 2.755 | 2.755 | 4,343,801 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.490 | 1.490 | 1.490 | 4,343,801 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.469 | 1.469 | 1.469 | 3,803,479 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.119 | 1.119 | 1.119 | 3,803,479 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | MAGIC | 8 | 1 | 1.391 | 1.391 | 1.391 | 1.223 | 1.223 | 1.223 | 4,743,578 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | MAGIC | 2 | 1 | 1.391 | 1.391 | 1.391 | 1.112 | 1.112 | 1.112 | 4,743,578 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | SIM-DRAM | 8 | 1 | 1.299 | 1.299 | 1.299 | 1.164 | 1.164 | 1.164 | 4,343,421 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | SIM-DRAM | 2 | 1 | 1.299 | 1.299 | 1.299 | 1.041 | 1.041 | 1.041 | 4,343,421 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | MAGIC | 8 | 1 | 1.420 | 1.420 | 1.420 | 1.673 | 1.673 | 1.673 | 4,687,317 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | MAGIC | 2 | 1 | 1.420 | 1.420 | 1.420 | 1.169 | 1.169 | 1.169 | 4,687,317 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | SIM-DRAM | 8 | 1 | 1.316 | 1.316 | 1.316 | 1.730 | 1.730 | 1.730 | 4,605,698 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | SIM-DRAM | 2 | 1 | 1.316 | 1.316 | 1.316 | 1.205 | 1.205 | 1.205 | 4,605,698 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | MAGIC | 8 | 1 | 1.420 | 1.420 | 1.420 | 3.485 | 3.485 | 3.485 | 4,698,209 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | MAGIC | 2 | 1 | 1.420 | 1.420 | 1.420 | 1.710 | 1.710 | 1.710 | 4,698,209 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | SIM-DRAM | 8 | 1 | 1.316 | 1.316 | 1.316 | 3.556 | 3.556 | 3.556 | 4,568,381 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | SIM-DRAM | 2 | 1 | 1.316 | 1.316 | 1.316 | 1.730 | 1.730 | 1.730 | 4,568,381 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | MAGIC | 8 | 1 | 1.188 | 1.188 | 1.188 | 1.518 | 1.518 | 1.518 | 4,790,077 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | MAGIC | 2 | 1 | 1.188 | 1.188 | 1.188 | 1.419 | 1.419 | 1.419 | 4,790,077 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | SIM-DRAM | 8 | 1 | 1.141 | 1.141 | 1.141 | 1.236 | 1.236 | 1.236 | 4,646,260 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | SIM-DRAM | 2 | 1 | 1.141 | 1.141 | 1.141 | 1.117 | 1.117 | 1.117 | 4,646,260 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.208 | 1.208 | 1.208 | 2.444 | 2.444 | 2.444 | 4,451,877 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.208 | 1.208 | 1.208 | 1.723 | 1.723 | 1.723 | 4,451,877 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.153 | 1.153 | 1.153 | 1.531 | 1.531 | 1.531 | 3,679,493 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.153 | 1.153 | 1.153 | 1.265 | 1.265 | 1.265 | 3,679,493 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 2.113 | 2.113 | 2.113 | 4,542,902 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.299 | 1.299 | 1.299 | 4,542,902 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 2.466 | 2.466 | 2.466 | 3,427,223 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.367 | 1.367 | 1.367 | 3,427,223 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.334 | 1.334 | 1.334 | 2.474 | 2.474 | 2.474 | 4,056,060 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.334 | 1.334 | 1.334 | 1.739 | 1.739 | 1.739 | 4,056,060 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.260 | 1.260 | 1.260 | 1.531 | 1.531 | 1.531 | 2,831,733 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.260 | 1.260 | 1.260 | 1.531 | 1.531 | 1.531 | 2,831,733 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 2.980 | 2.980 | 2.980 | 4,615,101 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.794 | 1.794 | 1.794 | 4,615,101 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.309 | 1.309 | 1.309 | 1.759 | 1.759 | 1.759 | 3,513,154 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.309 | 1.309 | 1.309 | 1.759 | 1.759 | 1.759 | 3,513,154 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 2.730 | 2.730 | 2.730 | 4,604,331 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.695 | 1.695 | 1.695 | 4,604,331 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 2.510 | 2.510 | 2.510 | 3,436,075 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.755 | 1.755 | 1.755 | 3,436,075 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | MAGIC | 8 | 1 | 1.421 | 1.421 | 1.421 | 3.115 | 3.115 | 3.115 | 4,718,695 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | MAGIC | 2 | 1 | 1.421 | 1.421 | 1.421 | 1.635 | 1.635 | 1.635 | 4,718,695 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.316 | 1.316 | 1.316 | 1.642 | 1.642 | 1.642 | 4,468,861 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.316 | 1.316 | 1.316 | 1.193 | 1.193 | 1.193 | 4,468,861 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.142 | 1.142 | 1.142 | 1.374 | 1.374 | 1.374 | 4,677,358 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.142 | 1.142 | 1.142 | 1.115 | 1.115 | 1.115 | 4,677,358 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.116 | 1.116 | 1.116 | 1.725 | 1.725 | 1.725 | 3,946,504 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.116 | 1.116 | 1.116 | 1.362 | 1.362 | 1.362 | 3,946,504 |
| 050_efficientnet_b0_classifier_1.mlir | MAGIC | 8 | 1 | 2.028 | 2.028 | 2.028 | 2.702 | 2.702 | 2.702 | 13,232 |
| 050_efficientnet_b0_classifier_1.mlir | MAGIC | 2 | 1 | 2.028 | 2.028 | 2.028 | 1.956 | 1.956 | 1.956 | 13,198 |
| 050_efficientnet_b0_classifier_1.mlir | SIM-DRAM | 8 | 1 | 1.778 | 1.778 | 1.778 | 1.526 | 1.526 | 1.526 | 13,298 |
| 050_efficientnet_b0_classifier_1.mlir | SIM-DRAM | 2 | 1 | 1.778 | 1.778 | 1.778 | 1.526 | 1.526 | 1.526 | 13,289 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | MAGIC | 8 | 1 | 2.028 | 2.028 | 2.028 | 3.639 | 3.639 | 3.639 | 7,628 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | MAGIC | 2 | 1 | 2.028 | 2.028 | 2.028 | 1.904 | 1.904 | 1.904 | 7,660 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | SIM-DRAM | 8 | 1 | 1.778 | 1.778 | 1.778 | 1.840 | 1.840 | 1.840 | 7,681 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | SIM-DRAM | 2 | 1 | 1.778 | 1.778 | 1.778 | 1.840 | 1.840 | 1.840 | 7,674 |

| Model | Substrate | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|
| resnet50 | MAGIC | 1.35 | 1.36 | 1.35 | 0.54 |
| resnet50 | SIM-DRAM | 1.26 | 1.48 | 1.26 | 0.81 |
| efficientnet_b0 | MAGIC | 1.40 | 2.86 | 1.40 | 1.65 |
| efficientnet_b0 | SIM-DRAM | 1.30 | 2.44 | 1.30 | 1.53 |

## ARES

| Layer | Substrate | GiB | Seeds | Energy median | Energy worst | Energy best | Latency median | Latency worst | Latency best | Evals (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| layerinfo.resnet50.l26.conv26.linalg.mlir | MAGIC | 8 | 1 | 1.638 | 1.638 | 1.638 | 0.947 | 0.947 | 0.947 | 4,263,124 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | MAGIC | 2 | 1 | 1.638 | 1.638 | 1.638 | 0.936 | 0.936 | 0.936 | 4,263,124 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | SIM-DRAM | 8 | 1 | 2.033 | 2.033 | 2.033 | 0.910 | 0.910 | 0.910 | 4,015,030 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | SIM-DRAM | 2 | 1 | 2.033 | 2.033 | 2.033 | 0.832 | 0.832 | 0.832 | 4,015,030 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 8 | 1 | 1.637 | 1.637 | 1.637 | 1.028 | 1.028 | 1.028 | 4,111,526 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 2 | 1 | 1.637 | 1.637 | 1.637 | 1.015 | 1.015 | 1.015 | 4,111,526 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 8 | 1 | 1.760 | 1.760 | 1.760 | 0.961 | 0.961 | 0.961 | 3,902,917 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 2 | 1 | 1.760 | 1.760 | 1.760 | 0.917 | 0.917 | 0.917 | 3,902,917 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.635 | 1.635 | 1.635 | 0.708 | 0.708 | 0.708 | 4,577,544 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.635 | 1.635 | 1.635 | 0.708 | 0.708 | 0.708 | 4,577,544 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.912 | 1.912 | 1.912 | 1.117 | 1.117 | 1.117 | 3,420,993 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 2.117 | 2.117 | 2.117 | 0.857 | 0.857 | 0.857 | 3,420,993 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.635 | 1.635 | 1.635 | 0.755 | 0.755 | 0.755 | 4,534,377 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.635 | 1.635 | 1.635 | 0.755 | 0.755 | 0.755 | 4,534,377 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.871 | 1.871 | 1.871 | 1.385 | 1.385 | 1.385 | 3,350,384 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.792 | 1.792 | 1.792 | 1.117 | 1.117 | 1.117 | 3,350,384 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.780 | 1.780 | 1.780 | 0.550 | 0.550 | 0.550 | 4,311,463 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.780 | 1.780 | 1.780 | 0.544 | 0.544 | 0.544 | 4,311,463 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 2.816 | 2.816 | 2.816 | 0.603 | 0.603 | 0.603 | 3,332,595 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 3.024 | 3.024 | 3.024 | 0.397 | 0.397 | 0.397 | 3,332,595 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | MAGIC | 8 | 1 | 2.005 | 2.005 | 2.005 | 0.575 | 0.575 | 0.575 | 3,986,399 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | MAGIC | 2 | 1 | 2.005 | 2.005 | 2.005 | 0.572 | 0.572 | 0.572 | 3,986,399 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 2.590 | 2.590 | 2.590 | 0.621 | 0.621 | 0.621 | 2,631,783 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.993 | 1.993 | 1.993 | 0.318 | 0.318 | 0.318 | 2,631,783 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.647 | 1.647 | 1.647 | 0.727 | 0.727 | 0.727 | 4,156,756 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.647 | 1.647 | 1.647 | 0.727 | 0.727 | 0.727 | 4,156,756 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 2.129 | 2.129 | 2.129 | 1.129 | 1.129 | 1.129 | 2,817,292 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 2.129 | 2.129 | 2.129 | 0.858 | 0.858 | 0.858 | 2,817,292 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | MAGIC | 8 | 1 | 1.553 | 1.553 | 1.553 | 0.792 | 0.792 | 0.792 | 4,732,720 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | MAGIC | 2 | 1 | 1.553 | 1.553 | 1.553 | 0.792 | 0.792 | 0.792 | 4,732,720 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | SIM-DRAM | 8 | 1 | 1.883 | 1.883 | 1.883 | 1.085 | 1.085 | 1.085 | 4,549,356 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | SIM-DRAM | 2 | 1 | 1.434 | 1.434 | 1.434 | 1.038 | 1.038 | 1.038 | 4,549,356 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | MAGIC | 8 | 1 | 1.552 | 1.552 | 1.552 | 0.794 | 0.794 | 0.794 | 4,733,198 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | MAGIC | 2 | 1 | 1.552 | 1.552 | 1.552 | 0.794 | 0.794 | 0.794 | 4,733,198 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | SIM-DRAM | 8 | 1 | 1.872 | 1.872 | 1.872 | 1.085 | 1.085 | 1.085 | 4,548,035 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | SIM-DRAM | 2 | 1 | 1.433 | 1.433 | 1.433 | 1.038 | 1.038 | 1.038 | 4,548,035 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | MAGIC | 8 | 1 | 1.633 | 1.633 | 1.633 | 0.937 | 0.937 | 0.937 | 4,601,979 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | MAGIC | 2 | 1 | 1.633 | 1.633 | 1.633 | 0.927 | 0.927 | 0.927 | 4,601,979 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | SIM-DRAM | 8 | 1 | 2.028 | 2.028 | 2.028 | 0.910 | 0.910 | 0.910 | 4,482,789 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | SIM-DRAM | 2 | 1 | 2.028 | 2.028 | 2.028 | 0.832 | 0.832 | 0.832 | 4,482,789 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | MAGIC | 8 | 1 | 1.632 | 1.632 | 1.632 | 1.013 | 1.013 | 1.013 | 4,685,264 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | MAGIC | 2 | 1 | 1.632 | 1.632 | 1.632 | 1.000 | 1.000 | 1.000 | 4,685,264 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | SIM-DRAM | 8 | 1 | 2.028 | 2.028 | 2.028 | 0.961 | 0.961 | 0.961 | 4,610,192 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | SIM-DRAM | 2 | 1 | 1.757 | 1.757 | 1.757 | 0.916 | 0.916 | 0.916 | 4,610,192 |
| 049_efficientnet_b0_features_8_0.mlir | MAGIC | 8 | 1 | 1.598 | 1.598 | 1.598 | 0.800 | 0.800 | 0.800 | 3,822,715 |
| 049_efficientnet_b0_features_8_0.mlir | MAGIC | 2 | 1 | 1.598 | 1.598 | 1.598 | 0.800 | 0.800 | 0.800 | 3,822,715 |
| 049_efficientnet_b0_features_8_0.mlir | SIM-DRAM | 8 | 1 | 2.068 | 2.068 | 2.068 | 0.847 | 0.847 | 0.847 | 2,844,394 |
| 049_efficientnet_b0_features_8_0.mlir | SIM-DRAM | 2 | 1 | 2.068 | 2.068 | 2.068 | 0.697 | 0.697 | 0.697 | 2,844,394 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 8 | 1 | 2.176 | 2.176 | 2.176 | 0.494 | 0.494 | 0.494 | 4,636,213 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 2 | 1 | 2.176 | 2.176 | 2.176 | 0.494 | 0.494 | 0.494 | 4,636,213 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.968 | 1.968 | 1.968 | 0.432 | 0.432 | 0.432 | 4,123,893 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.917 | 1.917 | 1.917 | 0.262 | 0.262 | 0.262 | 4,123,893 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.550 | 1.550 | 1.550 | 0.399 | 0.399 | 0.399 | 4,649,052 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.550 | 1.550 | 1.550 | 0.394 | 0.394 | 0.394 | 4,649,052 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 2.158 | 2.158 | 2.158 | 0.439 | 0.439 | 0.439 | 4,034,727 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.877 | 1.877 | 1.877 | 0.245 | 0.245 | 0.245 | 4,034,727 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.633 | 1.633 | 1.633 | 0.704 | 0.704 | 0.704 | 4,703,396 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.633 | 1.633 | 1.633 | 0.704 | 0.704 | 0.704 | 4,703,396 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.870 | 1.870 | 1.870 | 1.128 | 1.128 | 1.128 | 3,692,892 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.958 | 1.958 | 1.958 | 0.857 | 0.857 | 0.857 | 3,692,892 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | MAGIC | 8 | 1 | 1.612 | 1.612 | 1.612 | 0.659 | 0.659 | 0.659 | 4,687,861 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | MAGIC | 2 | 1 | 1.612 | 1.612 | 1.612 | 0.655 | 0.655 | 0.655 | 4,687,861 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | SIM-DRAM | 8 | 1 | 1.934 | 1.934 | 1.934 | 0.833 | 0.833 | 0.833 | 4,518,313 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | SIM-DRAM | 2 | 1 | 1.955 | 1.955 | 1.955 | 0.592 | 0.592 | 0.592 | 4,518,313 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.646 | 1.646 | 1.646 | 0.729 | 0.729 | 0.729 | 4,160,007 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.646 | 1.646 | 1.646 | 0.729 | 0.729 | 0.729 | 4,160,007 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 2.126 | 2.126 | 2.126 | 1.129 | 1.129 | 1.129 | 2,869,188 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 2.126 | 2.126 | 2.126 | 0.858 | 0.858 | 0.858 | 2,869,188 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.728 | 1.728 | 1.728 | 0.634 | 0.634 | 0.634 | 4,199,154 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.728 | 1.728 | 1.728 | 0.634 | 0.634 | 0.634 | 4,199,154 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 2.227 | 2.227 | 2.227 | 0.828 | 0.828 | 0.828 | 2,778,608 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 2.227 | 2.227 | 2.227 | 0.590 | 0.590 | 0.590 | 2,778,608 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | MAGIC | 8 | 1 | 1.647 | 1.647 | 1.647 | 1.078 | 1.078 | 1.078 | 3,302,798 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | MAGIC | 2 | 1 | 1.647 | 1.647 | 1.647 | 1.065 | 1.065 | 1.065 | 3,302,798 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | SIM-DRAM | 8 | 1 | 2.040 | 2.040 | 2.040 | 0.963 | 0.963 | 0.963 | 2,934,069 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | SIM-DRAM | 2 | 1 | 1.768 | 1.768 | 1.768 | 0.918 | 0.918 | 0.918 | 2,934,069 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 8 | 1 | 1.647 | 1.647 | 1.647 | 0.989 | 0.989 | 0.989 | 3,252,060 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 2 | 1 | 1.647 | 1.647 | 1.647 | 0.978 | 0.978 | 0.978 | 3,252,060 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 8 | 1 | 2.041 | 2.041 | 2.041 | 0.911 | 0.911 | 0.911 | 2,785,922 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 2 | 1 | 2.041 | 2.041 | 2.041 | 0.833 | 0.833 | 0.833 | 2,785,922 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.620 | 1.620 | 1.620 | 0.716 | 0.716 | 0.716 | 4,700,302 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.620 | 1.620 | 1.620 | 0.716 | 0.716 | 0.716 | 4,700,302 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.866 | 1.866 | 1.866 | 1.128 | 1.128 | 1.128 | 3,751,712 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.943 | 1.943 | 1.943 | 0.858 | 0.858 | 0.858 | 3,751,712 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.700 | 1.700 | 1.700 | 0.651 | 0.651 | 0.651 | 4,702,773 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.700 | 1.700 | 1.700 | 0.651 | 0.651 | 0.651 | 4,702,773 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.865 | 1.865 | 1.865 | 0.877 | 0.877 | 0.877 | 3,970,117 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 2.099 | 2.099 | 2.099 | 0.605 | 0.605 | 0.605 | 3,970,117 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.766 | 1.766 | 1.766 | 0.289 | 0.289 | 0.289 | 4,534,867 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.766 | 1.766 | 1.766 | 0.286 | 0.286 | 0.286 | 4,534,867 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 2.742 | 2.742 | 2.742 | 0.279 | 0.279 | 0.279 | 3,702,970 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 3.266 | 3.266 | 3.266 | 0.193 | 0.193 | 0.193 | 3,702,970 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.579 | 1.579 | 1.579 | 0.588 | 0.588 | 0.588 | 4,641,052 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.579 | 1.579 | 1.579 | 0.588 | 0.588 | 0.588 | 4,641,052 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 2.127 | 2.127 | 2.127 | 0.559 | 0.559 | 0.559 | 3,691,437 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 2.158 | 2.158 | 2.158 | 0.370 | 0.370 | 0.370 | 3,691,437 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.634 | 1.634 | 1.634 | 0.656 | 0.656 | 0.656 | 4,681,277 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.634 | 1.634 | 1.634 | 0.656 | 0.656 | 0.656 | 4,681,277 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.913 | 1.913 | 1.913 | 0.893 | 0.893 | 0.893 | 3,584,052 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.833 | 1.833 | 1.833 | 0.610 | 0.610 | 0.610 | 3,584,052 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | MAGIC | 8 | 1 | 1.637 | 1.637 | 1.637 | 0.947 | 0.947 | 0.947 | 4,250,309 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | MAGIC | 2 | 1 | 1.637 | 1.637 | 1.637 | 0.936 | 0.936 | 0.936 | 4,250,309 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | SIM-DRAM | 8 | 1 | 2.032 | 2.032 | 2.032 | 0.910 | 0.910 | 0.910 | 4,015,846 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | SIM-DRAM | 2 | 1 | 2.032 | 2.032 | 2.032 | 0.832 | 0.832 | 0.832 | 4,015,846 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | MAGIC | 8 | 1 | 1.556 | 1.556 | 1.556 | 0.804 | 0.804 | 0.804 | 4,626,082 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | MAGIC | 2 | 1 | 1.556 | 1.556 | 1.556 | 0.804 | 0.804 | 0.804 | 4,626,082 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | SIM-DRAM | 8 | 1 | 1.795 | 1.795 | 1.795 | 1.085 | 1.085 | 1.085 | 4,323,806 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | SIM-DRAM | 2 | 1 | 1.425 | 1.425 | 1.425 | 1.038 | 1.038 | 1.038 | 4,323,806 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | MAGIC | 8 | 1 | 1.555 | 1.555 | 1.555 | 0.805 | 0.805 | 0.805 | 4,625,380 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | MAGIC | 2 | 1 | 1.555 | 1.555 | 1.555 | 0.805 | 0.805 | 0.805 | 4,625,380 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | SIM-DRAM | 8 | 1 | 1.874 | 1.874 | 1.874 | 1.085 | 1.085 | 1.085 | 4,326,931 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | SIM-DRAM | 2 | 1 | 1.425 | 1.425 | 1.425 | 1.038 | 1.038 | 1.038 | 4,326,931 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | MAGIC | 8 | 1 | 1.634 | 1.634 | 1.634 | 1.016 | 1.016 | 1.016 | 4,555,359 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | MAGIC | 2 | 1 | 1.634 | 1.634 | 1.634 | 1.003 | 1.003 | 1.003 | 4,555,359 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | SIM-DRAM | 8 | 1 | 2.030 | 2.030 | 2.030 | 0.961 | 0.961 | 0.961 | 4,453,998 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | SIM-DRAM | 2 | 1 | 1.758 | 1.758 | 1.758 | 0.916 | 0.916 | 0.916 | 4,453,998 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | MAGIC | 8 | 1 | 1.634 | 1.634 | 1.634 | 0.934 | 0.934 | 0.934 | 4,695,380 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | MAGIC | 2 | 1 | 1.634 | 1.634 | 1.634 | 0.923 | 0.923 | 0.923 | 4,695,380 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | SIM-DRAM | 8 | 1 | 2.030 | 2.030 | 2.030 | 0.910 | 0.910 | 0.910 | 4,607,934 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | SIM-DRAM | 2 | 1 | 2.030 | 2.030 | 2.030 | 0.832 | 0.832 | 0.832 | 4,607,934 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | MAGIC | 8 | 1 | 1.551 | 1.551 | 1.551 | 0.386 | 0.386 | 0.386 | 4,644,552 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | MAGIC | 2 | 1 | 1.551 | 1.551 | 1.551 | 0.381 | 0.381 | 0.381 | 4,644,552 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | SIM-DRAM | 8 | 1 | 2.160 | 2.160 | 2.160 | 0.417 | 0.417 | 0.417 | 4,032,854 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.949 | 1.949 | 1.949 | 0.235 | 0.235 | 0.235 | 4,032,854 |
| 001_efficientnet_b0_features_0_0.mlir | MAGIC | 8 | 1 | 1.635 | 1.635 | 1.635 | 0.506 | 0.506 | 0.506 | 4,715,974 |
| 001_efficientnet_b0_features_0_0.mlir | MAGIC | 2 | 1 | 1.635 | 1.635 | 1.635 | 0.503 | 0.503 | 0.503 | 4,715,974 |
| 001_efficientnet_b0_features_0_0.mlir | SIM-DRAM | 8 | 1 | 1.813 | 1.813 | 1.813 | 0.757 | 0.757 | 0.757 | 4,084,406 |
| 001_efficientnet_b0_features_0_0.mlir | SIM-DRAM | 2 | 1 | 2.041 | 2.041 | 2.041 | 0.575 | 0.575 | 0.575 | 4,084,406 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.564 | 1.564 | 1.564 | 0.803 | 0.803 | 0.803 | 4,053,131 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.564 | 1.564 | 1.564 | 0.803 | 0.803 | 0.803 | 4,053,131 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 2.039 | 2.039 | 2.039 | 0.784 | 0.784 | 0.784 | 2,800,206 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 2.067 | 2.067 | 2.067 | 0.633 | 0.633 | 0.633 | 2,800,206 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.708 | 1.708 | 1.708 | 0.563 | 0.563 | 0.563 | 4,675,552 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.708 | 1.708 | 1.708 | 0.557 | 0.557 | 0.557 | 4,675,552 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 2.207 | 2.207 | 2.207 | 0.685 | 0.685 | 0.685 | 4,022,155 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 2.207 | 2.207 | 2.207 | 0.461 | 0.461 | 0.461 | 4,022,155 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.626 | 1.626 | 1.626 | 0.663 | 0.663 | 0.663 | 4,669,056 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.708 | 1.708 | 1.708 | 0.647 | 0.647 | 0.647 | 4,669,056 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.904 | 1.904 | 1.904 | 0.893 | 0.893 | 0.893 | 3,570,637 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.904 | 1.904 | 1.904 | 0.610 | 0.610 | 0.610 | 3,570,637 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.990 | 1.990 | 1.990 | 0.359 | 0.359 | 0.359 | 4,554,996 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.990 | 1.990 | 1.990 | 0.359 | 0.359 | 0.359 | 4,554,996 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 2.034 | 2.034 | 2.034 | 0.397 | 0.397 | 0.397 | 3,736,479 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 2.473 | 2.473 | 2.473 | 0.224 | 0.224 | 0.224 | 3,736,479 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | MAGIC | 8 | 1 | 2.345 | 2.345 | 2.345 | 0.419 | 0.419 | 0.419 | 4,487,187 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | MAGIC | 2 | 1 | 2.345 | 2.345 | 2.345 | 0.417 | 0.417 | 0.417 | 4,487,187 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.971 | 1.971 | 1.971 | 0.391 | 0.391 | 0.391 | 3,550,136 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 2.372 | 2.372 | 2.372 | 0.249 | 0.249 | 0.249 | 3,550,136 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.637 | 1.637 | 1.637 | 0.659 | 0.659 | 0.659 | 4,618,887 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.637 | 1.637 | 1.637 | 0.659 | 0.659 | 0.659 | 4,618,887 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 2.033 | 2.033 | 2.033 | 0.893 | 0.893 | 0.893 | 3,497,748 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.822 | 1.822 | 1.822 | 0.610 | 0.610 | 0.610 | 3,497,748 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | MAGIC | 8 | 1 | 1.638 | 1.638 | 1.638 | 1.028 | 1.028 | 1.028 | 4,116,697 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | MAGIC | 2 | 1 | 1.638 | 1.638 | 1.638 | 1.015 | 1.015 | 1.015 | 4,116,697 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | SIM-DRAM | 8 | 1 | 2.033 | 2.033 | 2.033 | 0.961 | 0.961 | 0.961 | 3,910,357 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | SIM-DRAM | 2 | 1 | 1.761 | 1.761 | 1.761 | 0.917 | 0.917 | 0.917 | 3,910,357 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | MAGIC | 8 | 1 | 1.635 | 1.635 | 1.635 | 0.936 | 0.936 | 0.936 | 4,604,838 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | MAGIC | 2 | 1 | 1.635 | 1.635 | 1.635 | 0.925 | 0.925 | 0.925 | 4,604,838 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | SIM-DRAM | 8 | 1 | 2.031 | 2.031 | 2.031 | 0.910 | 0.910 | 0.910 | 4,480,858 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | SIM-DRAM | 2 | 1 | 2.031 | 2.031 | 2.031 | 0.832 | 0.832 | 0.832 | 4,480,858 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | MAGIC | 8 | 1 | 1.633 | 1.633 | 1.633 | 1.016 | 1.016 | 1.016 | 4,558,676 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | MAGIC | 2 | 1 | 1.633 | 1.633 | 1.633 | 1.003 | 1.003 | 1.003 | 4,558,676 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | SIM-DRAM | 8 | 1 | 1.757 | 1.757 | 1.757 | 0.961 | 0.961 | 0.961 | 4,445,495 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | SIM-DRAM | 2 | 1 | 1.757 | 1.757 | 1.757 | 0.916 | 0.916 | 0.916 | 4,445,495 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | MAGIC | 8 | 1 | 1.647 | 1.647 | 1.647 | 0.989 | 0.989 | 0.989 | 3,259,808 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | MAGIC | 2 | 1 | 1.647 | 1.647 | 1.647 | 0.978 | 0.978 | 0.978 | 3,259,808 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | SIM-DRAM | 8 | 1 | 2.040 | 2.040 | 2.040 | 0.911 | 0.911 | 0.911 | 2,814,310 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | SIM-DRAM | 2 | 1 | 2.040 | 2.040 | 2.040 | 0.833 | 0.833 | 0.833 | 2,814,310 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | MAGIC | 8 | 1 | 1.565 | 1.565 | 1.565 | 0.855 | 0.855 | 0.855 | 4,341,573 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | MAGIC | 2 | 1 | 1.565 | 1.565 | 1.565 | 0.855 | 0.855 | 0.855 | 4,341,573 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | SIM-DRAM | 8 | 1 | 1.768 | 1.768 | 1.768 | 1.086 | 1.086 | 1.086 | 3,797,561 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | SIM-DRAM | 2 | 1 | 1.681 | 1.681 | 1.681 | 1.040 | 1.040 | 1.040 | 3,797,561 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | MAGIC | 8 | 1 | 1.565 | 1.565 | 1.565 | 0.856 | 0.856 | 0.856 | 4,343,801 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | MAGIC | 2 | 1 | 1.565 | 1.565 | 1.565 | 0.856 | 0.856 | 0.856 | 4,343,801 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | SIM-DRAM | 8 | 1 | 1.768 | 1.768 | 1.768 | 1.086 | 1.086 | 1.086 | 3,803,479 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | SIM-DRAM | 2 | 1 | 1.681 | 1.681 | 1.681 | 1.040 | 1.040 | 1.040 | 3,803,479 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | MAGIC | 8 | 1 | 1.412 | 1.412 | 1.412 | 0.603 | 0.603 | 0.603 | 4,743,578 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | MAGIC | 2 | 1 | 1.412 | 1.412 | 1.412 | 0.603 | 0.603 | 0.603 | 4,743,578 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | SIM-DRAM | 8 | 1 | 1.913 | 1.913 | 1.913 | 1.029 | 1.029 | 1.029 | 4,343,421 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | SIM-DRAM | 2 | 1 | 1.449 | 1.449 | 1.449 | 0.993 | 0.993 | 0.993 | 4,343,421 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | MAGIC | 8 | 1 | 1.629 | 1.629 | 1.629 | 0.936 | 0.936 | 0.936 | 4,687,317 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | MAGIC | 2 | 1 | 1.629 | 1.629 | 1.629 | 0.926 | 0.926 | 0.926 | 4,687,317 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | SIM-DRAM | 8 | 1 | 2.024 | 2.024 | 2.024 | 0.910 | 0.910 | 0.910 | 4,605,698 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | SIM-DRAM | 2 | 1 | 2.024 | 2.024 | 2.024 | 0.832 | 0.832 | 0.832 | 4,605,698 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | MAGIC | 8 | 1 | 1.629 | 1.629 | 1.629 | 0.737 | 0.737 | 0.737 | 4,698,209 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | MAGIC | 2 | 1 | 1.629 | 1.629 | 1.629 | 0.730 | 0.730 | 0.730 | 4,698,209 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | SIM-DRAM | 8 | 1 | 1.841 | 1.841 | 1.841 | 1.259 | 1.259 | 1.259 | 4,568,381 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | SIM-DRAM | 2 | 1 | 2.112 | 2.112 | 2.112 | 0.985 | 0.985 | 0.985 | 4,568,381 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | MAGIC | 8 | 1 | 1.552 | 1.552 | 1.552 | 0.789 | 0.789 | 0.789 | 4,790,077 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | MAGIC | 2 | 1 | 1.552 | 1.552 | 1.552 | 0.789 | 0.789 | 0.789 | 4,790,077 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | SIM-DRAM | 8 | 1 | 1.759 | 1.759 | 1.759 | 1.084 | 1.084 | 1.084 | 4,646,260 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | SIM-DRAM | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.038 | 1.038 | 1.038 | 4,646,260 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | MAGIC | 8 | 1 | 2.345 | 2.345 | 2.345 | 0.534 | 0.534 | 0.534 | 4,451,877 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | MAGIC | 2 | 1 | 2.345 | 2.345 | 2.345 | 0.532 | 0.532 | 0.532 | 4,451,877 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 2.042 | 2.042 | 2.042 | 0.471 | 0.471 | 0.471 | 3,679,493 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.891 | 1.891 | 1.891 | 0.272 | 0.272 | 0.272 | 3,679,493 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.638 | 1.638 | 1.638 | 0.752 | 0.752 | 0.752 | 4,542,902 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.638 | 1.638 | 1.638 | 0.752 | 0.752 | 0.752 | 4,542,902 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.874 | 1.874 | 1.874 | 1.385 | 1.385 | 1.385 | 3,427,223 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.795 | 1.795 | 1.795 | 1.117 | 1.117 | 1.117 | 3,427,223 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.941 | 1.941 | 1.941 | 0.440 | 0.440 | 0.440 | 4,056,060 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.941 | 1.941 | 1.941 | 0.440 | 0.440 | 0.440 | 4,056,060 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 2.412 | 2.412 | 2.412 | 0.465 | 0.465 | 0.465 | 2,831,733 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 2.412 | 2.412 | 2.412 | 0.266 | 0.266 | 0.266 | 2,831,733 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.879 | 1.879 | 1.879 | 0.515 | 0.515 | 0.515 | 4,615,101 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.879 | 1.879 | 1.879 | 0.515 | 0.515 | 0.515 | 4,615,101 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 2.329 | 2.329 | 2.329 | 0.631 | 0.631 | 0.631 | 3,513,154 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 2.011 | 2.011 | 2.011 | 0.354 | 0.354 | 0.354 | 3,513,154 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.633 | 1.633 | 1.633 | 0.662 | 0.662 | 0.662 | 4,604,331 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.715 | 1.715 | 1.715 | 0.647 | 0.647 | 0.647 | 4,604,331 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.911 | 1.911 | 1.911 | 0.893 | 0.893 | 0.893 | 3,436,075 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.911 | 1.911 | 1.911 | 0.610 | 0.610 | 0.610 | 3,436,075 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | MAGIC | 8 | 1 | 1.631 | 1.631 | 1.631 | 0.797 | 0.797 | 0.797 | 4,718,695 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | MAGIC | 2 | 1 | 1.631 | 1.631 | 1.631 | 0.789 | 0.789 | 0.789 | 4,718,695 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.868 | 1.868 | 1.868 | 0.837 | 0.837 | 0.837 | 4,468,861 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.868 | 1.868 | 1.868 | 0.696 | 0.696 | 0.696 | 4,468,861 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.330 | 1.330 | 1.330 | 0.679 | 0.679 | 0.679 | 4,677,358 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.330 | 1.330 | 1.330 | 0.679 | 0.679 | 0.679 | 4,677,358 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.520 | 1.520 | 1.520 | 0.707 | 0.707 | 0.707 | 3,946,504 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.748 | 1.748 | 1.748 | 0.435 | 0.435 | 0.435 | 3,946,504 |
| 050_efficientnet_b0_classifier_1.mlir | MAGIC | 8 | 1 | 2.983 | 2.983 | 2.983 | 0.542 | 0.542 | 0.542 | 12,885 |
| 050_efficientnet_b0_classifier_1.mlir | MAGIC | 2 | 1 | 2.983 | 2.983 | 2.983 | 0.539 | 0.539 | 0.539 | 13,154 |
| 050_efficientnet_b0_classifier_1.mlir | SIM-DRAM | 8 | 1 | 3.850 | 3.850 | 3.850 | 0.383 | 0.383 | 0.383 | 13,249 |
| 050_efficientnet_b0_classifier_1.mlir | SIM-DRAM | 2 | 1 | 2.862 | 2.862 | 2.862 | 0.199 | 0.199 | 0.199 | 13,345 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | MAGIC | 8 | 1 | 2.487 | 2.487 | 2.487 | 0.724 | 0.724 | 0.724 | 7,688 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | MAGIC | 2 | 1 | 2.487 | 2.487 | 2.487 | 0.724 | 0.724 | 0.724 | 7,639 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | SIM-DRAM | 8 | 1 | 3.109 | 3.109 | 3.109 | 0.469 | 0.469 | 0.469 | 7,684 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | SIM-DRAM | 2 | 1 | 2.492 | 2.492 | 2.492 | 0.246 | 0.246 | 0.246 | 7,652 |

| Model | Substrate | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|
| resnet50 | MAGIC | 1.59 | 0.72 | 1.59 | 0.36 |
| resnet50 | SIM-DRAM | 1.91 | 0.99 | 1.72 | 0.65 |
| efficientnet_b0 | MAGIC | 1.66 | 0.65 | 1.67 | 0.65 |
| efficientnet_b0 | SIM-DRAM | 2.00 | 0.86 | 1.98 | 0.62 |

## MEDEA

| Layer | Substrate | GiB | Seeds | Energy median | Energy worst | Energy best | Latency median | Latency worst | Latency best | Evals (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| layerinfo.resnet50.l26.conv26.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 1.058 | 1.058 | 1.058 | 4,263,124 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.058 | 1.058 | 1.058 | 4,263,124 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 1.731 | 1.731 | 1.731 | 4,015,030 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.205 | 1.205 | 1.205 | 4,015,030 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 1.068 | 1.068 | 1.068 | 4,111,526 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.061 | 1.061 | 1.061 | 4,111,526 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 1.225 | 1.225 | 1.225 | 3,902,917 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.060 | 1.060 | 1.060 | 3,902,917 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.424 | 1.424 | 1.424 | 1.115 | 1.115 | 1.115 | 4,577,544 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.424 | 1.424 | 1.424 | 1.054 | 1.054 | 1.054 | 4,577,544 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 2.053 | 2.053 | 2.053 | 3,420,993 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.351 | 1.351 | 1.351 | 3,420,993 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.424 | 1.424 | 1.424 | 1.032 | 1.032 | 1.032 | 4,534,377 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.424 | 1.424 | 1.424 | 1.032 | 1.032 | 1.032 | 4,534,377 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 2.465 | 2.465 | 2.465 | 3,350,384 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.367 | 1.367 | 1.367 | 3,350,384 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.310 | 1.310 | 1.310 | 1.040 | 1.040 | 1.040 | 4,311,463 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.310 | 1.310 | 1.310 | 1.013 | 1.013 | 1.013 | 4,311,463 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.249 | 1.249 | 1.249 | 1.550 | 1.550 | 1.550 | 3,332,595 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.249 | 1.249 | 1.249 | 1.550 | 1.550 | 1.550 | 3,332,595 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.357 | 1.357 | 1.357 | 1.043 | 1.043 | 1.043 | 3,986,399 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.357 | 1.357 | 1.357 | 1.025 | 1.025 | 1.025 | 3,986,399 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.278 | 1.278 | 1.278 | 1.910 | 1.910 | 1.910 | 2,631,783 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.278 | 1.278 | 1.278 | 1.455 | 1.455 | 1.455 | 2,631,783 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 1.081 | 1.081 | 1.081 | 4,156,756 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.074 | 1.074 | 1.074 | 4,156,756 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 3.167 | 3.167 | 3.167 | 2,817,292 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.723 | 1.723 | 1.723 | 2,817,292 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | MAGIC | 8 | 1 | 1.189 | 1.189 | 1.189 | 1.393 | 1.393 | 1.393 | 4,732,720 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | MAGIC | 2 | 1 | 1.189 | 1.189 | 1.189 | 1.389 | 1.389 | 1.389 | 4,732,720 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | SIM-DRAM | 8 | 1 | 1.142 | 1.142 | 1.142 | 1.236 | 1.236 | 1.236 | 4,549,356 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | SIM-DRAM | 2 | 1 | 1.142 | 1.142 | 1.142 | 1.117 | 1.117 | 1.117 | 4,549,356 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | MAGIC | 8 | 1 | 1.259 | 1.259 | 1.259 | 1.420 | 1.420 | 1.420 | 4,733,198 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | MAGIC | 2 | 1 | 1.259 | 1.259 | 1.259 | 1.412 | 1.412 | 1.412 | 4,733,198 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | SIM-DRAM | 8 | 1 | 1.194 | 1.194 | 1.194 | 1.400 | 1.400 | 1.400 | 4,548,035 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | SIM-DRAM | 2 | 1 | 1.194 | 1.194 | 1.194 | 1.161 | 1.161 | 1.161 | 4,548,035 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 1.046 | 1.046 | 1.046 | 4,601,979 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.046 | 1.046 | 1.046 | 4,601,979 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.731 | 1.731 | 1.731 | 4,482,789 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.205 | 1.205 | 1.205 | 4,482,789 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 1.052 | 1.052 | 1.052 | 4,685,264 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.045 | 1.045 | 1.045 | 4,685,264 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.224 | 1.224 | 1.224 | 4,610,192 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.060 | 1.060 | 1.060 | 4,610,192 |
| 049_efficientnet_b0_features_8_0.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 1.124 | 1.124 | 1.124 | 3,822,715 |
| 049_efficientnet_b0_features_8_0.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.092 | 1.092 | 1.092 | 3,822,715 |
| 049_efficientnet_b0_features_8_0.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 2.339 | 2.339 | 2.339 | 2,844,394 |
| 049_efficientnet_b0_features_8_0.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.403 | 1.403 | 1.403 | 2,844,394 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.186 | 1.186 | 1.186 | 1.018 | 1.018 | 1.018 | 4,636,213 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.186 | 1.186 | 1.186 | 1.009 | 1.009 | 1.009 | 4,636,213 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.143 | 1.143 | 1.143 | 1.455 | 1.455 | 1.455 | 4,123,893 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.143 | 1.143 | 1.143 | 1.227 | 1.227 | 1.227 | 4,123,893 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.092 | 1.092 | 1.092 | 1.008 | 1.008 | 1.008 | 4,649,052 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.092 | 1.092 | 1.092 | 1.004 | 1.004 | 1.004 | 4,649,052 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.071 | 1.071 | 1.071 | 1.274 | 1.274 | 1.274 | 4,034,727 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.071 | 1.071 | 1.071 | 1.137 | 1.137 | 1.137 | 4,034,727 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 1.028 | 1.028 | 1.028 | 4,703,396 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.024 | 1.024 | 1.024 | 4,703,396 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 2.082 | 2.082 | 2.082 | 3,692,892 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.361 | 1.361 | 1.361 | 3,692,892 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | MAGIC | 8 | 1 | 1.408 | 1.408 | 1.408 | 1.015 | 1.015 | 1.015 | 4,687,861 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | MAGIC | 2 | 1 | 1.408 | 1.408 | 1.408 | 1.015 | 1.015 | 1.015 | 4,687,861 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | SIM-DRAM | 8 | 1 | 1.309 | 1.309 | 1.309 | 3.577 | 3.577 | 3.577 | 4,518,313 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | SIM-DRAM | 2 | 1 | 1.309 | 1.309 | 1.309 | 1.644 | 1.644 | 1.644 | 4,518,313 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.434 | 1.434 | 1.434 | 1.135 | 1.135 | 1.135 | 4,160,007 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.434 | 1.434 | 1.434 | 1.074 | 1.074 | 1.074 | 4,160,007 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.326 | 1.326 | 1.326 | 3.166 | 3.166 | 3.166 | 2,869,188 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.326 | 1.326 | 1.326 | 1.723 | 1.723 | 1.723 | 2,869,188 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.434 | 1.434 | 1.434 | 1.111 | 1.111 | 1.111 | 4,199,154 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.434 | 1.434 | 1.434 | 1.072 | 1.072 | 1.072 | 4,199,154 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.326 | 1.326 | 1.326 | 3.543 | 3.543 | 3.543 | 2,778,608 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.326 | 1.326 | 1.326 | 1.636 | 1.636 | 1.636 | 2,778,608 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | MAGIC | 8 | 1 | 1.435 | 1.435 | 1.435 | 1.169 | 1.169 | 1.169 | 3,302,798 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | MAGIC | 2 | 1 | 1.435 | 1.435 | 1.435 | 1.156 | 1.156 | 1.156 | 3,302,798 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.450 | 1.450 | 1.450 | 2,934,069 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.121 | 1.121 | 1.121 | 2,934,069 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 1.144 | 1.144 | 1.144 | 3,252,060 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.144 | 1.144 | 1.144 | 3,252,060 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.733 | 1.733 | 1.733 | 2,785,922 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.206 | 1.206 | 1.206 | 2,785,922 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.413 | 1.413 | 1.413 | 1.026 | 1.026 | 1.026 | 4,700,302 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.413 | 1.413 | 1.413 | 1.023 | 1.023 | 1.023 | 4,700,302 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.312 | 1.312 | 1.312 | 2.080 | 2.080 | 2.080 | 3,751,712 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.312 | 1.312 | 1.312 | 1.360 | 1.360 | 1.360 | 3,751,712 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.413 | 1.413 | 1.413 | 1.015 | 1.015 | 1.015 | 4,702,773 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.413 | 1.413 | 1.413 | 1.015 | 1.015 | 1.015 | 4,702,773 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.312 | 1.312 | 1.312 | 2.449 | 2.449 | 2.449 | 3,970,117 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.312 | 1.312 | 1.312 | 1.362 | 1.362 | 1.362 | 3,970,117 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.142 | 1.142 | 1.142 | 1.018 | 1.018 | 1.018 | 4,534,867 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.142 | 1.142 | 1.142 | 1.005 | 1.005 | 1.005 | 4,534,867 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 3,702,970 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 3,702,970 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.207 | 1.207 | 1.207 | 1.018 | 1.018 | 1.018 | 4,641,052 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.207 | 1.207 | 1.207 | 1.009 | 1.009 | 1.009 | 4,641,052 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.152 | 1.152 | 1.152 | 1.757 | 1.757 | 1.757 | 3,691,437 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.152 | 1.152 | 1.152 | 1.379 | 1.379 | 1.379 | 3,691,437 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.016 | 1.016 | 1.016 | 4,681,277 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.016 | 1.016 | 1.016 | 4,681,277 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 2.511 | 2.511 | 2.511 | 3,584,052 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.378 | 1.378 | 1.378 | 3,584,052 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 1.057 | 1.057 | 1.057 | 4,250,309 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.057 | 1.057 | 1.057 | 4,250,309 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 1.366 | 1.366 | 1.366 | 4,015,846 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.103 | 1.103 | 1.103 | 4,015,846 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | MAGIC | 8 | 1 | 1.227 | 1.227 | 1.227 | 1.437 | 1.437 | 1.437 | 4,626,082 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | MAGIC | 2 | 1 | 1.227 | 1.227 | 1.227 | 1.429 | 1.429 | 1.429 | 4,626,082 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | SIM-DRAM | 8 | 1 | 1.170 | 1.170 | 1.170 | 1.400 | 1.400 | 1.400 | 4,323,806 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | SIM-DRAM | 2 | 1 | 1.170 | 1.170 | 1.170 | 1.161 | 1.161 | 1.161 | 4,323,806 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | MAGIC | 8 | 1 | 1.262 | 1.262 | 1.262 | 1.435 | 1.435 | 1.435 | 4,625,380 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | MAGIC | 2 | 1 | 1.262 | 1.262 | 1.262 | 1.427 | 1.427 | 1.427 | 4,625,380 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | SIM-DRAM | 8 | 1 | 1.196 | 1.196 | 1.196 | 1.400 | 1.400 | 1.400 | 4,326,931 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | SIM-DRAM | 2 | 1 | 1.196 | 1.196 | 1.196 | 1.161 | 1.161 | 1.161 | 4,326,931 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.055 | 1.055 | 1.055 | 4,555,359 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.049 | 1.049 | 1.049 | 4,555,359 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 1.449 | 1.449 | 1.449 | 4,453,998 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.119 | 1.119 | 1.119 | 4,453,998 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.044 | 1.044 | 1.044 | 4,695,380 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.044 | 1.044 | 1.044 | 4,695,380 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.366 | 1.366 | 1.366 | 4,607,934 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.102 | 1.102 | 1.102 | 4,607,934 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | MAGIC | 8 | 1 | 1.092 | 1.092 | 1.092 | 1.008 | 1.008 | 1.008 | 4,644,552 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | MAGIC | 2 | 1 | 1.092 | 1.092 | 1.092 | 1.004 | 1.004 | 1.004 | 4,644,552 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.071 | 1.071 | 1.071 | 1.244 | 1.244 | 1.244 | 4,032,854 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.071 | 1.071 | 1.071 | 1.122 | 1.122 | 1.122 | 4,032,854 |
| 001_efficientnet_b0_features_0_0.mlir | MAGIC | 8 | 1 | 1.201 | 1.201 | 1.201 | 1.014 | 1.014 | 1.014 | 4,715,974 |
| 001_efficientnet_b0_features_0_0.mlir | MAGIC | 2 | 1 | 1.201 | 1.201 | 1.201 | 1.014 | 1.014 | 1.014 | 4,715,974 |
| 001_efficientnet_b0_features_0_0.mlir | SIM-DRAM | 8 | 1 | 1.153 | 1.153 | 1.153 | 2.452 | 2.452 | 2.452 | 4,084,406 |
| 001_efficientnet_b0_features_0_0.mlir | SIM-DRAM | 2 | 1 | 1.153 | 1.153 | 1.153 | 1.363 | 1.363 | 1.363 | 4,084,406 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.435 | 1.435 | 1.435 | 1.103 | 1.103 | 1.103 | 4,053,131 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.435 | 1.435 | 1.435 | 1.086 | 1.086 | 1.086 | 4,053,131 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 2.207 | 2.207 | 2.207 | 2,800,206 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.403 | 1.403 | 1.403 | 2,800,206 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.418 | 1.418 | 1.418 | 1.034 | 1.034 | 1.034 | 4,675,552 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.418 | 1.418 | 1.418 | 1.026 | 1.026 | 1.026 | 4,675,552 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.315 | 1.315 | 1.315 | 1.910 | 1.910 | 1.910 | 4,022,155 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.315 | 1.315 | 1.315 | 1.303 | 1.303 | 1.303 | 4,022,155 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.418 | 1.418 | 1.418 | 1.016 | 1.016 | 1.016 | 4,669,056 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.418 | 1.418 | 1.418 | 1.016 | 1.016 | 1.016 | 4,669,056 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.315 | 1.315 | 1.315 | 2.509 | 2.509 | 2.509 | 3,570,637 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.315 | 1.315 | 1.315 | 1.377 | 1.377 | 1.377 | 3,570,637 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.088 | 1.088 | 1.088 | 1.933 | 1.933 | 1.933 | 4,554,996 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.088 | 1.088 | 1.088 | 1.920 | 1.920 | 1.920 | 4,554,996 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.069 | 1.069 | 1.069 | 2.112 | 2.112 | 2.112 | 3,736,479 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.069 | 1.069 | 1.069 | 2.112 | 2.112 | 2.112 | 3,736,479 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.208 | 1.208 | 1.208 | 1.020 | 1.020 | 1.020 | 4,487,187 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.208 | 1.208 | 1.208 | 1.006 | 1.006 | 1.006 | 4,487,187 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.153 | 1.153 | 1.153 | 1.380 | 1.380 | 1.380 | 3,550,136 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.153 | 1.153 | 1.153 | 1.380 | 1.380 | 1.380 | 3,550,136 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 1.020 | 1.020 | 1.020 | 4,618,887 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.020 | 1.020 | 1.020 | 4,618,887 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 2.511 | 2.511 | 2.511 | 3,497,748 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.378 | 1.378 | 1.378 | 3,497,748 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 1.068 | 1.068 | 1.068 | 4,116,697 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.062 | 1.062 | 1.062 | 4,116,697 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 1.225 | 1.225 | 1.225 | 3,910,357 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.060 | 1.060 | 1.060 | 3,910,357 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | MAGIC | 8 | 1 | 1.424 | 1.424 | 1.424 | 1.047 | 1.047 | 1.047 | 4,604,838 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | MAGIC | 2 | 1 | 1.424 | 1.424 | 1.424 | 1.047 | 1.047 | 1.047 | 4,604,838 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 1.366 | 1.366 | 1.366 | 4,480,858 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.102 | 1.102 | 1.102 | 4,480,858 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 1.055 | 1.055 | 1.055 | 4,558,676 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.048 | 1.048 | 1.048 | 4,558,676 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.449 | 1.449 | 1.449 | 4,445,495 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.119 | 1.119 | 1.119 | 4,445,495 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | MAGIC | 8 | 1 | 1.435 | 1.435 | 1.435 | 1.143 | 1.143 | 1.143 | 3,259,808 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | MAGIC | 2 | 1 | 1.435 | 1.435 | 1.435 | 1.143 | 1.143 | 1.143 | 3,259,808 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.733 | 1.733 | 1.733 | 2,814,310 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.206 | 1.206 | 1.206 | 2,814,310 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 1.162 | 1.162 | 1.162 | 4,341,573 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.162 | 1.162 | 1.162 | 4,341,573 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.469 | 1.469 | 1.469 | 3,797,561 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.119 | 1.119 | 1.119 | 3,797,561 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 1.162 | 1.162 | 1.162 | 4,343,801 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.162 | 1.162 | 1.162 | 4,343,801 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.469 | 1.469 | 1.469 | 3,803,479 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.119 | 1.119 | 1.119 | 3,803,479 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | MAGIC | 8 | 1 | 1.391 | 1.391 | 1.391 | 1.056 | 1.056 | 1.056 | 4,743,578 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | MAGIC | 2 | 1 | 1.391 | 1.391 | 1.391 | 1.049 | 1.049 | 1.049 | 4,743,578 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | SIM-DRAM | 8 | 1 | 1.299 | 1.299 | 1.299 | 1.164 | 1.164 | 1.164 | 4,343,421 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | SIM-DRAM | 2 | 1 | 1.299 | 1.299 | 1.299 | 1.041 | 1.041 | 1.041 | 4,343,421 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | MAGIC | 8 | 1 | 1.420 | 1.420 | 1.420 | 1.043 | 1.043 | 1.043 | 4,687,317 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | MAGIC | 2 | 1 | 1.420 | 1.420 | 1.420 | 1.043 | 1.043 | 1.043 | 4,687,317 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | SIM-DRAM | 8 | 1 | 1.316 | 1.316 | 1.316 | 1.730 | 1.730 | 1.730 | 4,605,698 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | SIM-DRAM | 2 | 1 | 1.316 | 1.316 | 1.316 | 1.205 | 1.205 | 1.205 | 4,605,698 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | MAGIC | 8 | 1 | 1.420 | 1.420 | 1.420 | 1.026 | 1.026 | 1.026 | 4,698,209 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | MAGIC | 2 | 1 | 1.420 | 1.420 | 1.420 | 1.023 | 1.023 | 1.023 | 4,698,209 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | SIM-DRAM | 8 | 1 | 1.316 | 1.316 | 1.316 | 3.556 | 3.556 | 3.556 | 4,568,381 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | SIM-DRAM | 2 | 1 | 1.316 | 1.316 | 1.316 | 1.730 | 1.730 | 1.730 | 4,568,381 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | MAGIC | 8 | 1 | 1.188 | 1.188 | 1.188 | 1.389 | 1.389 | 1.389 | 4,790,077 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | MAGIC | 2 | 1 | 1.188 | 1.188 | 1.188 | 1.385 | 1.385 | 1.385 | 4,790,077 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | SIM-DRAM | 8 | 1 | 1.141 | 1.141 | 1.141 | 1.236 | 1.236 | 1.236 | 4,646,260 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | SIM-DRAM | 2 | 1 | 1.141 | 1.141 | 1.141 | 1.117 | 1.117 | 1.117 | 4,646,260 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.208 | 1.208 | 1.208 | 1.020 | 1.020 | 1.020 | 4,451,877 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.208 | 1.208 | 1.208 | 1.011 | 1.011 | 1.011 | 4,451,877 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.153 | 1.153 | 1.153 | 1.531 | 1.531 | 1.531 | 3,679,493 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.153 | 1.153 | 1.153 | 1.265 | 1.265 | 1.265 | 3,679,493 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 1.032 | 1.032 | 1.032 | 4,542,902 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.032 | 1.032 | 1.032 | 4,542,902 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 2.466 | 2.466 | 2.466 | 3,427,223 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.367 | 1.367 | 1.367 | 3,427,223 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.334 | 1.334 | 1.334 | 1.040 | 1.040 | 1.040 | 4,056,060 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.334 | 1.334 | 1.334 | 1.013 | 1.013 | 1.013 | 4,056,060 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.260 | 1.260 | 1.260 | 1.531 | 1.531 | 1.531 | 2,831,733 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.260 | 1.260 | 1.260 | 1.531 | 1.531 | 1.531 | 2,831,733 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.020 | 1.020 | 1.020 | 4,615,101 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.011 | 1.011 | 1.011 | 4,615,101 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.309 | 1.309 | 1.309 | 1.759 | 1.759 | 1.759 | 3,513,154 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.309 | 1.309 | 1.309 | 1.380 | 1.380 | 1.380 | 3,513,154 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.020 | 1.020 | 1.020 | 4,604,331 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.020 | 1.020 | 1.020 | 4,604,331 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 2.510 | 2.510 | 2.510 | 3,436,075 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.378 | 1.378 | 1.378 | 3,436,075 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | MAGIC | 8 | 1 | 1.421 | 1.421 | 1.421 | 1.033 | 1.033 | 1.033 | 4,718,695 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | MAGIC | 2 | 1 | 1.421 | 1.421 | 1.421 | 1.033 | 1.033 | 1.033 | 4,718,695 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.316 | 1.316 | 1.316 | 1.642 | 1.642 | 1.642 | 4,468,861 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.316 | 1.316 | 1.316 | 1.193 | 1.193 | 1.193 | 4,468,861 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.142 | 1.142 | 1.142 | 1.014 | 1.014 | 1.014 | 4,677,358 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.142 | 1.142 | 1.142 | 1.007 | 1.007 | 1.007 | 4,677,358 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.116 | 1.116 | 1.116 | 1.725 | 1.725 | 1.725 | 3,946,504 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.116 | 1.116 | 1.116 | 1.362 | 1.362 | 1.362 | 3,946,504 |
| 050_efficientnet_b0_classifier_1.mlir | MAGIC | 8 | 1 | 2.028 | 2.028 | 2.028 | 1.247 | 1.247 | 1.247 | 8,954 |
| 050_efficientnet_b0_classifier_1.mlir | MAGIC | 2 | 1 | 2.028 | 2.028 | 2.028 | 1.219 | 1.219 | 1.219 | 8,940 |
| 050_efficientnet_b0_classifier_1.mlir | SIM-DRAM | 8 | 1 | 1.778 | 1.778 | 1.778 | 1.526 | 1.526 | 1.526 | 8,954 |
| 050_efficientnet_b0_classifier_1.mlir | SIM-DRAM | 2 | 1 | 1.778 | 1.778 | 1.778 | 1.526 | 1.526 | 1.526 | 8,940 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | MAGIC | 8 | 1 | 2.028 | 2.028 | 2.028 | 1.362 | 1.362 | 1.362 | 4,962 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | MAGIC | 2 | 1 | 2.028 | 2.028 | 2.028 | 1.335 | 1.335 | 1.335 | 4,946 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | SIM-DRAM | 8 | 1 | 1.778 | 1.778 | 1.778 | 1.840 | 1.840 | 1.840 | 4,962 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | SIM-DRAM | 2 | 1 | 1.778 | 1.778 | 1.778 | 1.840 | 1.840 | 1.840 | 4,946 |

| Model | Substrate | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|
| resnet50 | MAGIC | 1.35 | 0.96 | 1.35 | 0.48 |
| resnet50 | SIM-DRAM | 1.26 | 1.45 | 1.26 | 0.80 |
| efficientnet_b0 | MAGIC | 1.40 | 1.09 | 1.40 | 1.08 |
| efficientnet_b0 | SIM-DRAM | 1.30 | 2.30 | 1.30 | 1.47 |

## Random

| Layer | Substrate | GiB | Seeds | Energy median | Energy worst | Energy best | Latency median | Latency worst | Latency best | Evals (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| layerinfo.resnet50.l26.conv26.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 1.189 | 1.189 | 1.189 | 4,263,124 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.189 | 1.189 | 1.189 | 4,263,124 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 1.731 | 1.731 | 1.731 | 4,015,030 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.205 | 1.205 | 1.205 | 4,015,030 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 2.782 | 2.782 | 2.782 | 4,111,526 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.485 | 1.485 | 1.485 | 4,111,526 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 1.449 | 1.449 | 1.449 | 3,902,917 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.119 | 1.119 | 1.119 | 3,902,917 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.424 | 1.424 | 1.424 | 2.474 | 2.474 | 2.474 | 4,577,544 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.424 | 1.424 | 1.424 | 1.426 | 1.426 | 1.426 | 4,577,544 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 2.053 | 2.053 | 2.053 | 3,420,993 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.351 | 1.351 | 1.351 | 3,420,993 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.424 | 1.424 | 1.424 | 1.615 | 1.615 | 1.615 | 4,534,377 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.424 | 1.424 | 1.424 | 1.173 | 1.173 | 1.173 | 4,534,377 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 2.465 | 2.465 | 2.465 | 3,350,384 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.367 | 1.367 | 1.367 | 3,350,384 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.310 | 1.310 | 1.310 | 2.498 | 2.498 | 2.498 | 4,311,463 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.310 | 1.310 | 1.310 | 1.502 | 1.502 | 1.502 | 4,311,463 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.249 | 1.249 | 1.249 | 2.546 | 2.546 | 2.546 | 3,332,595 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.249 | 1.249 | 1.249 | 2.546 | 2.546 | 2.546 | 3,332,595 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.357 | 1.357 | 1.357 | 3.488 | 3.488 | 3.488 | 3,986,399 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.357 | 1.357 | 1.357 | 1.834 | 1.834 | 1.834 | 3,986,399 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.278 | 1.278 | 1.278 | 1.910 | 1.910 | 1.910 | 2,631,783 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.278 | 1.278 | 1.278 | 1.455 | 1.455 | 1.455 | 2,631,783 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 1.782 | 1.782 | 1.782 | 4,156,756 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.215 | 1.215 | 1.215 | 4,156,756 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 3.167 | 3.167 | 3.167 | 2,817,292 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.723 | 1.723 | 1.723 | 2,817,292 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | MAGIC | 8 | 1 | 1.189 | 1.189 | 1.189 | 1.416 | 1.416 | 1.416 | 4,732,720 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | MAGIC | 2 | 1 | 1.189 | 1.189 | 1.189 | 1.483 | 1.483 | 1.483 | 4,732,720 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | SIM-DRAM | 8 | 1 | 1.142 | 1.142 | 1.142 | 1.236 | 1.236 | 1.236 | 4,549,356 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | SIM-DRAM | 2 | 1 | 1.142 | 1.142 | 1.142 | 1.117 | 1.117 | 1.117 | 4,549,356 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | MAGIC | 8 | 1 | 1.259 | 1.259 | 1.259 | 1.639 | 1.639 | 1.639 | 4,733,198 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | MAGIC | 2 | 1 | 1.259 | 1.259 | 1.259 | 1.430 | 1.430 | 1.430 | 4,733,198 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | SIM-DRAM | 8 | 1 | 1.194 | 1.194 | 1.194 | 1.400 | 1.400 | 1.400 | 4,548,035 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | SIM-DRAM | 2 | 1 | 1.194 | 1.194 | 1.194 | 1.161 | 1.161 | 1.161 | 4,548,035 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 1.199 | 1.199 | 1.199 | 4,601,979 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.052 | 1.052 | 1.052 | 4,601,979 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.731 | 1.731 | 1.731 | 4,482,789 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.205 | 1.205 | 1.205 | 4,482,789 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 1.355 | 1.355 | 1.355 | 4,685,264 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.089 | 1.089 | 1.089 | 4,685,264 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.224 | 1.224 | 1.224 | 4,610,192 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.060 | 1.060 | 1.060 | 4,610,192 |
| 049_efficientnet_b0_features_8_0.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 5.438 | 5.438 | 5.438 | 3,822,715 |
| 049_efficientnet_b0_features_8_0.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 2.238 | 2.238 | 2.238 | 3,822,715 |
| 049_efficientnet_b0_features_8_0.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 2.339 | 2.339 | 2.339 | 2,844,394 |
| 049_efficientnet_b0_features_8_0.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.403 | 1.403 | 1.403 | 2,844,394 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.186 | 1.186 | 1.186 | 2.208 | 2.208 | 2.208 | 4,636,213 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.186 | 1.186 | 1.186 | 1.403 | 1.403 | 1.403 | 4,636,213 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.143 | 1.143 | 1.143 | 1.455 | 1.455 | 1.455 | 4,123,893 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.143 | 1.143 | 1.143 | 1.227 | 1.227 | 1.227 | 4,123,893 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.092 | 1.092 | 1.092 | 1.063 | 1.063 | 1.063 | 4,649,052 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.092 | 1.092 | 1.092 | 1.017 | 1.017 | 1.017 | 4,649,052 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.071 | 1.071 | 1.071 | 1.274 | 1.274 | 1.274 | 4,034,727 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.071 | 1.071 | 1.071 | 1.137 | 1.137 | 1.137 | 4,034,727 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 2.500 | 2.500 | 2.500 | 4,703,396 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.450 | 1.450 | 1.450 | 4,703,396 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 3.165 | 3.165 | 3.165 | 3,692,892 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.722 | 1.722 | 1.722 | 3,692,892 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | MAGIC | 8 | 1 | 1.408 | 1.408 | 1.408 | 1.235 | 1.235 | 1.235 | 4,687,861 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | MAGIC | 2 | 1 | 1.408 | 1.408 | 1.408 | 1.060 | 1.060 | 1.060 | 4,687,861 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | SIM-DRAM | 8 | 1 | 1.309 | 1.309 | 1.309 | 3.577 | 3.577 | 3.577 | 4,518,313 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | SIM-DRAM | 2 | 1 | 1.309 | 1.309 | 1.309 | 1.644 | 1.644 | 1.644 | 4,518,313 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.434 | 1.434 | 1.434 | 3.281 | 3.281 | 3.281 | 4,160,007 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.434 | 1.434 | 1.434 | 1.590 | 1.590 | 1.590 | 4,160,007 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.326 | 1.326 | 1.326 | 3.166 | 3.166 | 3.166 | 2,869,188 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.326 | 1.326 | 1.326 | 1.723 | 1.723 | 1.723 | 2,869,188 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.434 | 1.434 | 1.434 | 3.044 | 3.044 | 3.044 | 4,199,154 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.434 | 1.434 | 1.434 | 1.693 | 1.693 | 1.693 | 4,199,154 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.326 | 1.326 | 1.326 | 3.543 | 3.543 | 3.543 | 2,778,608 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.326 | 1.326 | 1.326 | 1.636 | 1.636 | 1.636 | 2,778,608 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | MAGIC | 8 | 1 | 1.435 | 1.435 | 1.435 | 1.272 | 1.272 | 1.272 | 3,302,798 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | MAGIC | 2 | 1 | 1.435 | 1.435 | 1.435 | 1.538 | 1.538 | 1.538 | 3,302,798 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.450 | 1.450 | 1.450 | 2,934,069 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.121 | 1.121 | 1.121 | 2,934,069 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 1.256 | 1.256 | 1.256 | 3,252,060 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.144 | 1.144 | 1.144 | 3,252,060 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.733 | 1.733 | 1.733 | 2,785,922 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.206 | 1.206 | 1.206 | 2,785,922 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.413 | 1.413 | 1.413 | 1.719 | 1.719 | 1.719 | 4,700,302 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.413 | 1.413 | 1.413 | 1.180 | 1.180 | 1.180 | 4,700,302 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.312 | 1.312 | 1.312 | 3.160 | 3.160 | 3.160 | 3,751,712 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.312 | 1.312 | 1.312 | 1.720 | 1.720 | 1.720 | 3,751,712 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.413 | 1.413 | 1.413 | 1.815 | 1.815 | 1.815 | 4,702,773 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.413 | 1.413 | 1.413 | 1.204 | 1.204 | 1.204 | 4,702,773 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.312 | 1.312 | 1.312 | 2.449 | 2.449 | 2.449 | 3,970,117 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.312 | 1.312 | 1.312 | 1.362 | 1.362 | 1.362 | 3,970,117 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.142 | 1.142 | 1.142 | 1.324 | 1.324 | 1.324 | 4,534,867 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.142 | 1.142 | 1.142 | 1.324 | 1.324 | 1.324 | 4,534,867 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 3,702,970 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 3,702,970 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.207 | 1.207 | 1.207 | 2.984 | 2.984 | 2.984 | 4,641,052 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.207 | 1.207 | 1.207 | 1.662 | 1.662 | 1.662 | 4,641,052 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.152 | 1.152 | 1.152 | 1.757 | 1.757 | 1.757 | 3,691,437 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.152 | 1.152 | 1.152 | 1.379 | 1.379 | 1.379 | 3,691,437 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.388 | 1.388 | 1.388 | 4,681,277 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.107 | 1.107 | 1.107 | 4,681,277 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 4.021 | 4.021 | 4.021 | 3,584,052 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.755 | 1.755 | 1.755 | 3,584,052 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 3.787 | 3.787 | 3.787 | 4,250,309 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.707 | 1.707 | 1.707 | 4,250,309 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 1.366 | 1.366 | 1.366 | 4,015,846 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.103 | 1.103 | 1.103 | 4,015,846 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | MAGIC | 8 | 1 | 1.227 | 1.227 | 1.227 | 1.437 | 1.437 | 1.437 | 4,626,082 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | MAGIC | 2 | 1 | 1.227 | 1.227 | 1.227 | 1.517 | 1.517 | 1.517 | 4,626,082 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | SIM-DRAM | 8 | 1 | 1.170 | 1.170 | 1.170 | 1.400 | 1.400 | 1.400 | 4,323,806 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | SIM-DRAM | 2 | 1 | 1.170 | 1.170 | 1.170 | 1.161 | 1.161 | 1.161 | 4,323,806 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | MAGIC | 8 | 1 | 1.262 | 1.262 | 1.262 | 1.435 | 1.435 | 1.435 | 4,625,380 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | MAGIC | 2 | 1 | 1.262 | 1.262 | 1.262 | 1.515 | 1.515 | 1.515 | 4,625,380 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | SIM-DRAM | 8 | 1 | 1.196 | 1.196 | 1.196 | 1.400 | 1.400 | 1.400 | 4,326,931 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | SIM-DRAM | 2 | 1 | 1.196 | 1.196 | 1.196 | 1.161 | 1.161 | 1.161 | 4,326,931 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.886 | 1.886 | 1.886 | 4,555,359 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.238 | 1.238 | 1.238 | 4,555,359 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 1.449 | 1.449 | 1.449 | 4,453,998 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.119 | 1.119 | 1.119 | 4,453,998 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.694 | 1.694 | 1.694 | 4,695,380 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.174 | 1.174 | 1.174 | 4,695,380 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.731 | 1.731 | 1.731 | 4,607,934 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.205 | 1.205 | 1.205 | 4,607,934 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | MAGIC | 8 | 1 | 1.092 | 1.092 | 1.092 | 1.627 | 1.627 | 1.627 | 4,644,552 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | MAGIC | 2 | 1 | 1.092 | 1.092 | 1.092 | 1.313 | 1.313 | 1.313 | 4,644,552 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.071 | 1.071 | 1.071 | 1.244 | 1.244 | 1.244 | 4,032,854 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.071 | 1.071 | 1.071 | 1.122 | 1.122 | 1.122 | 4,032,854 |
| 001_efficientnet_b0_features_0_0.mlir | MAGIC | 8 | 1 | 1.201 | 1.201 | 1.201 | 1.311 | 1.311 | 1.311 | 4,715,974 |
| 001_efficientnet_b0_features_0_0.mlir | MAGIC | 2 | 1 | 1.201 | 1.201 | 1.201 | 1.084 | 1.084 | 1.084 | 4,715,974 |
| 001_efficientnet_b0_features_0_0.mlir | SIM-DRAM | 8 | 1 | 1.153 | 1.153 | 1.153 | 2.452 | 2.452 | 2.452 | 4,084,406 |
| 001_efficientnet_b0_features_0_0.mlir | SIM-DRAM | 2 | 1 | 1.153 | 1.153 | 1.153 | 1.363 | 1.363 | 1.363 | 4,084,406 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.435 | 1.435 | 1.435 | 3.517 | 3.517 | 3.517 | 4,053,131 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.435 | 1.435 | 1.435 | 1.656 | 1.656 | 1.656 | 4,053,131 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 2.207 | 2.207 | 2.207 | 2,800,206 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.403 | 1.403 | 1.403 | 2,800,206 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.418 | 1.418 | 1.418 | 5.574 | 5.574 | 5.574 | 4,675,552 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.418 | 1.418 | 1.418 | 2.525 | 2.525 | 2.525 | 4,675,552 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.315 | 1.315 | 1.315 | 1.910 | 1.910 | 1.910 | 4,022,155 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.315 | 1.315 | 1.315 | 1.303 | 1.303 | 1.303 | 4,022,155 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.418 | 1.418 | 1.418 | 1.427 | 1.427 | 1.427 | 4,669,056 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.418 | 1.418 | 1.418 | 1.119 | 1.119 | 1.119 | 4,669,056 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.315 | 1.315 | 1.315 | 4.019 | 4.019 | 4.019 | 3,570,637 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.315 | 1.315 | 1.315 | 1.755 | 1.755 | 1.755 | 3,570,637 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.088 | 1.088 | 1.088 | 2.234 | 2.234 | 2.234 | 4,554,996 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.088 | 1.088 | 1.088 | 2.234 | 2.234 | 2.234 | 4,554,996 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.069 | 1.069 | 1.069 | 2.112 | 2.112 | 2.112 | 3,736,479 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.069 | 1.069 | 1.069 | 2.112 | 2.112 | 2.112 | 3,736,479 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.208 | 1.208 | 1.208 | 1.356 | 1.356 | 1.356 | 4,487,187 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.208 | 1.208 | 1.208 | 1.090 | 1.090 | 1.090 | 4,487,187 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.153 | 1.153 | 1.153 | 1.380 | 1.380 | 1.380 | 3,550,136 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.153 | 1.153 | 1.153 | 1.380 | 1.380 | 1.380 | 3,550,136 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 2.167 | 2.167 | 2.167 | 4,618,887 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.308 | 1.308 | 1.308 | 4,618,887 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 2.511 | 2.511 | 2.511 | 3,497,748 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.378 | 1.378 | 1.378 | 3,497,748 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 2.791 | 2.791 | 2.791 | 4,116,697 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.487 | 1.487 | 1.487 | 4,116,697 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 1.225 | 1.225 | 1.225 | 3,910,357 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.060 | 1.060 | 1.060 | 3,910,357 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | MAGIC | 8 | 1 | 1.424 | 1.424 | 1.424 | 2.397 | 2.397 | 2.397 | 4,604,838 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | MAGIC | 2 | 1 | 1.424 | 1.424 | 1.424 | 1.394 | 1.394 | 1.394 | 4,604,838 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 1.366 | 1.366 | 1.366 | 4,480,858 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.102 | 1.102 | 1.102 | 4,480,858 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 1.409 | 1.409 | 1.409 | 4,558,676 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.105 | 1.105 | 1.105 | 4,558,676 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.449 | 1.449 | 1.449 | 4,445,495 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.119 | 1.119 | 1.119 | 4,445,495 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | MAGIC | 8 | 1 | 1.435 | 1.435 | 1.435 | 1.255 | 1.255 | 1.255 | 3,259,808 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | MAGIC | 2 | 1 | 1.435 | 1.435 | 1.435 | 1.404 | 1.404 | 1.404 | 3,259,808 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.733 | 1.733 | 1.733 | 2,814,310 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.206 | 1.206 | 1.206 | 2,814,310 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 2.195 | 2.195 | 2.195 | 4,341,573 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.350 | 1.350 | 1.350 | 4,341,573 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.469 | 1.469 | 1.469 | 3,797,561 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.119 | 1.119 | 1.119 | 3,797,561 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 2.193 | 2.193 | 2.193 | 4,343,801 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.349 | 1.349 | 1.349 | 4,343,801 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.469 | 1.469 | 1.469 | 3,803,479 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.119 | 1.119 | 1.119 | 3,803,479 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | MAGIC | 8 | 1 | 1.391 | 1.391 | 1.391 | 1.056 | 1.056 | 1.056 | 4,743,578 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | MAGIC | 2 | 1 | 1.391 | 1.391 | 1.391 | 1.049 | 1.049 | 1.049 | 4,743,578 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | SIM-DRAM | 8 | 1 | 1.299 | 1.299 | 1.299 | 1.328 | 1.328 | 1.328 | 4,343,421 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | SIM-DRAM | 2 | 1 | 1.299 | 1.299 | 1.299 | 1.082 | 1.082 | 1.082 | 4,343,421 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | MAGIC | 8 | 1 | 1.420 | 1.420 | 1.420 | 1.673 | 1.673 | 1.673 | 4,687,317 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | MAGIC | 2 | 1 | 1.420 | 1.420 | 1.420 | 1.169 | 1.169 | 1.169 | 4,687,317 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | SIM-DRAM | 8 | 1 | 1.316 | 1.316 | 1.316 | 1.730 | 1.730 | 1.730 | 4,605,698 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | SIM-DRAM | 2 | 1 | 1.316 | 1.316 | 1.316 | 1.205 | 1.205 | 1.205 | 4,605,698 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | MAGIC | 8 | 1 | 1.420 | 1.420 | 1.420 | 3.485 | 3.485 | 3.485 | 4,698,209 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | MAGIC | 2 | 1 | 1.420 | 1.420 | 1.420 | 1.710 | 1.710 | 1.710 | 4,698,209 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | SIM-DRAM | 8 | 1 | 1.316 | 1.316 | 1.316 | 3.556 | 3.556 | 3.556 | 4,568,381 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | SIM-DRAM | 2 | 1 | 1.316 | 1.316 | 1.316 | 1.730 | 1.730 | 1.730 | 4,568,381 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | MAGIC | 8 | 1 | 1.188 | 1.188 | 1.188 | 1.429 | 1.429 | 1.429 | 4,790,077 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | MAGIC | 2 | 1 | 1.188 | 1.188 | 1.188 | 1.394 | 1.394 | 1.394 | 4,790,077 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | SIM-DRAM | 8 | 1 | 1.141 | 1.141 | 1.141 | 1.236 | 1.236 | 1.236 | 4,646,260 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | SIM-DRAM | 2 | 1 | 1.141 | 1.141 | 1.141 | 1.117 | 1.117 | 1.117 | 4,646,260 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.208 | 1.208 | 1.208 | 1.290 | 1.290 | 1.290 | 4,451,877 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.208 | 1.208 | 1.208 | 1.087 | 1.087 | 1.087 | 4,451,877 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.153 | 1.153 | 1.153 | 1.531 | 1.531 | 1.531 | 3,679,493 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.153 | 1.153 | 1.153 | 1.265 | 1.265 | 1.265 | 3,679,493 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 2.113 | 2.113 | 2.113 | 4,542,902 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.299 | 1.299 | 1.299 | 4,542,902 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 2.466 | 2.466 | 2.466 | 3,427,223 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.367 | 1.367 | 1.367 | 3,427,223 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.334 | 1.334 | 1.334 | 1.494 | 1.494 | 1.494 | 4,056,060 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.334 | 1.334 | 1.334 | 1.138 | 1.138 | 1.138 | 4,056,060 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.260 | 1.260 | 1.260 | 1.531 | 1.531 | 1.531 | 2,831,733 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.260 | 1.260 | 1.260 | 1.531 | 1.531 | 1.531 | 2,831,733 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.266 | 1.266 | 1.266 | 4,615,101 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.071 | 1.071 | 1.071 | 4,615,101 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.309 | 1.309 | 1.309 | 1.759 | 1.759 | 1.759 | 3,513,154 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.309 | 1.309 | 1.309 | 1.380 | 1.380 | 1.380 | 3,513,154 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 2.730 | 2.730 | 2.730 | 4,604,331 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.695 | 1.695 | 1.695 | 4,604,331 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 4.020 | 4.020 | 4.020 | 3,436,075 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.755 | 1.755 | 1.755 | 3,436,075 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | MAGIC | 8 | 1 | 1.421 | 1.421 | 1.421 | 1.151 | 1.151 | 1.151 | 4,718,695 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | MAGIC | 2 | 1 | 1.421 | 1.421 | 1.421 | 1.038 | 1.038 | 1.038 | 4,718,695 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.316 | 1.316 | 1.316 | 1.642 | 1.642 | 1.642 | 4,468,861 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.316 | 1.316 | 1.316 | 1.193 | 1.193 | 1.193 | 4,468,861 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.142 | 1.142 | 1.142 | 1.374 | 1.374 | 1.374 | 4,677,358 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.142 | 1.142 | 1.142 | 1.094 | 1.094 | 1.094 | 4,677,358 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.116 | 1.116 | 1.116 | 1.725 | 1.725 | 1.725 | 3,946,504 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.116 | 1.116 | 1.116 | 1.362 | 1.362 | 1.362 | 3,946,504 |
| 050_efficientnet_b0_classifier_1.mlir | MAGIC | 8 | 1 | 2.028 | 2.028 | 2.028 | 2.702 | 2.702 | 2.702 | 13,439 |
| 050_efficientnet_b0_classifier_1.mlir | MAGIC | 2 | 1 | 2.028 | 2.028 | 2.028 | 1.956 | 1.956 | 1.956 | 13,439 |
| 050_efficientnet_b0_classifier_1.mlir | SIM-DRAM | 8 | 1 | 1.778 | 1.778 | 1.778 | 1.526 | 1.526 | 1.526 | 13,439 |
| 050_efficientnet_b0_classifier_1.mlir | SIM-DRAM | 2 | 1 | 1.778 | 1.778 | 1.778 | 1.526 | 1.526 | 1.526 | 13,439 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | MAGIC | 8 | 1 | 2.028 | 2.028 | 2.028 | 3.639 | 3.639 | 3.639 | 7,786 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | MAGIC | 2 | 1 | 2.028 | 2.028 | 2.028 | 1.904 | 1.904 | 1.904 | 7,786 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | SIM-DRAM | 8 | 1 | 1.778 | 1.778 | 1.778 | 1.840 | 1.840 | 1.840 | 7,786 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | SIM-DRAM | 2 | 1 | 1.778 | 1.778 | 1.778 | 1.840 | 1.840 | 1.840 | 7,786 |

| Model | Substrate | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|
| resnet50 | MAGIC | 1.35 | 1.43 | 1.35 | 0.55 |
| resnet50 | SIM-DRAM | 1.26 | 1.48 | 1.26 | 0.81 |
| efficientnet_b0 | MAGIC | 1.40 | 2.25 | 1.40 | 1.42 |
| efficientnet_b0 | SIM-DRAM | 1.30 | 2.52 | 1.30 | 1.53 |

## Timeloop mapper

| Layer | Substrate | GiB | Seeds | Energy median | Energy worst | Energy best | Latency median | Latency worst | Latency best | Evals (median) |
|---|---|---|---|---|---|---|---|---|---|---|
| layerinfo.resnet50.l26.conv26.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 1.713 | 1.713 | 1.713 | 667,983 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.189 | 1.189 | 1.189 | 668,023 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 1.731 | 1.731 | 1.731 | 668,024 |
| layerinfo.resnet50.l26.conv26.linalg.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.205 | 1.205 | 1.205 | 668,023 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 1.734 | 1.734 | 1.734 | 816,287 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.196 | 1.196 | 1.196 | 816,296 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 1.449 | 1.449 | 1.449 | 816,630 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.119 | 1.119 | 1.119 | 816,665 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.424 | 1.424 | 1.424 | 1.061 | 1.061 | 1.061 | 1,912,513 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.424 | 1.424 | 1.424 | 1.740 | 1.740 | 1.740 | 1,912,827 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 2.053 | 2.053 | 2.053 | 1,913,026 |
| 027_efficientnet_b0_features_5_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.351 | 1.351 | 1.351 | 1,913,059 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.424 | 1.424 | 1.424 | 1.615 | 1.615 | 1.615 | 1,912,507 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.424 | 1.424 | 1.424 | 1.173 | 1.173 | 1.173 | 1,912,639 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 2.465 | 2.465 | 2.465 | 1,912,702 |
| 030_efficientnet_b0_features_5_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.367 | 1.367 | 1.367 | 1,912,700 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.310 | 1.310 | 1.310 | 1.502 | 1.502 | 1.502 | 17,493 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.310 | 1.310 | 1.310 | 1.140 | 1.140 | 1.140 | 17,493 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.249 | 1.249 | 1.249 | 2.546 | 2.546 | 2.546 | 17,493 |
| 047_efficientnet_b0_features_7_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.249 | 1.249 | 1.249 | 2.546 | 2.546 | 2.546 | 17,493 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.357 | 1.357 | 1.357 | 1.503 | 1.503 | 1.503 | 17,493 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.357 | 1.357 | 1.357 | 1.145 | 1.145 | 1.145 | 17,493 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.278 | 1.278 | 1.278 | 1.910 | 1.910 | 1.910 | 17,496 |
| 038_efficientnet_b0_features_6_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.278 | 1.278 | 1.278 | 1.455 | 1.455 | 1.455 | 17,496 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 1.350 | 1.350 | 1.350 | 163,283 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.108 | 1.108 | 1.108 | 163,283 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 3.167 | 3.167 | 3.167 | 163,290 |
| 037_efficientnet_b0_features_6_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.723 | 1.723 | 1.723 | 163,294 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | MAGIC | 8 | 1 | 1.189 | 1.189 | 1.189 | 1.900 | 1.900 | 1.900 | 4,732,720 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | MAGIC | 2 | 1 | 1.189 | 1.189 | 1.189 | 1.504 | 1.504 | 1.504 | 4,732,720 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | SIM-DRAM | 8 | 1 | 1.142 | 1.142 | 1.142 | 1.236 | 1.236 | 1.236 | 4,549,356 |
| layerinfo.resnet50.l16.conv16.linalg.mlir | SIM-DRAM | 2 | 1 | 1.142 | 1.142 | 1.142 | 1.117 | 1.117 | 1.117 | 4,549,356 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | MAGIC | 8 | 1 | 1.259 | 1.259 | 1.259 | 1.918 | 1.918 | 1.918 | 4,733,198 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | MAGIC | 2 | 1 | 1.259 | 1.259 | 1.259 | 1.499 | 1.499 | 1.499 | 4,733,198 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | SIM-DRAM | 8 | 1 | 1.194 | 1.194 | 1.194 | 1.400 | 1.400 | 1.400 | 4,548,035 |
| layerinfo.resnet50.l12.conv12.linalg.mlir | SIM-DRAM | 2 | 1 | 1.194 | 1.194 | 1.194 | 1.161 | 1.161 | 1.161 | 4,548,035 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 1.199 | 1.199 | 1.199 | 3,986,591 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.052 | 1.052 | 1.052 | 3,992,308 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.731 | 1.731 | 1.731 | 3,985,835 |
| layerinfo.resnet50.l15.conv15.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.205 | 1.205 | 1.205 | 3,998,315 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 2.743 | 2.743 | 2.743 | 4,685,264 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.463 | 1.463 | 1.463 | 4,685,264 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.449 | 1.449 | 1.449 | 4,610,192 |
| layerinfo.resnet50.l11.conv11.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.119 | 1.119 | 1.119 | 4,610,192 |
| 049_efficientnet_b0_features_8_0.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 1.698 | 1.698 | 1.698 | 102,055 |
| 049_efficientnet_b0_features_8_0.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.209 | 1.209 | 1.209 | 102,055 |
| 049_efficientnet_b0_features_8_0.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 2.339 | 2.339 | 2.339 | 102,055 |
| 049_efficientnet_b0_features_8_0.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.403 | 1.403 | 1.403 | 102,055 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.186 | 1.186 | 1.186 | 1.242 | 1.242 | 1.242 | 1,627,095 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.186 | 1.186 | 1.186 | 1.068 | 1.068 | 1.068 | 1,627,095 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.143 | 1.143 | 1.143 | 1.455 | 1.455 | 1.455 | 1,630,497 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.143 | 1.143 | 1.143 | 1.227 | 1.227 | 1.227 | 1,630,497 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.092 | 1.092 | 1.092 | 1.230 | 1.230 | 1.230 | 4,649,052 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.092 | 1.092 | 1.092 | 1.058 | 1.058 | 1.058 | 4,649,052 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.071 | 1.071 | 1.071 | 1.274 | 1.274 | 1.274 | 4,034,727 |
| 008_efficientnet_b0_features_2_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.071 | 1.071 | 1.071 | 1.137 | 1.137 | 1.137 | 4,034,727 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 1.161 | 1.161 | 1.161 | 4,703,396 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.041 | 1.041 | 1.041 | 4,703,396 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 2.082 | 2.082 | 2.082 | 3,692,892 |
| 007_efficientnet_b0_features_2_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.361 | 1.361 | 1.361 | 3,692,892 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | MAGIC | 8 | 1 | 1.408 | 1.408 | 1.408 | 1.419 | 1.419 | 1.419 | 4,687,861 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | MAGIC | 2 | 1 | 1.408 | 1.408 | 1.408 | 1.117 | 1.117 | 1.117 | 4,687,861 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | SIM-DRAM | 8 | 1 | 1.309 | 1.309 | 1.309 | 3.577 | 3.577 | 3.577 | 4,518,313 |
| 003_efficientnet_b0_features_1_0_block_2_0.mlir | SIM-DRAM | 2 | 1 | 1.309 | 1.309 | 1.309 | 1.644 | 1.644 | 1.644 | 4,518,313 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.434 | 1.434 | 1.434 | 5.535 | 5.535 | 5.535 | 163,261 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.434 | 1.434 | 1.434 | 2.153 | 2.153 | 2.153 | 163,290 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.326 | 1.326 | 1.326 | 3.166 | 3.166 | 3.166 | 163,293 |
| 039_efficientnet_b0_features_6_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.326 | 1.326 | 1.326 | 1.723 | 1.723 | 1.723 | 163,293 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.434 | 1.434 | 1.434 | 1.886 | 1.886 | 1.886 | 142,870 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.434 | 1.434 | 1.434 | 1.235 | 1.235 | 1.235 | 142,866 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.326 | 1.326 | 1.326 | 3.543 | 3.543 | 3.543 | 142,882 |
| 036_efficientnet_b0_features_6_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.326 | 1.326 | 1.326 | 1.636 | 1.636 | 1.636 | 142,882 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | MAGIC | 8 | 1 | 1.435 | 1.435 | 1.435 | 2.843 | 2.843 | 2.843 | 46,332 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | MAGIC | 2 | 1 | 1.435 | 1.435 | 1.435 | 1.538 | 1.538 | 1.538 | 46,332 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.450 | 1.450 | 1.450 | 46,332 |
| layerinfo.resnet50.l46.conv46.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.121 | 1.121 | 1.121 | 46,332 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 1.256 | 1.256 | 1.256 | 38,610 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.231 | 1.231 | 1.231 | 38,610 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.733 | 1.733 | 1.733 | 38,610 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.206 | 1.206 | 1.206 | 38,610 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.413 | 1.413 | 1.413 | 1.154 | 1.154 | 1.154 | 4,700,302 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.413 | 1.413 | 1.413 | 1.039 | 1.039 | 1.039 | 4,700,302 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.312 | 1.312 | 1.312 | 2.080 | 2.080 | 2.080 | 3,751,712 |
| 009_efficientnet_b0_features_2_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.312 | 1.312 | 1.312 | 1.360 | 1.360 | 1.360 | 3,751,712 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.413 | 1.413 | 1.413 | 2.629 | 2.629 | 2.629 | 4,702,773 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.413 | 1.413 | 1.413 | 1.543 | 1.543 | 1.543 | 4,702,773 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.312 | 1.312 | 1.312 | 2.449 | 2.449 | 2.449 | 3,970,117 |
| 006_efficientnet_b0_features_2_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.312 | 1.312 | 1.312 | 1.362 | 1.362 | 1.362 | 3,970,117 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.142 | 1.142 | 1.142 | 1.324 | 1.324 | 1.324 | 272,994 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.142 | 1.142 | 1.142 | 1.162 | 1.162 | 1.162 | 272,994 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 273,016 |
| 017_efficientnet_b0_features_4_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 1.115 | 273,016 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.207 | 1.207 | 1.207 | 1.992 | 1.992 | 1.992 | 2,446,776 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.207 | 1.207 | 1.207 | 1.331 | 1.331 | 1.331 | 2,448,243 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.152 | 1.152 | 1.152 | 1.757 | 1.757 | 1.757 | 2,446,776 |
| 014_efficientnet_b0_features_3_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.152 | 1.152 | 1.152 | 1.379 | 1.379 | 1.379 | 2,446,774 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 2.741 | 2.741 | 2.741 | 4,681,277 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.697 | 1.697 | 1.697 | 4,681,277 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 2.511 | 2.511 | 2.511 | 3,584,052 |
| 013_efficientnet_b0_features_3_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.378 | 1.378 | 1.378 | 3,584,052 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 1.361 | 1.361 | 1.361 | 667,761 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.101 | 1.101 | 1.101 | 667,757 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | SIM-DRAM | 8 | 1 | 1.319 | 1.319 | 1.319 | 1.366 | 1.366 | 1.366 | 667,761 |
| layerinfo.resnet50.l28.conv28.linalg.mlir | SIM-DRAM | 2 | 1 | 1.319 | 1.319 | 1.319 | 1.103 | 1.103 | 1.103 | 667,757 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | MAGIC | 8 | 1 | 1.227 | 1.227 | 1.227 | 1.497 | 1.497 | 1.497 | 4,098,453 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | MAGIC | 2 | 1 | 1.227 | 1.227 | 1.227 | 1.658 | 1.658 | 1.658 | 4,087,881 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | SIM-DRAM | 8 | 1 | 1.170 | 1.170 | 1.170 | 1.400 | 1.400 | 1.400 | 4,098,453 |
| layerinfo.resnet50.l29.conv29.linalg.mlir | SIM-DRAM | 2 | 1 | 1.170 | 1.170 | 1.170 | 1.161 | 1.161 | 1.161 | 4,087,881 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | MAGIC | 8 | 1 | 1.262 | 1.262 | 1.262 | 1.495 | 1.495 | 1.495 | 4,098,722 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | MAGIC | 2 | 1 | 1.262 | 1.262 | 1.262 | 1.655 | 1.655 | 1.655 | 4,087,877 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | SIM-DRAM | 8 | 1 | 1.196 | 1.196 | 1.196 | 1.400 | 1.400 | 1.400 | 4,098,451 |
| layerinfo.resnet50.l25.conv25.linalg.mlir | SIM-DRAM | 2 | 1 | 1.196 | 1.196 | 1.196 | 1.161 | 1.161 | 1.161 | 4,087,877 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.209 | 1.209 | 1.209 | 4,555,359 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.055 | 1.055 | 1.055 | 4,555,359 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 1.449 | 1.449 | 1.449 | 4,453,998 |
| layerinfo.resnet50.l24.conv24.linalg.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.119 | 1.119 | 1.119 | 4,453,998 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 1.199 | 1.199 | 1.199 | 4,695,380 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.050 | 1.050 | 1.050 | 4,695,380 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.366 | 1.366 | 1.366 | 4,607,934 |
| layerinfo.resnet50.l3.conv3.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.102 | 1.102 | 1.102 | 4,607,934 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | MAGIC | 8 | 1 | 1.092 | 1.092 | 1.092 | 1.627 | 1.627 | 1.627 | 4,644,552 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | MAGIC | 2 | 1 | 1.092 | 1.092 | 1.092 | 1.313 | 1.313 | 1.313 | 4,644,552 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.071 | 1.071 | 1.071 | 1.244 | 1.244 | 1.244 | 4,032,854 |
| 002_efficientnet_b0_features_1_0_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.071 | 1.071 | 1.071 | 1.122 | 1.122 | 1.122 | 4,032,854 |
| 001_efficientnet_b0_features_0_0.mlir | MAGIC | 8 | 1 | 1.201 | 1.201 | 1.201 | 4.110 | 4.110 | 4.110 | 4,715,974 |
| 001_efficientnet_b0_features_0_0.mlir | MAGIC | 2 | 1 | 1.201 | 1.201 | 1.201 | 1.778 | 1.778 | 1.778 | 4,715,974 |
| 001_efficientnet_b0_features_0_0.mlir | SIM-DRAM | 8 | 1 | 1.153 | 1.153 | 1.153 | 2.452 | 2.452 | 2.452 | 4,084,406 |
| 001_efficientnet_b0_features_0_0.mlir | SIM-DRAM | 2 | 1 | 1.153 | 1.153 | 1.153 | 1.363 | 1.363 | 1.363 | 4,084,406 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.435 | 1.435 | 1.435 | 4.138 | 4.138 | 4.138 | 163,290 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.435 | 1.435 | 1.435 | 1.922 | 1.922 | 1.922 | 163,290 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 2.207 | 2.207 | 2.207 | 163,290 |
| 048_efficientnet_b0_features_7_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.403 | 1.403 | 1.403 | 163,293 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.418 | 1.418 | 1.418 | 1.458 | 1.458 | 1.458 | 4,675,552 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.418 | 1.418 | 1.418 | 1.115 | 1.115 | 1.115 | 4,675,552 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.315 | 1.315 | 1.315 | 1.910 | 1.910 | 1.910 | 4,022,155 |
| 012_efficientnet_b0_features_3_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.315 | 1.315 | 1.315 | 1.303 | 1.303 | 1.303 | 4,022,155 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.418 | 1.418 | 1.418 | 4.411 | 4.411 | 4.411 | 4,669,056 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.418 | 1.418 | 1.418 | 1.854 | 1.854 | 1.854 | 4,669,056 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.315 | 1.315 | 1.315 | 4.019 | 4.019 | 4.019 | 3,570,637 |
| 015_efficientnet_b0_features_3_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.315 | 1.315 | 1.315 | 1.755 | 1.755 | 1.755 | 3,570,637 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.088 | 1.088 | 1.088 | 2.234 | 2.234 | 2.234 | 382,381 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.088 | 1.088 | 1.088 | 1.995 | 1.995 | 1.995 | 382,381 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.069 | 1.069 | 1.069 | 2.112 | 2.112 | 2.112 | 382,393 |
| 020_efficientnet_b0_features_4_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.069 | 1.069 | 1.069 | 2.112 | 2.112 | 2.112 | 382,393 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.208 | 1.208 | 1.208 | 1.533 | 1.533 | 1.533 | 382,475 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.208 | 1.208 | 1.208 | 1.214 | 1.214 | 1.214 | 382,474 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.153 | 1.153 | 1.153 | 1.380 | 1.380 | 1.380 | 382,612 |
| 026_efficientnet_b0_features_5_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.153 | 1.153 | 1.153 | 1.380 | 1.380 | 1.380 | 382,612 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 2.167 | 2.167 | 2.167 | 1,911,576 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.308 | 1.308 | 1.308 | 1,912,276 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 4.022 | 4.022 | 4.022 | 1,912,546 |
| 019_efficientnet_b0_features_4_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.756 | 1.756 | 1.756 | 1,912,739 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 2.791 | 2.791 | 2.791 | 816,444 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.487 | 1.487 | 1.487 | 816,505 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 1.225 | 1.225 | 1.225 | 816,521 |
| layerinfo.resnet50.l43.conv43.linalg.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.060 | 1.060 | 1.060 | 816,553 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | MAGIC | 8 | 1 | 1.424 | 1.424 | 1.424 | 1.402 | 1.402 | 1.402 | 3,985,559 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | MAGIC | 2 | 1 | 1.424 | 1.424 | 1.424 | 1.103 | 1.103 | 1.103 | 3,985,526 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 1.366 | 1.366 | 1.366 | 3,991,048 |
| layerinfo.resnet50.l13.conv13.linalg.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.102 | 1.102 | 1.102 | 3,996,747 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | MAGIC | 8 | 1 | 1.422 | 1.422 | 1.422 | 1.876 | 1.876 | 1.876 | 4,558,676 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | MAGIC | 2 | 1 | 1.422 | 1.422 | 1.422 | 1.235 | 1.235 | 1.235 | 4,558,676 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | SIM-DRAM | 8 | 1 | 1.317 | 1.317 | 1.317 | 1.449 | 1.449 | 1.449 | 4,445,495 |
| layerinfo.resnet50.l14.conv14.linalg.mlir | SIM-DRAM | 2 | 1 | 1.317 | 1.317 | 1.317 | 1.119 | 1.119 | 1.119 | 4,445,495 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | MAGIC | 8 | 1 | 1.435 | 1.435 | 1.435 | 3.495 | 3.495 | 3.495 | 38,610 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | MAGIC | 2 | 1 | 1.435 | 1.435 | 1.435 | 1.666 | 1.666 | 1.666 | 38,610 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.733 | 1.733 | 1.733 | 38,610 |
| layerinfo.resnet50.l47.conv47.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.206 | 1.206 | 1.206 | 38,610 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 2.314 | 2.314 | 2.314 | 245,022 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.388 | 1.388 | 1.388 | 244,942 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.469 | 1.469 | 1.469 | 244,914 |
| layerinfo.resnet50.l48.conv48.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.119 | 1.119 | 1.119 | 244,942 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | MAGIC | 8 | 1 | 1.436 | 1.436 | 1.436 | 2.311 | 2.311 | 2.311 | 245,022 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | MAGIC | 2 | 1 | 1.436 | 1.436 | 1.436 | 1.387 | 1.387 | 1.387 | 244,942 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | SIM-DRAM | 8 | 1 | 1.327 | 1.327 | 1.327 | 1.469 | 1.469 | 1.469 | 244,914 |
| layerinfo.resnet50.l44.conv44.linalg.mlir | SIM-DRAM | 2 | 1 | 1.327 | 1.327 | 1.327 | 1.119 | 1.119 | 1.119 | 244,942 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | MAGIC | 8 | 1 | 1.391 | 1.391 | 1.391 | 1.112 | 1.112 | 1.112 | 4,743,578 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | MAGIC | 2 | 1 | 1.391 | 1.391 | 1.391 | 1.056 | 1.056 | 1.056 | 4,743,578 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | SIM-DRAM | 8 | 1 | 1.299 | 1.299 | 1.299 | 1.328 | 1.328 | 1.328 | 4,343,421 |
| layerinfo.resnet50.l0.conv0.linalg.mlir | SIM-DRAM | 2 | 1 | 1.299 | 1.299 | 1.299 | 1.082 | 1.082 | 1.082 | 4,343,421 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | MAGIC | 8 | 1 | 1.420 | 1.420 | 1.420 | 1.377 | 1.377 | 1.377 | 4,687,317 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | MAGIC | 2 | 1 | 1.420 | 1.420 | 1.420 | 1.097 | 1.097 | 1.097 | 4,687,317 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | SIM-DRAM | 8 | 1 | 1.316 | 1.316 | 1.316 | 1.730 | 1.730 | 1.730 | 4,605,698 |
| layerinfo.resnet50.l5.conv5.linalg.mlir | SIM-DRAM | 2 | 1 | 1.316 | 1.316 | 1.316 | 1.205 | 1.205 | 1.205 | 4,605,698 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | MAGIC | 8 | 1 | 1.420 | 1.420 | 1.420 | 1.355 | 1.355 | 1.355 | 4,698,209 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | MAGIC | 2 | 1 | 1.420 | 1.420 | 1.420 | 1.089 | 1.089 | 1.089 | 4,698,209 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | SIM-DRAM | 8 | 1 | 1.316 | 1.316 | 1.316 | 3.556 | 3.556 | 3.556 | 4,568,381 |
| layerinfo.resnet50.l1.conv1.linalg.mlir | SIM-DRAM | 2 | 1 | 1.316 | 1.316 | 1.316 | 1.730 | 1.730 | 1.730 | 4,568,381 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | MAGIC | 8 | 1 | 1.188 | 1.188 | 1.188 | 1.669 | 1.669 | 1.669 | 4,790,077 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | MAGIC | 2 | 1 | 1.188 | 1.188 | 1.188 | 1.438 | 1.438 | 1.438 | 4,790,077 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | SIM-DRAM | 8 | 1 | 1.141 | 1.141 | 1.141 | 1.236 | 1.236 | 1.236 | 4,646,260 |
| layerinfo.resnet50.l2.conv2.linalg.mlir | SIM-DRAM | 2 | 1 | 1.141 | 1.141 | 1.141 | 1.117 | 1.117 | 1.117 | 4,646,260 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | MAGIC | 8 | 1 | 1.208 | 1.208 | 1.208 | 1.723 | 1.723 | 1.723 | 382,476 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | MAGIC | 2 | 1 | 1.208 | 1.208 | 1.208 | 1.242 | 1.242 | 1.242 | 382,475 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.153 | 1.153 | 1.153 | 1.531 | 1.531 | 1.531 | 382,612 |
| 029_efficientnet_b0_features_5_1_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.153 | 1.153 | 1.153 | 1.265 | 1.265 | 1.265 | 382,612 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | MAGIC | 8 | 1 | 1.426 | 1.426 | 1.426 | 2.113 | 2.113 | 2.113 | 1,912,584 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | MAGIC | 2 | 1 | 1.426 | 1.426 | 1.426 | 1.299 | 1.299 | 1.299 | 1,912,737 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.320 | 1.320 | 1.320 | 2.466 | 2.466 | 2.466 | 1,912,828 |
| 028_efficientnet_b0_features_5_1_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.320 | 1.320 | 1.320 | 1.367 | 1.367 | 1.367 | 1,912,272 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.334 | 1.334 | 1.334 | 2.474 | 2.474 | 2.474 | 15,309 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.334 | 1.334 | 1.334 | 2.474 | 2.474 | 2.474 | 15,309 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.260 | 1.260 | 1.260 | 1.531 | 1.531 | 1.531 | 15,309 |
| 035_efficientnet_b0_features_6_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.260 | 1.260 | 1.260 | 1.531 | 1.531 | 1.531 | 15,309 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 2.980 | 2.980 | 2.980 | 1,365,868 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.662 | 1.662 | 1.662 | 1,365,616 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.309 | 1.309 | 1.309 | 2.519 | 2.519 | 2.519 | 1,366,218 |
| 018_efficientnet_b0_features_4_0_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.309 | 1.309 | 1.309 | 1.759 | 1.759 | 1.759 | 1,366,217 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | MAGIC | 8 | 1 | 1.423 | 1.423 | 1.423 | 2.730 | 2.730 | 2.730 | 1,912,513 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | MAGIC | 2 | 1 | 1.423 | 1.423 | 1.423 | 1.580 | 1.580 | 1.580 | 1,912,643 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | SIM-DRAM | 8 | 1 | 1.318 | 1.318 | 1.318 | 4.020 | 4.020 | 4.020 | 1,913,055 |
| 021_efficientnet_b0_features_4_1_block_3_0.mlir | SIM-DRAM | 2 | 1 | 1.318 | 1.318 | 1.318 | 1.755 | 1.755 | 1.755 | 1,911,786 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | MAGIC | 8 | 1 | 1.421 | 1.421 | 1.421 | 1.130 | 1.130 | 1.130 | 4,718,695 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | MAGIC | 2 | 1 | 1.421 | 1.421 | 1.421 | 1.033 | 1.033 | 1.033 | 4,718,695 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | SIM-DRAM | 8 | 1 | 1.316 | 1.316 | 1.316 | 1.642 | 1.642 | 1.642 | 4,468,861 |
| 004_efficientnet_b0_features_2_0_block_0_0.mlir | SIM-DRAM | 2 | 1 | 1.316 | 1.316 | 1.316 | 1.193 | 1.193 | 1.193 | 4,468,861 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | MAGIC | 8 | 1 | 1.142 | 1.142 | 1.142 | 1.374 | 1.374 | 1.374 | 4,677,358 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | MAGIC | 2 | 1 | 1.142 | 1.142 | 1.142 | 1.094 | 1.094 | 1.094 | 4,677,358 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | SIM-DRAM | 8 | 1 | 1.116 | 1.116 | 1.116 | 1.725 | 1.725 | 1.725 | 3,946,504 |
| 005_efficientnet_b0_features_2_0_block_1_0.mlir | SIM-DRAM | 2 | 1 | 1.116 | 1.116 | 1.116 | 1.362 | 1.362 | 1.362 | 3,946,504 |
| 050_efficientnet_b0_classifier_1.mlir | MAGIC | 8 | 1 | 2.028 | 2.028 | 2.028 | 2.702 | 2.702 | 2.702 | 13,497 |
| 050_efficientnet_b0_classifier_1.mlir | MAGIC | 2 | 1 | 2.028 | 2.028 | 2.028 | 1.956 | 1.956 | 1.956 | 13,497 |
| 050_efficientnet_b0_classifier_1.mlir | SIM-DRAM | 8 | 1 | 1.778 | 1.778 | 1.778 | 1.526 | 1.526 | 1.526 | 13,500 |
| 050_efficientnet_b0_classifier_1.mlir | SIM-DRAM | 2 | 1 | 1.778 | 1.778 | 1.778 | 1.526 | 1.526 | 1.526 | 13,500 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | MAGIC | 8 | 1 | 2.028 | 2.028 | 2.028 | 3.639 | 3.639 | 3.639 | 7,800 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | MAGIC | 2 | 1 | 2.028 | 2.028 | 2.028 | 1.904 | 1.904 | 1.904 | 7,800 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | SIM-DRAM | 8 | 1 | 1.778 | 1.778 | 1.778 | 1.840 | 1.840 | 1.840 | 7,800 |
| layerinfo.resnet50.l53.fc0.linalg.mlir | SIM-DRAM | 2 | 1 | 1.778 | 1.778 | 1.778 | 1.840 | 1.840 | 1.840 | 7,800 |

| Model | Substrate | 8 GiB: energy ratio | 8 GiB: latency ratio | 2 GiB: energy ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|
| resnet50 | MAGIC | 1.35 | 1.40 | 1.35 | 0.54 |
| resnet50 | SIM-DRAM | 1.26 | 1.46 | 1.26 | 0.81 |
| efficientnet_b0 | MAGIC | 1.40 | 2.26 | 1.40 | 1.43 |
| efficientnet_b0 | SIM-DRAM | 1.30 | 2.50 | 1.30 | 1.53 |

## Gate D26: cases where a baseline beats ours

| Method | Layer / model | Substrate | GiB | Seed | Energy ratio | Latency ratio |
|---|---|---|---|---|---|---|
| GAMMA | MODEL resnet50 | MAGIC | 2 | 0 | 1.3472 | 0.5360 |
| GAMMA | MODEL resnet50 | SIM-DRAM | 2 | 0 | 1.2604 | 0.8126 |
| ARES | layerinfo.resnet50.l26.conv26.linalg.mlir | MAGIC | 8 | 0 | 1.6379 | 0.9466 |
| ARES | layerinfo.resnet50.l26.conv26.linalg.mlir | MAGIC | 2 | 0 | 1.6379 | 0.9357 |
| ARES | layerinfo.resnet50.l26.conv26.linalg.mlir | SIM-DRAM | 8 | 0 | 2.0333 | 0.9102 |
| ARES | layerinfo.resnet50.l26.conv26.linalg.mlir | SIM-DRAM | 2 | 0 | 2.0333 | 0.8319 |
| ARES | layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 8 | 0 | 1.7602 | 0.9613 |
| ARES | layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 2 | 0 | 1.7602 | 0.9167 |
| ARES | 027_efficientnet_b0_features_5_0_block_3_0.mlir | MAGIC | 8 | 0 | 1.6349 | 0.7076 |
| ARES | 027_efficientnet_b0_features_5_0_block_3_0.mlir | MAGIC | 2 | 0 | 1.6349 | 0.7076 |
| ARES | 027_efficientnet_b0_features_5_0_block_3_0.mlir | SIM-DRAM | 2 | 0 | 2.1174 | 0.8575 |
| ARES | 030_efficientnet_b0_features_5_1_block_3_0.mlir | MAGIC | 8 | 0 | 1.6349 | 0.7552 |
| ARES | 030_efficientnet_b0_features_5_1_block_3_0.mlir | MAGIC | 2 | 0 | 1.6349 | 0.7552 |
| ARES | 047_efficientnet_b0_features_7_0_block_1_0.mlir | MAGIC | 8 | 0 | 1.7801 | 0.5501 |
| ARES | 047_efficientnet_b0_features_7_0_block_1_0.mlir | MAGIC | 2 | 0 | 1.7801 | 0.5441 |
| ARES | 047_efficientnet_b0_features_7_0_block_1_0.mlir | SIM-DRAM | 8 | 0 | 2.8158 | 0.6033 |
| ARES | 047_efficientnet_b0_features_7_0_block_1_0.mlir | SIM-DRAM | 2 | 0 | 3.0245 | 0.3969 |
| ARES | 038_efficientnet_b0_features_6_1_block_1_0.mlir | MAGIC | 8 | 0 | 2.0054 | 0.5755 |
| ARES | 038_efficientnet_b0_features_6_1_block_1_0.mlir | MAGIC | 2 | 0 | 2.0054 | 0.5719 |
| ARES | 038_efficientnet_b0_features_6_1_block_1_0.mlir | SIM-DRAM | 8 | 0 | 2.5897 | 0.6215 |
| ARES | 038_efficientnet_b0_features_6_1_block_1_0.mlir | SIM-DRAM | 2 | 0 | 1.9931 | 0.3180 |
| ARES | 037_efficientnet_b0_features_6_1_block_0_0.mlir | MAGIC | 8 | 0 | 1.6472 | 0.7270 |
| ARES | 037_efficientnet_b0_features_6_1_block_0_0.mlir | MAGIC | 2 | 0 | 1.6472 | 0.7270 |
| ARES | 037_efficientnet_b0_features_6_1_block_0_0.mlir | SIM-DRAM | 2 | 0 | 2.1286 | 0.8584 |
| ARES | layerinfo.resnet50.l16.conv16.linalg.mlir | MAGIC | 8 | 0 | 1.5531 | 0.7919 |
| ARES | layerinfo.resnet50.l16.conv16.linalg.mlir | MAGIC | 2 | 0 | 1.5531 | 0.7919 |
| ARES | layerinfo.resnet50.l12.conv12.linalg.mlir | MAGIC | 8 | 0 | 1.5522 | 0.7937 |
| ARES | layerinfo.resnet50.l12.conv12.linalg.mlir | MAGIC | 2 | 0 | 1.5522 | 0.7937 |
| ARES | layerinfo.resnet50.l15.conv15.linalg.mlir | MAGIC | 8 | 0 | 1.6330 | 0.9373 |
| ARES | layerinfo.resnet50.l15.conv15.linalg.mlir | MAGIC | 2 | 0 | 1.6330 | 0.9266 |
| ARES | layerinfo.resnet50.l15.conv15.linalg.mlir | SIM-DRAM | 8 | 0 | 2.0283 | 0.9100 |
| ARES | layerinfo.resnet50.l15.conv15.linalg.mlir | SIM-DRAM | 2 | 0 | 2.0283 | 0.8317 |
| ARES | layerinfo.resnet50.l11.conv11.linalg.mlir | MAGIC | 2 | 0 | 1.6324 | 0.9999 |
| ARES | layerinfo.resnet50.l11.conv11.linalg.mlir | SIM-DRAM | 8 | 0 | 2.0279 | 0.9610 |
| ARES | layerinfo.resnet50.l11.conv11.linalg.mlir | SIM-DRAM | 2 | 0 | 1.7566 | 0.9163 |
| ARES | 049_efficientnet_b0_features_8_0.mlir | MAGIC | 8 | 0 | 1.5977 | 0.7995 |
| ARES | 049_efficientnet_b0_features_8_0.mlir | MAGIC | 2 | 0 | 1.5977 | 0.7995 |
| ARES | 049_efficientnet_b0_features_8_0.mlir | SIM-DRAM | 8 | 0 | 2.0682 | 0.8474 |
| ARES | 049_efficientnet_b0_features_8_0.mlir | SIM-DRAM | 2 | 0 | 2.0682 | 0.6969 |
| ARES | 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 8 | 0 | 2.1762 | 0.4938 |
| ARES | 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 2 | 0 | 2.1762 | 0.4938 |
| ARES | 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 8 | 0 | 1.9685 | 0.4321 |
| ARES | 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 2 | 0 | 1.9166 | 0.2616 |
| ARES | 008_efficientnet_b0_features_2_1_block_1_0.mlir | MAGIC | 8 | 0 | 1.5503 | 0.3986 |
| ARES | 008_efficientnet_b0_features_2_1_block_1_0.mlir | MAGIC | 2 | 0 | 1.5503 | 0.3944 |
| ARES | 008_efficientnet_b0_features_2_1_block_1_0.mlir | SIM-DRAM | 8 | 0 | 2.1584 | 0.4386 |
| ARES | 008_efficientnet_b0_features_2_1_block_1_0.mlir | SIM-DRAM | 2 | 0 | 1.8774 | 0.2449 |
| ARES | 007_efficientnet_b0_features_2_1_block_0_0.mlir | MAGIC | 8 | 0 | 1.6327 | 0.7037 |
| ARES | 007_efficientnet_b0_features_2_1_block_0_0.mlir | MAGIC | 2 | 0 | 1.6327 | 0.7037 |
| ARES | 007_efficientnet_b0_features_2_1_block_0_0.mlir | SIM-DRAM | 2 | 0 | 1.9579 | 0.8572 |
| ARES | 003_efficientnet_b0_features_1_0_block_2_0.mlir | MAGIC | 8 | 0 | 1.6121 | 0.6589 |
| ARES | 003_efficientnet_b0_features_1_0_block_2_0.mlir | MAGIC | 2 | 0 | 1.6121 | 0.6551 |
| ARES | 003_efficientnet_b0_features_1_0_block_2_0.mlir | SIM-DRAM | 8 | 0 | 1.9340 | 0.8331 |
| ARES | 003_efficientnet_b0_features_1_0_block_2_0.mlir | SIM-DRAM | 2 | 0 | 1.9548 | 0.5916 |
| ARES | 039_efficientnet_b0_features_6_1_block_3_0.mlir | MAGIC | 8 | 0 | 1.6455 | 0.7285 |
| ARES | 039_efficientnet_b0_features_6_1_block_3_0.mlir | MAGIC | 2 | 0 | 1.6455 | 0.7285 |
| ARES | 039_efficientnet_b0_features_6_1_block_3_0.mlir | SIM-DRAM | 2 | 0 | 2.1264 | 0.8584 |
| ARES | 036_efficientnet_b0_features_6_0_block_3_0.mlir | MAGIC | 8 | 0 | 1.7278 | 0.6340 |
| ARES | 036_efficientnet_b0_features_6_0_block_3_0.mlir | MAGIC | 2 | 0 | 1.7278 | 0.6340 |
| ARES | 036_efficientnet_b0_features_6_0_block_3_0.mlir | SIM-DRAM | 8 | 0 | 2.2270 | 0.8280 |
| ARES | 036_efficientnet_b0_features_6_0_block_3_0.mlir | SIM-DRAM | 2 | 0 | 2.2270 | 0.5897 |
| ARES | layerinfo.resnet50.l46.conv46.linalg.mlir | SIM-DRAM | 8 | 0 | 2.0400 | 0.9626 |
| ARES | layerinfo.resnet50.l46.conv46.linalg.mlir | SIM-DRAM | 2 | 0 | 1.7680 | 0.9180 |
| ARES | layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 8 | 0 | 1.6474 | 0.9887 |
| ARES | layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 2 | 0 | 1.6474 | 0.9778 |
| ARES | layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 8 | 0 | 2.0406 | 0.9113 |
| ARES | layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 2 | 0 | 2.0406 | 0.8330 |
| ARES | 009_efficientnet_b0_features_2_1_block_3_0.mlir | MAGIC | 8 | 0 | 1.6198 | 0.7162 |
| ARES | 009_efficientnet_b0_features_2_1_block_3_0.mlir | MAGIC | 2 | 0 | 1.6198 | 0.7162 |
| ARES | 009_efficientnet_b0_features_2_1_block_3_0.mlir | SIM-DRAM | 2 | 0 | 1.9429 | 0.8575 |
| ARES | 006_efficientnet_b0_features_2_0_block_3_0.mlir | MAGIC | 8 | 0 | 1.7003 | 0.6505 |
| ARES | 006_efficientnet_b0_features_2_0_block_3_0.mlir | MAGIC | 2 | 0 | 1.7003 | 0.6505 |
| ARES | 006_efficientnet_b0_features_2_0_block_3_0.mlir | SIM-DRAM | 8 | 0 | 1.8650 | 0.8769 |
| ARES | 006_efficientnet_b0_features_2_0_block_3_0.mlir | SIM-DRAM | 2 | 0 | 2.0987 | 0.6053 |
| ARES | 017_efficientnet_b0_features_4_0_block_1_0.mlir | MAGIC | 8 | 0 | 1.7655 | 0.2892 |
| ARES | 017_efficientnet_b0_features_4_0_block_1_0.mlir | MAGIC | 2 | 0 | 1.7655 | 0.2861 |
| ARES | 017_efficientnet_b0_features_4_0_block_1_0.mlir | SIM-DRAM | 8 | 0 | 2.7419 | 0.2792 |
| ARES | 017_efficientnet_b0_features_4_0_block_1_0.mlir | SIM-DRAM | 2 | 0 | 3.2657 | 0.1931 |
| ARES | 014_efficientnet_b0_features_3_1_block_1_0.mlir | MAGIC | 8 | 0 | 1.5795 | 0.5883 |
| ARES | 014_efficientnet_b0_features_3_1_block_1_0.mlir | MAGIC | 2 | 0 | 1.5795 | 0.5883 |
| ARES | 014_efficientnet_b0_features_3_1_block_1_0.mlir | SIM-DRAM | 8 | 0 | 2.1270 | 0.5592 |
| ARES | 014_efficientnet_b0_features_3_1_block_1_0.mlir | SIM-DRAM | 2 | 0 | 2.1584 | 0.3699 |
| ARES | 013_efficientnet_b0_features_3_1_block_0_0.mlir | MAGIC | 8 | 0 | 1.6344 | 0.6558 |
| ARES | 013_efficientnet_b0_features_3_1_block_0_0.mlir | MAGIC | 2 | 0 | 1.6344 | 0.6558 |
| ARES | 013_efficientnet_b0_features_3_1_block_0_0.mlir | SIM-DRAM | 8 | 0 | 1.9126 | 0.8932 |
| ARES | 013_efficientnet_b0_features_3_1_block_0_0.mlir | SIM-DRAM | 2 | 0 | 1.8333 | 0.6100 |
| ARES | layerinfo.resnet50.l28.conv28.linalg.mlir | MAGIC | 8 | 0 | 1.6368 | 0.9471 |
| ARES | layerinfo.resnet50.l28.conv28.linalg.mlir | MAGIC | 2 | 0 | 1.6368 | 0.9362 |
| ARES | layerinfo.resnet50.l28.conv28.linalg.mlir | SIM-DRAM | 8 | 0 | 2.0319 | 0.9103 |
| ARES | layerinfo.resnet50.l28.conv28.linalg.mlir | SIM-DRAM | 2 | 0 | 2.0319 | 0.8319 |
| ARES | layerinfo.resnet50.l29.conv29.linalg.mlir | MAGIC | 8 | 0 | 1.5555 | 0.8044 |
| ARES | layerinfo.resnet50.l29.conv29.linalg.mlir | MAGIC | 2 | 0 | 1.5555 | 0.8044 |
| ARES | layerinfo.resnet50.l25.conv25.linalg.mlir | MAGIC | 8 | 0 | 1.5551 | 0.8052 |
| ARES | layerinfo.resnet50.l25.conv25.linalg.mlir | MAGIC | 2 | 0 | 1.5551 | 0.8052 |
| ARES | layerinfo.resnet50.l24.conv24.linalg.mlir | SIM-DRAM | 8 | 0 | 2.0302 | 0.9610 |
| ARES | layerinfo.resnet50.l24.conv24.linalg.mlir | SIM-DRAM | 2 | 0 | 1.7584 | 0.9164 |
| ARES | layerinfo.resnet50.l3.conv3.linalg.mlir | MAGIC | 8 | 0 | 1.6339 | 0.9340 |
| ARES | layerinfo.resnet50.l3.conv3.linalg.mlir | MAGIC | 2 | 0 | 1.6339 | 0.9232 |
| ARES | layerinfo.resnet50.l3.conv3.linalg.mlir | SIM-DRAM | 8 | 0 | 2.0297 | 0.9099 |
| ARES | layerinfo.resnet50.l3.conv3.linalg.mlir | SIM-DRAM | 2 | 0 | 2.0297 | 0.8316 |
| ARES | 002_efficientnet_b0_features_1_0_block_0_0.mlir | MAGIC | 8 | 0 | 1.5513 | 0.3857 |
| ARES | 002_efficientnet_b0_features_1_0_block_0_0.mlir | MAGIC | 2 | 0 | 1.5513 | 0.3814 |
| ARES | 002_efficientnet_b0_features_1_0_block_0_0.mlir | SIM-DRAM | 8 | 0 | 2.1602 | 0.4167 |
| ARES | 002_efficientnet_b0_features_1_0_block_0_0.mlir | SIM-DRAM | 2 | 0 | 1.9492 | 0.2355 |
| ARES | 001_efficientnet_b0_features_0_0.mlir | MAGIC | 8 | 0 | 1.6351 | 0.5061 |
| ARES | 001_efficientnet_b0_features_0_0.mlir | MAGIC | 2 | 0 | 1.6351 | 0.5026 |
| ARES | 001_efficientnet_b0_features_0_0.mlir | SIM-DRAM | 8 | 0 | 1.8134 | 0.7570 |
| ARES | 001_efficientnet_b0_features_0_0.mlir | SIM-DRAM | 2 | 0 | 2.0412 | 0.5755 |
| ARES | 048_efficientnet_b0_features_7_0_block_3_0.mlir | MAGIC | 8 | 0 | 1.5639 | 0.8034 |
| ARES | 048_efficientnet_b0_features_7_0_block_3_0.mlir | MAGIC | 2 | 0 | 1.5639 | 0.8034 |
| ARES | 048_efficientnet_b0_features_7_0_block_3_0.mlir | SIM-DRAM | 8 | 0 | 2.0394 | 0.7839 |
| ARES | 048_efficientnet_b0_features_7_0_block_3_0.mlir | SIM-DRAM | 2 | 0 | 2.0670 | 0.6332 |
| ARES | 012_efficientnet_b0_features_3_0_block_3_0.mlir | MAGIC | 8 | 0 | 1.7078 | 0.5633 |
| ARES | 012_efficientnet_b0_features_3_0_block_3_0.mlir | MAGIC | 2 | 0 | 1.7078 | 0.5571 |
| ARES | 012_efficientnet_b0_features_3_0_block_3_0.mlir | SIM-DRAM | 8 | 0 | 2.2072 | 0.6855 |
| ARES | 012_efficientnet_b0_features_3_0_block_3_0.mlir | SIM-DRAM | 2 | 0 | 2.2072 | 0.4613 |
| ARES | 015_efficientnet_b0_features_3_1_block_3_0.mlir | MAGIC | 8 | 0 | 1.6265 | 0.6627 |
| ARES | 015_efficientnet_b0_features_3_1_block_3_0.mlir | MAGIC | 2 | 0 | 1.7078 | 0.6474 |
| ARES | 015_efficientnet_b0_features_3_1_block_3_0.mlir | SIM-DRAM | 8 | 0 | 1.9040 | 0.8933 |
| ARES | 015_efficientnet_b0_features_3_1_block_3_0.mlir | SIM-DRAM | 2 | 0 | 1.9040 | 0.6103 |
| ARES | 020_efficientnet_b0_features_4_1_block_1_0.mlir | MAGIC | 8 | 0 | 1.9898 | 0.3588 |
| ARES | 020_efficientnet_b0_features_4_1_block_1_0.mlir | MAGIC | 2 | 0 | 1.9898 | 0.3588 |
| ARES | 020_efficientnet_b0_features_4_1_block_1_0.mlir | SIM-DRAM | 8 | 0 | 2.0342 | 0.3965 |
| ARES | 020_efficientnet_b0_features_4_1_block_1_0.mlir | SIM-DRAM | 2 | 0 | 2.4729 | 0.2244 |
| ARES | 026_efficientnet_b0_features_5_0_block_1_0.mlir | MAGIC | 8 | 0 | 2.3445 | 0.4188 |
| ARES | 026_efficientnet_b0_features_5_0_block_1_0.mlir | MAGIC | 2 | 0 | 2.3445 | 0.4170 |
| ARES | 026_efficientnet_b0_features_5_0_block_1_0.mlir | SIM-DRAM | 8 | 0 | 1.9712 | 0.3913 |
| ARES | 026_efficientnet_b0_features_5_0_block_1_0.mlir | SIM-DRAM | 2 | 0 | 2.3718 | 0.2489 |
| ARES | 019_efficientnet_b0_features_4_1_block_0_0.mlir | MAGIC | 8 | 0 | 1.6375 | 0.6589 |
| ARES | 019_efficientnet_b0_features_4_1_block_0_0.mlir | MAGIC | 2 | 0 | 1.6375 | 0.6589 |
| ARES | 019_efficientnet_b0_features_4_1_block_0_0.mlir | SIM-DRAM | 8 | 0 | 2.0328 | 0.8934 |
| ARES | 019_efficientnet_b0_features_4_1_block_0_0.mlir | SIM-DRAM | 2 | 0 | 1.8225 | 0.6101 |
| ARES | layerinfo.resnet50.l43.conv43.linalg.mlir | SIM-DRAM | 8 | 0 | 2.0329 | 0.9613 |
| ARES | layerinfo.resnet50.l43.conv43.linalg.mlir | SIM-DRAM | 2 | 0 | 1.7608 | 0.9167 |
| ARES | layerinfo.resnet50.l13.conv13.linalg.mlir | MAGIC | 8 | 0 | 1.6352 | 0.9363 |
| ARES | layerinfo.resnet50.l13.conv13.linalg.mlir | MAGIC | 2 | 0 | 1.6352 | 0.9254 |
| ARES | layerinfo.resnet50.l13.conv13.linalg.mlir | SIM-DRAM | 8 | 0 | 2.0311 | 0.9100 |
| ARES | layerinfo.resnet50.l13.conv13.linalg.mlir | SIM-DRAM | 2 | 0 | 2.0311 | 0.8316 |
| ARES | layerinfo.resnet50.l14.conv14.linalg.mlir | SIM-DRAM | 8 | 0 | 1.7571 | 0.9610 |
| ARES | layerinfo.resnet50.l14.conv14.linalg.mlir | SIM-DRAM | 2 | 0 | 1.7571 | 0.9164 |
| ARES | layerinfo.resnet50.l47.conv47.linalg.mlir | MAGIC | 8 | 0 | 1.6468 | 0.9888 |
| ARES | layerinfo.resnet50.l47.conv47.linalg.mlir | MAGIC | 2 | 0 | 1.6468 | 0.9779 |
| ARES | layerinfo.resnet50.l47.conv47.linalg.mlir | SIM-DRAM | 8 | 0 | 2.0399 | 0.9114 |
| ARES | layerinfo.resnet50.l47.conv47.linalg.mlir | SIM-DRAM | 2 | 0 | 2.0399 | 0.8330 |
| ARES | layerinfo.resnet50.l48.conv48.linalg.mlir | MAGIC | 8 | 0 | 1.5649 | 0.8552 |
| ARES | layerinfo.resnet50.l48.conv48.linalg.mlir | MAGIC | 2 | 0 | 1.5649 | 0.8552 |
| ARES | layerinfo.resnet50.l44.conv44.linalg.mlir | MAGIC | 8 | 0 | 1.5646 | 0.8555 |
| ARES | layerinfo.resnet50.l44.conv44.linalg.mlir | MAGIC | 2 | 0 | 1.5646 | 0.8555 |
| ARES | layerinfo.resnet50.l0.conv0.linalg.mlir | MAGIC | 8 | 0 | 1.4121 | 0.6026 |
| ARES | layerinfo.resnet50.l0.conv0.linalg.mlir | MAGIC | 2 | 0 | 1.4121 | 0.6026 |
| ARES | layerinfo.resnet50.l0.conv0.linalg.mlir | SIM-DRAM | 2 | 0 | 1.4486 | 0.9927 |
| ARES | layerinfo.resnet50.l5.conv5.linalg.mlir | MAGIC | 8 | 0 | 1.6294 | 0.9361 |
| ARES | layerinfo.resnet50.l5.conv5.linalg.mlir | MAGIC | 2 | 0 | 1.6294 | 0.9256 |
| ARES | layerinfo.resnet50.l5.conv5.linalg.mlir | SIM-DRAM | 8 | 0 | 2.0242 | 0.9100 |
| ARES | layerinfo.resnet50.l5.conv5.linalg.mlir | SIM-DRAM | 2 | 0 | 2.0242 | 0.8317 |
| ARES | layerinfo.resnet50.l1.conv1.linalg.mlir | MAGIC | 8 | 0 | 1.6294 | 0.7368 |
| ARES | layerinfo.resnet50.l1.conv1.linalg.mlir | MAGIC | 2 | 0 | 1.6294 | 0.7304 |
| ARES | layerinfo.resnet50.l1.conv1.linalg.mlir | SIM-DRAM | 2 | 0 | 2.1118 | 0.9848 |
| ARES | layerinfo.resnet50.l2.conv2.linalg.mlir | MAGIC | 8 | 0 | 1.5522 | 0.7894 |
| ARES | layerinfo.resnet50.l2.conv2.linalg.mlir | MAGIC | 2 | 0 | 1.5522 | 0.7894 |
| ARES | 029_efficientnet_b0_features_5_1_block_1_0.mlir | MAGIC | 8 | 0 | 2.3445 | 0.5336 |
| ARES | 029_efficientnet_b0_features_5_1_block_1_0.mlir | MAGIC | 2 | 0 | 2.3445 | 0.5318 |
| ARES | 029_efficientnet_b0_features_5_1_block_1_0.mlir | SIM-DRAM | 8 | 0 | 2.0415 | 0.4713 |
| ARES | 029_efficientnet_b0_features_5_1_block_1_0.mlir | SIM-DRAM | 2 | 0 | 1.8909 | 0.2722 |
| ARES | 028_efficientnet_b0_features_5_1_block_0_0.mlir | MAGIC | 8 | 0 | 1.6377 | 0.7523 |
| ARES | 028_efficientnet_b0_features_5_1_block_0_0.mlir | MAGIC | 2 | 0 | 1.6377 | 0.7523 |
| ARES | 035_efficientnet_b0_features_6_0_block_1_0.mlir | MAGIC | 8 | 0 | 1.9414 | 0.4404 |
| ARES | 035_efficientnet_b0_features_6_0_block_1_0.mlir | MAGIC | 2 | 0 | 1.9414 | 0.4404 |
| ARES | 035_efficientnet_b0_features_6_0_block_1_0.mlir | SIM-DRAM | 8 | 0 | 2.4115 | 0.4649 |
| ARES | 035_efficientnet_b0_features_6_0_block_1_0.mlir | SIM-DRAM | 2 | 0 | 2.4115 | 0.2657 |
| ARES | 018_efficientnet_b0_features_4_0_block_3_0.mlir | MAGIC | 8 | 0 | 1.8794 | 0.5153 |
| ARES | 018_efficientnet_b0_features_4_0_block_3_0.mlir | MAGIC | 2 | 0 | 1.8794 | 0.5153 |
| ARES | 018_efficientnet_b0_features_4_0_block_3_0.mlir | SIM-DRAM | 8 | 0 | 2.3291 | 0.6312 |
| ARES | 018_efficientnet_b0_features_4_0_block_3_0.mlir | SIM-DRAM | 2 | 0 | 2.0108 | 0.3543 |
| ARES | 021_efficientnet_b0_features_4_1_block_3_0.mlir | MAGIC | 8 | 0 | 1.6335 | 0.6623 |
| ARES | 021_efficientnet_b0_features_4_1_block_3_0.mlir | MAGIC | 2 | 0 | 1.7155 | 0.6468 |
| ARES | 021_efficientnet_b0_features_4_1_block_3_0.mlir | SIM-DRAM | 8 | 0 | 1.9109 | 0.8934 |
| ARES | 021_efficientnet_b0_features_4_1_block_3_0.mlir | SIM-DRAM | 2 | 0 | 1.9109 | 0.6103 |
| ARES | 004_efficientnet_b0_features_2_0_block_0_0.mlir | MAGIC | 8 | 0 | 1.6313 | 0.7972 |
| ARES | 004_efficientnet_b0_features_2_0_block_0_0.mlir | MAGIC | 2 | 0 | 1.6313 | 0.7892 |
| ARES | 004_efficientnet_b0_features_2_0_block_0_0.mlir | SIM-DRAM | 8 | 0 | 1.8685 | 0.8365 |
| ARES | 004_efficientnet_b0_features_2_0_block_0_0.mlir | SIM-DRAM | 2 | 0 | 1.8685 | 0.6959 |
| ARES | 005_efficientnet_b0_features_2_0_block_1_0.mlir | MAGIC | 8 | 0 | 1.3300 | 0.6789 |
| ARES | 005_efficientnet_b0_features_2_0_block_1_0.mlir | MAGIC | 2 | 0 | 1.3300 | 0.6789 |
| ARES | 005_efficientnet_b0_features_2_0_block_1_0.mlir | SIM-DRAM | 8 | 0 | 1.5196 | 0.7071 |
| ARES | 005_efficientnet_b0_features_2_0_block_1_0.mlir | SIM-DRAM | 2 | 0 | 1.7476 | 0.4353 |
| ARES | 050_efficientnet_b0_classifier_1.mlir | MAGIC | 8 | 0 | 2.9826 | 0.5424 |
| ARES | 050_efficientnet_b0_classifier_1.mlir | MAGIC | 2 | 0 | 2.9826 | 0.5389 |
| ARES | 050_efficientnet_b0_classifier_1.mlir | SIM-DRAM | 8 | 0 | 3.8496 | 0.3827 |
| ARES | 050_efficientnet_b0_classifier_1.mlir | SIM-DRAM | 2 | 0 | 2.8620 | 0.1987 |
| ARES | layerinfo.resnet50.l53.fc0.linalg.mlir | MAGIC | 8 | 0 | 2.4874 | 0.7239 |
| ARES | layerinfo.resnet50.l53.fc0.linalg.mlir | MAGIC | 2 | 0 | 2.4874 | 0.7239 |
| ARES | layerinfo.resnet50.l53.fc0.linalg.mlir | SIM-DRAM | 8 | 0 | 3.1089 | 0.4688 |
| ARES | layerinfo.resnet50.l53.fc0.linalg.mlir | SIM-DRAM | 2 | 0 | 2.4916 | 0.2462 |
| ARES | MODEL resnet50 | MAGIC | 8 | 0 | 1.5927 | 0.7182 |
| ARES | MODEL resnet50 | MAGIC | 2 | 0 | 1.5924 | 0.3553 |
| ARES | MODEL resnet50 | SIM-DRAM | 8 | 0 | 1.9137 | 0.9941 |
| ARES | MODEL resnet50 | SIM-DRAM | 2 | 0 | 1.7208 | 0.6543 |
| ARES | MODEL efficientnet_b0 | MAGIC | 8 | 0 | 1.6637 | 0.6501 |
| ARES | MODEL efficientnet_b0 | MAGIC | 2 | 0 | 1.6685 | 0.6481 |
| ARES | MODEL efficientnet_b0 | SIM-DRAM | 8 | 0 | 1.9963 | 0.8618 |
| ARES | MODEL efficientnet_b0 | SIM-DRAM | 2 | 0 | 1.9773 | 0.6241 |
| MEDEA | MODEL resnet50 | MAGIC | 8 | 0 | 1.3474 | 0.9636 |
| MEDEA | MODEL resnet50 | MAGIC | 2 | 0 | 1.3472 | 0.4787 |
| MEDEA | MODEL resnet50 | SIM-DRAM | 2 | 0 | 1.2604 | 0.8023 |
| Random | MODEL resnet50 | MAGIC | 2 | 0 | 1.3472 | 0.5484 |
| Random | MODEL resnet50 | SIM-DRAM | 2 | 0 | 1.2604 | 0.8082 |
| Timeloop mapper | MODEL resnet50 | MAGIC | 2 | 0 | 1.3472 | 0.5371 |
| Timeloop mapper | MODEL resnet50 | SIM-DRAM | 2 | 0 | 1.2604 | 0.8052 |
