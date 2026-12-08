# Pilot gap table (P6a-9, gate D26)

Git `9c9c4b5760`, dram.json sha256 `812dc121ac24`, ours `results_rev1/archives_p3b_ga1024`. Baseline / ours (> 1: ours better). Energy: least-energy archived point. Latency: the allocator's choice for the layer alone on the 8 GiB chip (least latency within 0.001 of the least energy). Over 5 seeds: median / worst (largest) / best (smallest). Budget = our evaluation count (D22). Excluded for now: bert.


## random_map

| Layer | Substrate | Seeds | Energy median | Energy worst | Energy best | Latency median | Latency worst | Latency best | Evals (median) |
|---|---|---|---|---|---|---|---|---|---|
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,636,213 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,123,893 |
| 041_efficientnet_b0_features_6_2_block_1_0.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 3,986,399 |
| 041_efficientnet_b0_features_6_2_block_1_0.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 2,631,783 |
| layerinfo.resnet50.l22.conv22.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,732,720 |
| layerinfo.resnet50.l22.conv22.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,549,356 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,111,526 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 3,902,917 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 3,252,060 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 2,785,922 |
| layerinfo.vgg16.l11.conv11.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,799,943 |
| layerinfo.vgg16.l11.conv11.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,576,335 |
| layerinfo.vgg16.l15.fc2.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 11,065 |
| layerinfo.vgg16.l15.fc2.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 11,065 |
| 009_mobilenet_v2_features_3_conv_2.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,700,302 |
| 009_mobilenet_v2_features_3_conv_2.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 3,751,712 |
| layerinfo.alexnet.l2.conv2.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,542,321 |
| layerinfo.alexnet.l2.conv2.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 3,443,968 |
| layerinfo.alexnet.l5.fc0.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 67,775 |
| layerinfo.alexnet.l5.fc0.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 67,775 |
| layerinfo.unet.l14.conv14.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,907,278 |
| layerinfo.unet.l14.conv14.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,782,625 |

| Model | Substrate | 8 GiB: E ratio | 8 GiB: latency ratio | 2 GiB: E ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|
| resnet50 | MAGIC | 1.000 | 1.000 | 1.000 | 1.000 |
| resnet50 | SIM-DRAM | 1.000 | 1.000 | 1.000 | 1.000 |
| mobilenet_v2 | MAGIC | 1.000 | 1.000 | 1.000 | 1.000 |
| mobilenet_v2 | SIM-DRAM | 1.000 | 1.000 | 1.000 | 1.000 |

## timeloop_mapper

| Layer | Substrate | Seeds | Energy median | Energy worst | Energy best | Latency median | Latency worst | Latency best | Evals (median) |
|---|---|---|---|---|---|---|---|---|---|
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,636,213 |
| 011_efficientnet_b0_features_3_0_block_1_0.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,123,893 |
| 041_efficientnet_b0_features_6_2_block_1_0.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 404,318 |
| 041_efficientnet_b0_features_6_2_block_1_0.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 404,327 |
| layerinfo.resnet50.l22.conv22.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,732,720 |
| layerinfo.resnet50.l22.conv22.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,549,356 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,111,526 |
| layerinfo.resnet50.l27.conv27.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 3,902,917 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 891,419 |
| layerinfo.resnet50.l45.conv45.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 891,412 |
| layerinfo.vgg16.l11.conv11.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,799,943 |
| layerinfo.vgg16.l11.conv11.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,576,335 |
| layerinfo.vgg16.l15.fc2.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 27,229 |
| layerinfo.vgg16.l15.fc2.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 27,339 |
| 009_mobilenet_v2_features_3_conv_2.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,700,302 |
| 009_mobilenet_v2_features_3_conv_2.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 3,751,712 |
| layerinfo.alexnet.l2.conv2.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,542,321 |
| layerinfo.alexnet.l2.conv2.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 3,443,968 |
| layerinfo.alexnet.l5.fc0.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 113,293 |
| layerinfo.alexnet.l5.fc0.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 113,922 |
| layerinfo.unet.l14.conv14.linalg.mlir | MAGIC | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,907,278 |
| layerinfo.unet.l14.conv14.linalg.mlir | SIM-DRAM | 5 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 4,782,625 |

| Model | Substrate | 8 GiB: E ratio | 8 GiB: latency ratio | 2 GiB: E ratio | 2 GiB: latency ratio |
|---|---|---|---|---|---|
| resnet50 | MAGIC | 1.000 | 1.000 | 1.000 | 1.000 |
| resnet50 | SIM-DRAM | 1.000 | 1.000 | 1.000 | 1.000 |
| mobilenet_v2 | MAGIC | 1.000 | 1.000 | 1.000 | 1.000 |
| mobilenet_v2 | SIM-DRAM | 1.000 | 1.000 | 1.000 | 1.000 |

## Gate D26: cases where a baseline beats ours

None: every ratio is >= 1.
