# OptiPIM, its ASIC mode, and its HEUR mappings on our layers (session B, P5, 2026-12-07)

**Tool:** `ESO/Baselines/OptiPIM` (commit 9be8f9a, GPL-3.0, git-ignored). Built by `ESO/Baselines/optipim_build.sbatch` with Gurobi 11.0.1. The 12.0.2 module has no C++ API; the paper used 11.0.3.

**Runner:** `Genetic_Algorithm/baselines/optipim_run.py` + `submit_optipim.sh`. The final run is sbatch arrays 54542626–29, each 32 shards × 4 CPUs. A layer is re-run only when its MLIR file, the arch JSON, `--num-pus` or the mode changes (`INPUT_SHA1` in each log).

**Import:**
```
python -m Genetic_Algorithm.baselines.import_optipim --logs Results_rev1/optipim --level <dir> --arch data_config/dram.json --substrate {majority|magic} --out Results_rev1/optipim/<dir>_<substrate>.jsonl
```
HEUR: `--heur --logs <OptiPIM>/baseline_mappings --level heuristic_{1,2}` → `Results_rev1/optipim_heur/`.

**What each row holds:** our genome, the converted triples, `compute_pes`, `vertical_spread` (v), `capacity_pes`, `intra_bits`, and the full `cost_model.evaluate` breakdown (`energy_pj`, `latency_ns`, `e_intra` …).

**Layers:** the 457 layer files of the 8 models at rev1 `28a2a3c`, after session A's A6 changes: depthwise operators, U-Net transposed convolutions, and BERT attention.

| Config (`<dir>`) | OptiPIM mode | PIM unit, PUs per layer | Solved | No optimal solution | Unsupported (depthwise) | v = 1 (fits one 240-row subarray) | OptiPIM CPU time |
|---|---|---|---|---|---|---|---|
| `bank` | OptiPIM ILP | bank, 256 | **424** | 0 | 33 | 82 | 1.4 h |
| `subarray` | OptiPIM ILP | 256-col subarray, 1,048,576 | 378 | 46 | 33 | 378 | 1.2 h |
| `asic_bank` | COSA objective + counting | bank, 256 | 321 | 103 | 33 | 42 | 0.2 h |
| `asic_subarray` | COSA objective + counting | 256-col subarray, 1,048,576 | 377 | 47 | 33 | 377 | 0.1 h |
| HEUR `heuristic_1` / `_2` | OptiPIM's shipped traces | bank, 32 | 350 each | — | 107 missing (no trace: MobileNet-V2, EfficientNet-B0, 4 U-Net transposed) | 1 each | — |

Per model (layers / solved / v = 1):

| Config | alexnet | vgg16 | resnet50 | resnet152 | unet | mobilenet_v2 | efficientnet_b0 | bert |
|---|---|---|---|---|---|---|---|---|
| bank | 8/8/1 | 16/16/1 | 54/54/2 | 156/156/2 | 23/23/1 | 53/36/27 | 50/34/23 | 97/97/25 |
| subarray | 8/3/3 | 16/11/11 | 54/45/45 | 156/147/147 | 23/23/23 | 53/28/28 | 50/24/24 | 97/97/97 |
| asic_bank | 8/4/1 | 16/5/1 | 54/36/1 | 156/104/1 | 23/10/1 | 53/35/23 | 50/30/13 | 97/97/1 |
| asic_subarray | 8/3/3 | 16/10/10 | 54/45/45 | 156/147/147 | 23/23/23 | 53/28/28 | 50/24/24 | 97/97/97 |

## Findings
- **The subarray-level "infeasible" results are a numerical artifact of OptiPIM's code, not a property of the layers.** For ResNet-50 conv50 (2048→512, 1×1, 7×7), the irreducible infeasible subsystem is the channel/bandwidth chain (`numChan_lower`, `channel_Bandwidth`, and `Out_Cost_Sys_Var` with its fixed upper bound of 2.64e15). OptiPIM's bounds were not sized for 10⁶ PUs.
- **OptiPIM over-parallelizes at subarray level.** Its channel model hard-codes 16 PUs per channel (`DataLayoutConv2D.cpp:503`). At subarray level it therefore sees about 65,000 channels and spreads each layer over about 1M subarrays (ResNet-50 conv12: 1,032,192 PEs × 28 columns). This is why its energy in our model is 2–2.5× that of its bank-level mappings (table below).
- **Recommended configuration: `bank`, as in the OptiPIM paper.** OptiPIM solves 424 of the 424 layers it can read there. Its mappings are converted by the bank → subarray rule (Baseline-Papers/OptiPIM/GUIDE.md). 342 of them spread over v = 2–14 subarrays. Their inter-subarray copies (`e_intra`, at LISA's 1.37 pJ/bit on SIM-DRAM) are a median 20% of the layer energy.
- **HEUR traces need very tall columns.** v reaches 1,230 (`heuristic_1`; median 35): the heuristic keeps whole reductions in one column, up to ~18,000 values. A bank column in D2 holds only 128 stacked subarrays (4096 PEs / 32 per row), so 92 (`heuristic_1`) and 122 (`heuristic_2`) of these mappings exceed one bank column, and rule 2's copy count is then a lower bound on the real movement.
- **ASIC at bank level is infeasible for 103 layers.** OptiPIM's COSA constraints split the column into in/fil/out thirds, which our layers cannot fit.

## Hand checks
- **Subarray ResNet-50 conv12:** PEs = 64·7·2·128·3·3 = 1,032,192, equal to OptiPIM's `numPESys`.
- **Bank conv12:** v = ⌈rows/240⌉, matching `column_rows`.
- `coeffs_match` is true for every solved layer.

## Orientation only (SIM-DRAM, sum over solved layers, µJ; session C makes the real comparison)

| Model | OptiPIM bank | OptiPIM subarray | ASIC bank | HEUR-1 |
|---|---|---|---|---|
| resnet50 | 3.83e5 (54 layers) | 9.59e5 (45) | 2.93e5 (36) | 3.40e5 (54) |
| vgg16 | 5.10e5 (16) | 6.89e5 (11) | 1.26e5 (5) | 6.85e5 (16) |
| bert | 6.06e5 (97) | 1.38e6 (97) | 6.41e5 (97) | 1.23e6 (97) |

Layer counts differ between columns, so these sums are not comparable across methods.
