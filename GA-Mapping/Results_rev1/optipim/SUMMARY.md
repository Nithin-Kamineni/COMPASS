# OptiPIM on our layers (session B, P5, 2026-12-07)

Runner: `Genetic_Algorithm/baselines/optipim_run.py` (sbatch arrays 54540856–59, 32 shards × 4 CPUs each).
Import: `python -m Genetic_Algorithm.baselines.import_optipim --logs Results_rev1/optipim --level <dir> --arch data_config/dram.json --chip-pes 1048576 --out Results_rev1/optipim/<dir>.jsonl`.
Layers: the 429 single-layer MLIR files of the 8 models in `nn_models/*/single_layers/65536banks/` as of commit 7cbb468 (MobileNet-V2 / EfficientNet-B0 depthwise layers are still full convolutions there; re-run those two models after session A's A6 fix). Per-layer logs are in `<dir>/<model>/*.log` (git-ignored).

| Config (`<dir>`) | OptiPIM mode | PIM unit, PUs per layer | OptiPIM solved | No optimal solution | Fits one 240×256 subarray column (v = 1) | OptiPIM CPU time |
|---|---|---|---|---|---|---|
| `bank` | OptiPIM ILP | bank, 256 | **426** | 3 (Gurobi 400 s limit) | 82 (rest: v = 2–6, charged as intra moves) | 2.5 h |
| `subarray` | OptiPIM ILP | 256-col subarray, 1,048,576 | 371 | 58 (52 "infeasible", 6 time limit) | 371 | 1.4 h |
| `asic_bank` | COSA objective + counting | bank, 256 | 308 | 121 "infeasible" | 42 | 0.3 h |
| `asic_subarray` | COSA objective + counting | 256-col subarray, 1,048,576 | 369 | 60 "infeasible" | 369 | 0.1 h |

Per model (layers / OptiPIM solved / v = 1):
| Config | alexnet | vgg16 | resnet50 | resnet152 | unet | mobilenet_v2 | efficientnet_b0 | bert |
|---|---|---|---|---|---|---|---|---|
| bank | 8/8/1 | 16/16/1 | 54/54/2 | 156/156/2 | 19/19/1 | 53/52/27 | 50/48/23 | 73/73/25 |
| subarray | 8/3/3 | 16/11/11 | 54/45/45 | 156/147/147 | 19/19/19 | 53/41/41 | 50/32/32 | 73/73/73 |
| asic_bank | 8/4/1 | 16/5/1 | 54/36/1 | 156/104/1 | 19/9/1 | 53/40/23 | 50/37/13 | 73/73/1 |
| asic_subarray | 8/3/3 | 16/10/10 | 54/45/45 | 156/147/147 | 19/19/19 | 53/41/41 | 50/31/31 | 73/73/73 |

Findings:
- **Subarray-level "infeasible" is a numerical artifact of OptiPIM's code, not of the layer.** For ResNet-50 conv50 (2048→512, 1×1, 7×7) the irreducible infeasible set is the channel/bandwidth chain (`numChan_lower`, `channel_Bandwidth`, `Out_Cost_Sys_Var` with a fixed upper bound 2.64e15) — OptiPIM's variable bounds were not built for 10⁶ PUs. Its channel model also hard-codes 16 PUs per channel, so at subarray level it sees ~65,000 channels and spreads every layer over ~1M subarrays (e.g. ResNet-50 conv12: 1,032,192 PEs × 28 columns).
- Hence the **bank** configuration (as in the OptiPIM paper) is the one OptiPIM handles: 426/429 solved. Its mappings are converted with the bank → subarray rule (Baseline-Papers/OptiPIM/GUIDE.md); 344 of them need inter-subarray copies (`intra_bits`).
- Hand checks: subarray ResNet-50 conv12: PEs = 64·7·2·128·3·3 = 1,032,192 = OptiPIM's `numPESys`; rows = (4 in + 1 fil + 4 out)·16 = 144 = OptiPIM's counts. Bank conv12: 60 values · 16 = 960 rows → v = ⌈960/240⌉ = 4. `coeffs_match` is true for every solved layer.
- `energy_all` in the JSONL is the current GA "ALL" objective (knobs.json weights) for orientation only; session C re-scores the genomes with `cost_model.py`.
