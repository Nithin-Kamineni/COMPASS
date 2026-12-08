# Imported baselines re-scored with the current cost model (P6a-4)

Git `9c9c4b5760`, dram.json sha256 `812dc121ac24`. Ours: `results_rev1/archives_p3b_ga1024`. Every mapping: converted bank -> subarray (rule 1), rule-2 inter-subarray copies (SIM-DRAM: LISA; MAGIC: tile-buffer path, D24), all pass variants (D20), allocator `energy_then_latency` (tolerance 0.001), baselines sequential reload (D14), ours `pipelined`. Ratios are baseline / ours on the layers the baseline covers (> 1: ours better). Models: alexnet, vgg16, resnet50, resnet152, mobilenet_v2, efficientnet_b0, unet.


## OptiPIM (bank)

| Model | Substrate | Layers covered | 8 GiB: E ratio | 8 GiB: latency ratio | 8 GiB: fit base / ours | 2 GiB: E ratio | 2 GiB: latency ratio | 2 GiB: fit base / ours |
|---|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | 8/8 | 1.03 | 2.44 | resident / resident | 1.03 | 2.69 | resident / resident |
| alexnet | SIM-DRAM | 8/8 | 1.69 | 1.74 | resident / resident | 1.69 | 1.97 | resident / resident |
| vgg16 | MAGIC | 16/16 | 0.87 | 2.61 | resident / resident | 0.87 | 15.74 | resident / resident |
| vgg16 | SIM-DRAM | 16/16 | 1.85 | 1.32 | resident / resident | 1.85 | 18.51 | resident / resident |
| resnet50 | MAGIC | 54/54 | 1.54 | 3.44 | resident / resident | 1.55 | 9.57 | 2 groups / resident |
| resnet50 | SIM-DRAM | 54/54 | 1.99 | 1.60 | resident / resident | 1.99 | 12.67 | 2 groups / resident |
| resnet152 | MAGIC | 156/156 | 1.58 | 6.64 | resident / resident | 1.59 | 2.54 | 5 groups / resident |
| resnet152 | SIM-DRAM | 156/156 | 2.00 | 8.77 | resident / resident | 2.01 | 2.49 | 5 groups / resident |
| mobilenet_v2 | MAGIC | 36/53 (partial) | 1.88 | 2.39 | resident / resident | 1.88 | 2.39 | resident / resident |
| mobilenet_v2 | SIM-DRAM | 36/53 (partial) | 1.97 | 1.81 | resident / resident | 1.97 | 1.81 | resident / resident |
| efficientnet_b0 | MAGIC | 34/50 (partial) | 1.89 | 2.81 | resident / resident | 1.89 | 2.84 | resident / resident |
| efficientnet_b0 | SIM-DRAM | 34/50 (partial) | 2.09 | 2.30 | resident / resident | 2.09 | 2.34 | resident / resident |
| unet | MAGIC | 23/23 | 1.02 | 2.88 | resident / resident | 1.02 | 6.59 | resident / resident |
| unet | SIM-DRAM | 23/23 | 1.82 | 1.42 | resident / resident | 1.82 | 7.74 | resident / resident |

Per layer (minimum-energy point, baseline / ours, 654 layer x substrate cases): median 1.85, min 0.790, max 3.0; cases where the baseline's point has less energy: 20.

- alexnet layerinfo.alexnet.l2.conv2.linalg.mlir magic: 0.7945
- alexnet layerinfo.alexnet.l3.conv3.linalg.mlir magic: 0.7902
- alexnet layerinfo.alexnet.l4.conv4.linalg.mlir magic: 0.7902
- vgg16 layerinfo.vgg16.l1.conv1.linalg.mlir magic: 0.8492
- vgg16 layerinfo.vgg16.l2.conv2.linalg.mlir magic: 0.8666
- vgg16 layerinfo.vgg16.l3.conv3.linalg.mlir magic: 0.8492
- vgg16 layerinfo.vgg16.l4.conv4.linalg.mlir magic: 0.8665
- vgg16 layerinfo.vgg16.l5.conv5.linalg.mlir magic: 0.8491
- vgg16 layerinfo.vgg16.l6.conv6.linalg.mlir magic: 0.8491
- vgg16 layerinfo.vgg16.l7.conv7.linalg.mlir magic: 0.8665
- vgg16 layerinfo.vgg16.l8.conv8.linalg.mlir magic: 0.8491
- vgg16 layerinfo.vgg16.l9.conv9.linalg.mlir magic: 0.8491
- resnet50 layerinfo.resnet50.l48.conv48.linalg.mlir magic: 0.8970
- resnet50 layerinfo.resnet50.l51.conv51.linalg.mlir magic: 0.8970
- resnet152 layerinfo.resnet152.l150.conv150.linalg.mlir magic: 0.8970
- resnet152 layerinfo.resnet152.l153.conv153.linalg.mlir magic: 0.8970
- unet layerinfo.unet.l10.conv10.linalg.mlir magic: 0.8665
- unet layerinfo.unet.l12.conv12.linalg.mlir magic: 0.8666
- unet layerinfo.unet.l14.conv14.linalg.mlir magic: 0.8666
- unet layerinfo.unet.l16.conv16.linalg.mlir magic: 0.8668

## ASIC/CoSA (bank)

| Model | Substrate | Layers covered | 8 GiB: E ratio | 8 GiB: latency ratio | 8 GiB: fit base / ours | 2 GiB: E ratio | 2 GiB: latency ratio | 2 GiB: fit base / ours |
|---|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | 4/8 (partial) | 1.48 | 4.03 | resident / resident | 1.48 | 4.03 | resident / resident |
| alexnet | SIM-DRAM | 4/8 (partial) | 2.14 | 1.61 | resident / resident | 2.14 | 1.61 | resident / resident |
| vgg16 | MAGIC | 5/16 (partial) | 1.12 | 3.41 | resident / resident | 1.13 | 127.22 | 2 groups / resident |
| vgg16 | SIM-DRAM | 5/16 (partial) | 2.04 | 1.14 | resident / resident | 2.05 | 108.89 | 2 groups / resident |
| resnet50 | MAGIC | 36/54 (partial) | 1.71 | 7.82 | resident / resident | 1.72 | 9.56 | 2 groups / resident |
| resnet50 | SIM-DRAM | 36/54 (partial) | 2.34 | 4.90 | resident / resident | 2.35 | 13.07 | 2 groups / resident |
| resnet152 | MAGIC | 104/156 (partial) | 1.42 | 8.51 | resident / resident | 1.43 | 5.71 | 4 groups / resident |
| resnet152 | SIM-DRAM | 104/156 (partial) | 2.28 | 10.47 | resident / resident | 2.29 | 6.75 | 4 groups / resident |
| mobilenet_v2 | MAGIC | 35/53 (partial) | 1.88 | 2.83 | resident / resident | 1.88 | 2.83 | resident / resident |
| mobilenet_v2 | SIM-DRAM | 35/53 (partial) | 1.92 | 2.40 | resident / resident | 1.92 | 2.40 | resident / resident |
| efficientnet_b0 | MAGIC | 30/50 (partial) | 1.87 | 4.75 | resident / resident | 1.87 | 4.75 | resident / resident |
| efficientnet_b0 | SIM-DRAM | 30/50 (partial) | 2.25 | 4.77 | resident / resident | 2.25 | 4.77 | resident / resident |
| unet | MAGIC | 10/23 (partial) | 1.07 | 3.04 | resident / resident | 1.07 | 73.57 | 2 groups / resident |
| unet | SIM-DRAM | 10/23 (partial) | 2.03 | 1.14 | resident / resident | 2.03 | 71.15 | 2 groups / resident |

Per layer (minimum-energy point, baseline / ours, 448 layer x substrate cases): median 1.95, min 0.790, max 3.4; cases where the baseline's point has less energy: 48.

- alexnet layerinfo.alexnet.l4.conv4.linalg.mlir magic: 0.7902
- alexnet layerinfo.alexnet.l5.fc0.linalg.mlir magic: 0.9057
- vgg16 layerinfo.vgg16.l2.conv2.linalg.mlir magic: 0.8682
- resnet50 layerinfo.resnet50.l25.conv25.linalg.mlir magic: 0.9038
- resnet50 layerinfo.resnet50.l29.conv29.linalg.mlir magic: 0.9037
- resnet50 layerinfo.resnet50.l32.conv32.linalg.mlir magic: 0.9037
- resnet50 layerinfo.resnet50.l35.conv35.linalg.mlir magic: 0.9037
- resnet50 layerinfo.resnet50.l38.conv38.linalg.mlir magic: 0.9037
- resnet50 layerinfo.resnet50.l41.conv41.linalg.mlir magic: 0.9037
- resnet152 layerinfo.resnet152.l37.conv37.linalg.mlir magic: 0.9038
- resnet152 layerinfo.resnet152.l41.conv41.linalg.mlir magic: 0.9037
- resnet152 layerinfo.resnet152.l44.conv44.linalg.mlir magic: 0.9037
- resnet152 layerinfo.resnet152.l47.conv47.linalg.mlir magic: 0.9037
- resnet152 layerinfo.resnet152.l50.conv50.linalg.mlir magic: 0.9037
- resnet152 layerinfo.resnet152.l53.conv53.linalg.mlir magic: 0.9037
- resnet152 layerinfo.resnet152.l56.conv56.linalg.mlir magic: 0.9037
- resnet152 layerinfo.resnet152.l59.conv59.linalg.mlir magic: 0.9037
- resnet152 layerinfo.resnet152.l62.conv62.linalg.mlir magic: 0.9037
- resnet152 layerinfo.resnet152.l65.conv65.linalg.mlir magic: 0.9037
- resnet152 layerinfo.resnet152.l68.conv68.linalg.mlir magic: 0.9037

## HEUR (heuristic_1)

| Model | Substrate | Layers covered | 8 GiB: E ratio | 8 GiB: latency ratio | 8 GiB: fit base / ours | 2 GiB: E ratio | 2 GiB: latency ratio | 2 GiB: fit base / ours |
|---|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | 8/8 | 1.15 | 16.79 | resident / resident | 1.15 | 74.99 | resident / resident |
| alexnet | SIM-DRAM | 8/8 | 4.75 | 15.61 | resident / resident | 4.75 | 82.45 | resident / resident |
| vgg16 | MAGIC | 16/16 | 0.85 | 106.08 | resident / resident | 0.86 | 220.76 | 2 groups / resident |
| vgg16 | SIM-DRAM | 16/16 | 10.43 | 132.72 | resident / resident | 10.44 | 407.13 | 2 groups / resident |
| resnet50 | MAGIC | 54/54 | 1.06 | 43.72 | resident / resident | 1.11 | 95.86 | 2 groups / resident |
| resnet50 | SIM-DRAM | 54/54 | 3.43 | 49.89 | resident / resident | 3.46 | 152.62 | 2 groups / resident |
| resnet152 | MAGIC | 156/156 | 1.07 | 73.39 | resident / resident | 1.12 | 37.57 | 4 groups / resident |
| resnet152 | SIM-DRAM | 156/156 | 3.55 | 131.61 | resident / resident | 3.58 | 47.84 | 4 groups / resident |
| mobilenet_v2 | MAGIC | 0/53 (partial) | - | - | - / - | - | - | - / - |
| mobilenet_v2 | SIM-DRAM | 0/53 (partial) | - | - | - / - | - | - | - / - |
| efficientnet_b0 | MAGIC | 0/50 (partial) | - | - | - / - | - | - | - / - |
| efficientnet_b0 | SIM-DRAM | 0/50 (partial) | - | - | - / - | - | - | - / - |
| unet | MAGIC | 19/23 (partial) | 0.90 | 46.51 | resident / resident | 0.90 | 129.19 | resident / resident |
| unet | SIM-DRAM | 19/23 (partial) | 6.81 | 52.05 | resident / resident | 6.81 | 215.19 | resident / resident |

Per layer (minimum-energy point, baseline / ours, 506 layer x substrate cases): median 1.66, min 0.745, max 18.5; cases where the baseline's point has less energy: 26.

- alexnet layerinfo.alexnet.l0.conv0.linalg.mlir magic: 0.9866
- vgg16 layerinfo.vgg16.l0.conv0.linalg.mlir magic: 0.8330
- vgg16 layerinfo.vgg16.l1.conv1.linalg.mlir magic: 0.8081
- vgg16 layerinfo.vgg16.l2.conv2.linalg.mlir magic: 0.8207
- vgg16 layerinfo.vgg16.l3.conv3.linalg.mlir magic: 0.8201
- vgg16 layerinfo.vgg16.l4.conv4.linalg.mlir magic: 0.8200
- vgg16 layerinfo.vgg16.l5.conv5.linalg.mlir magic: 0.8197
- vgg16 layerinfo.vgg16.l6.conv6.linalg.mlir magic: 0.8197
- vgg16 layerinfo.vgg16.l7.conv7.linalg.mlir magic: 0.8197
- vgg16 layerinfo.vgg16.l8.conv8.linalg.mlir magic: 0.8196
- vgg16 layerinfo.vgg16.l9.conv9.linalg.mlir magic: 0.8196
- resnet50 layerinfo.resnet50.l0.conv0.linalg.mlir magic: 0.7455
- resnet152 layerinfo.resnet152.l0.conv0.linalg.mlir magic: 0.7455
- unet layerinfo.unet.l0.conv0.linalg.mlir magic: 0.8356
- unet layerinfo.unet.l1.conv1.linalg.mlir magic: 0.8222
- unet layerinfo.unet.l2.conv2.linalg.mlir magic: 0.8220
- unet layerinfo.unet.l3.conv3.linalg.mlir magic: 0.8208
- unet layerinfo.unet.l4.conv4.linalg.mlir magic: 0.8207
- unet layerinfo.unet.l5.conv5.linalg.mlir magic: 0.8201
- unet layerinfo.unet.l12.conv12.linalg.mlir magic: 0.8198

## HEUR (heuristic_2)

| Model | Substrate | Layers covered | 8 GiB: E ratio | 8 GiB: latency ratio | 8 GiB: fit base / ours | 2 GiB: E ratio | 2 GiB: latency ratio | 2 GiB: fit base / ours |
|---|---|---|---|---|---|---|---|---|
| alexnet | MAGIC | 8/8 | 1.20 | 50.25 | resident / resident | 1.20 | 42.79 | resident / resident |
| alexnet | SIM-DRAM | 8/8 | 4.14 | 48.23 | resident / resident | 4.14 | 46.38 | resident / resident |
| vgg16 | MAGIC | 16/16 | 1.12 | 52.42 | resident / resident | 1.13 | 125.09 | 2 groups / resident |
| vgg16 | SIM-DRAM | 16/16 | 6.19 | 53.11 | resident / resident | 6.20 | 188.83 | 2 groups / resident |
| resnet50 | MAGIC | 54/54 | 1.08 | 36.52 | resident / resident | 1.11 | 92.73 | 2 groups / resident |
| resnet50 | SIM-DRAM | 54/54 | 3.03 | 41.06 | resident / resident | 3.05 | 144.43 | 2 groups / resident |
| resnet152 | MAGIC | 156/156 | 1.07 | 75.09 | resident / resident | 1.10 | 38.65 | 4 groups / resident |
| resnet152 | SIM-DRAM | 156/156 | 3.09 | 132.94 | resident / resident | 3.12 | 48.41 | 4 groups / resident |
| mobilenet_v2 | MAGIC | 0/53 (partial) | - | - | - / - | - | - | - / - |
| mobilenet_v2 | SIM-DRAM | 0/53 (partial) | - | - | - / - | - | - | - / - |
| efficientnet_b0 | MAGIC | 0/50 (partial) | - | - | - / - | - | - | - / - |
| efficientnet_b0 | SIM-DRAM | 0/50 (partial) | - | - | - / - | - | - | - / - |
| unet | MAGIC | 19/23 (partial) | 1.10 | 28.13 | resident / resident | 1.10 | 81.11 | resident / resident |
| unet | SIM-DRAM | 19/23 (partial) | 3.66 | 26.46 | resident / resident | 3.66 | 112.87 | resident / resident |

Per layer (minimum-energy point, baseline / ours, 506 layer x substrate cases): median 1.69, min 0.930, max 8.4; cases where the baseline's point has less energy: 1.

- unet layerinfo.unet.l18.conv18.linalg.mlir magic: 0.9305
