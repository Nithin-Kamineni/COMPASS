# P3 fit report

Layers: 457 in 8 models; unique shapes: 119 (F8). Row budget 240. dram.json inputBuffer = True.

| Model | Substrate | Weights (MB, 16-bit) | Fits 2 GiB | Fits 8 GiB | 8 GiB (pipelined reload) | 2 GiB (pipelined reload) |
|---|---|---|---|---|---|---|
| alexnet | magic | 122.2 | no | yes | resident, 311,780 PEs (30%) | 5 groups, reload 122 MB/inf over the link, 1130 MB/inf written into arrays (+39% energy), 14% latency hidden |
| alexnet | majority | 122.2 | no | yes | resident, 311,780 PEs (30%) | 4 groups, reload 122 MB/inf over the link, 1130 MB/inf written into arrays (+29% energy), 1% latency hidden |
| vgg16 | magic | 276.7 | no | no | 14 groups, reload 277 MB/inf over the link, 8614 MB/inf written into arrays (+11% energy), 1% latency hidden | no layer mapping fits (602,112 PEs needed) |
| vgg16 | majority | 276.7 | no | no | 12 groups, reload 277 MB/inf over the link, 8614 MB/inf written into arrays (+9% energy), 0% latency hidden | no layer mapping fits (602,112 PEs needed) |
| resnet50 | magic | 51.0 | no | no | 21 groups, reload 51 MB/inf over the link, 6211 MB/inf written into arrays (+32% energy), 2% latency hidden | 23 groups, reload 51 MB/inf over the link, 6211 MB/inf written into arrays (+32% energy), 2% latency hidden |
| resnet50 | majority | 51.0 | no | no | 4 groups, reload 51 MB/inf over the link, 6226 MB/inf written into arrays (+24% energy), 0% latency hidden | 16 groups, reload 51 MB/inf over the link, 6226 MB/inf written into arrays (+24% energy), 0% latency hidden |
| resnet152 | magic | 120.1 | no | no | 50 groups, reload 120 MB/inf over the link, 16898 MB/inf written into arrays (+31% energy), 1% latency hidden | 64 groups, reload 120 MB/inf over the link, 16898 MB/inf written into arrays (+31% energy), 1% latency hidden |
| resnet152 | majority | 120.1 | no | no | 12 groups, reload 120 MB/inf over the link, 16913 MB/inf written into arrays (+23% energy), 0% latency hidden | 41 groups, reload 120 MB/inf over the link, 16913 MB/inf written into arrays (+23% energy), 0% latency hidden |
| mobilenet_v2 | magic | 6.9 | yes | yes | resident, 143,600 PEs (14%) | resident, 143,600 PEs (55%) |
| mobilenet_v2 | majority | 6.9 | yes | yes | resident, 144,489 PEs (14%) | resident, 144,489 PEs (55%) |
| efficientnet_b0 | magic | 9.2 | yes | yes | resident, 185,696 PEs (18%) | resident, 185,696 PEs (71%) |
| efficientnet_b0 | majority | 9.2 | yes | yes | resident, 185,717 PEs (18%) | resident, 185,717 PEs (71%) |
| unet | magic | 15.5 | no | no | 8 groups, reload 16 MB/inf over the link, 5585 MB/inf written into arrays (+12% energy), 0% latency hidden | no layer mapping fits (301,056 PEs needed) |
| unet | majority | 15.5 | no | no | 8 groups, reload 16 MB/inf over the link, 5585 MB/inf written into arrays (+9% energy), 0% latency hidden | no layer mapping fits (301,056 PEs needed) |
| bert | magic | 171.0 | no | no | 27 groups, reload 171 MB/inf over the link, 21744 MB/inf written into arrays (+41% energy), 2% latency hidden | 51 groups, reload 171 MB/inf over the link, 21744 MB/inf written into arrays (+41% energy), 2% latency hidden |
| bert | majority | 171.0 | no | no | 12 groups, reload 171 MB/inf over the link, 21744 MB/inf written into arrays (+31% energy), 0% latency hidden | 50 groups, reload 171 MB/inf over the link, 21744 MB/inf written into arrays (+31% energy), 0% latency hidden |
