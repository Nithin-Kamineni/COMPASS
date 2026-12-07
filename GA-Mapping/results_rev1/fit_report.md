# P3 fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Row budget 240. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | Fits 2 GiB | Fits 8 GiB | 8 GiB (pipelined reload) | 2 GiB (pipelined reload) |
|---|---|---|---|---|---|---|
| alexnet | magic | 122.2 | no | yes | resident, 311,780 PEs (30%) | 4 groups, reload 1130 MB/inf (+59% energy), 37% latency hidden |
| alexnet | majority | 122.2 | no | yes | resident, 311,780 PEs (30%) | 4 groups, reload 1130 MB/inf (+54% energy), 12% latency hidden |
| vgg16 | magic | 276.7 | no | no | 11 groups, reload 8614 MB/inf (+17% energy), 14% latency hidden | no layer mapping fits (602,112 PEs needed) |
| vgg16 | majority | 276.7 | no | no | 12 groups, reload 8614 MB/inf (+15% energy), 4% latency hidden | no layer mapping fits (602,112 PEs needed) |
| resnet50 | magic | 51.0 | no | no | 8 groups, reload 5763 MB/inf (+42% energy), 32% latency hidden | 17 groups, reload 5763 MB/inf (+42% energy), 32% latency hidden |
| resnet50 | majority | 51.0 | no | no | 5 groups, reload 5918 MB/inf (+40% energy), 11% latency hidden | 16 groups, reload 5918 MB/inf (+40% energy), 11% latency hidden |
| resnet152 | magic | 120.1 | no | no | 14 groups, reload 14704 MB/inf (+38% energy), 29% latency hidden | 42 groups, reload 14704 MB/inf (+38% energy), 29% latency hidden |
| resnet152 | majority | 120.1 | no | no | 12 groups, reload 15063 MB/inf (+36% energy), 10% latency hidden | 41 groups, reload 15063 MB/inf (+36% energy), 10% latency hidden |
| mobilenet_v2 | magic | 6.9 | yes | yes | resident, 144,489 PEs (14%) | resident, 144,489 PEs (55%) |
| mobilenet_v2 | majority | 6.9 | yes | yes | resident, 144,468 PEs (14%) | resident, 144,468 PEs (55%) |
| efficientnet_b0 | magic | 9.2 | yes | yes | resident, 185,717 PEs (18%) | resident, 185,717 PEs (71%) |
| efficientnet_b0 | majority | 9.2 | yes | yes | resident, 185,696 PEs (18%) | resident, 185,696 PEs (71%) |
| unet | magic | 15.5 | no | no | 10 groups, reload 5380 MB/inf (+17% energy), 30% latency hidden | no layer mapping fits (301,056 PEs needed) |
| unet | majority | 15.5 | no | no | 8 groups, reload 5380 MB/inf (+15% energy), 5% latency hidden | no layer mapping fits (301,056 PEs needed) |
| bert | magic | 171.0 | no | no | 16 groups, reload 22197 MB/inf (+61% energy), 36% latency hidden | 70 groups, reload 22197 MB/inf (+61% energy), 31% latency hidden |
| bert | majority | 171.0 | no | no | 14 groups, reload 22197 MB/inf (+56% energy), 16% latency hidden | 50 groups, reload 22197 MB/inf (+56% energy), 11% latency hidden |
