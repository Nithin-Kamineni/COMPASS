# MLPerf Inference: ResNet-50 and BERT on NVIDIA A100 / H100 (GPU baseline)

Compiled 2026-12-08. Closed division, "available" category only. All numbers come from MLCommons raw result data (see Sources). Nothing is estimated. Cells marked "n/s" mean that system did not submit that benchmark or scenario.

## Sources and round

**Latest round: MLPerf Inference v6.1** (repo `mlcommons/inference_results_v6.1`, created 2026-09-14. The mlcommons.org datacenter page is titled "MLCommons V6.1" and links `summary.xlsx` from that repo. `inference_results_v6.2` and `v7.0` return 404.)

**Neither ResNet-50 nor BERT is run on A100 or H100 in v6.1 or v6.0.**

| Round | Datacenter closed: ResNet-50 / BERT? | Edge closed: ResNet-50 / BERT? | Any A100/H100 result at all? |
|---|---|---|---|
| v6.1 (2026-09) | neither (suite is LLMs, Wan-2.2, whisper, dlrm-v3, rgat, RAG) | neither (ResNet-50 only in **open** division, 2 rows; BERT gone) | none |
| v6.0 (2026-03/04) | neither | ResNet (15 rows), BERT-99 (2 rows), but no A100/H100 | none |
| v5.1 | neither | ResNet (21 rows), no A100/H100 | H100 only on LLM, SDXL and whisper |
| v5.0 | **ResNet-50: yes (H100 only)**. BERT: retired from datacenter | ResNet/BERT present, no A100/H100 | H100 yes, A100 none |
| v4.1 | **ResNet-50 + BERT on H100** (no A100 results) | no A100/H100 edge results | H100 yes |
| v4.0 | **A100-PCIe** (Dell, the last A100 datacenter result) and H100. Power: H100-SXM (last H100 power result) | no A100/H100 edge results | yes |
| v3.1 | A100-SXM (last A100-SXM datacenter result). Power: H100-PCIe (last) | **A100 edge (last)** | yes |
| v3.0 | Power: A100-PCIe (last A100 power result) | **H100-PCIe edge (only and last)** | yes |

So the most recent round for each combination is:

- **Datacenter ResNet-50:** H100 in **v5.0**, A100-PCIe in **v4.0**, A100-SXM in **v3.1**.
- **Datacenter BERT:** H100 in **v4.1**, A100-PCIe in **v4.0**, A100-SXM in **v3.1**.
- **Edge:** A100 in **v3.1**, H100-PCIe in **v3.0**.
- **Power:** H100-SXM in **v4.0**, H100-PCIe in **v3.1**, A100-PCIe datacenter in **v3.0**, A100 edge (BERT-99 only) in **v2.0**. No H100 edge power result was found in any round.

**Data files read:**

- v6.1: `https://raw.githubusercontent.com/mlcommons/inference_results_v6.1/main/summary.json` (and `summary.csv`).
- v6.0, v5.1, v5.0: `https://raw.githubusercontent.com/mlcommons/inference_results_vX.Y/main/summary_results.json`. The v5.0 file carries the official result IDs.
- v4.1 and older: the results repos have no summary file. Numbers come from the MLCommons per-round, per-task result tables in `https://github.com/mlcommons/cm4mlperf-results/tree/main/experiment` (folders named like `mlperf-inference--v4.1--datacenter--closed--language-processing--offline`).
- Spot checks: those numbers were checked against the raw `performance/run_1/mlperf_log_summary.txt` files in `mlcommons/inference_results_vX.Y` and match exactly. The official metrics are:
  - Offline: samples/s.
  - Server (v4.x): completed samples/s.
  - SingleStream: early-stopping 90th-percentile latency estimate.
  - MultiStream: early-stopping 99th-percentile latency estimate.
- Power: the published summaries for v4.0 and older carry no watts. Average power was recomputed from the raw `spl.txt` and `mlperf_log_detail.txt` logs with the algorithm in the official MLPerf submission checker (`get_power_metric`, in `mlcommons/inference` `tools/submission/submission_checker.py`). The script was first checked against published v5.0 values:
  - 5.0-0023 gptj-99 Offline: computed 4972.4574 W vs. published 4972.4573891626 W.
  - 5.0-5431 SingleStream: computed 312.3314 mJ vs. published 312.3314116567 mJ.
- **Result IDs:**
  - Present only for v5.0 (and v6.0) in the machine-readable summaries.
  - The v4.1 and older IDs (e.g. "4.1-00xx") are shown only in the retired MLCommons Tableau dashboards (`public.tableau.com/views/MLCommons-InferenceDatacenter/...` now returns 404). The current dashboard (`mlcommons.org/visualizer`, a Streamlit app) has no downloadable data, and mlcommons.org blocks scripted access.
  - So IDs for v4.1 and older are marked **"not found"**. The submitter, system and GitHub results path identify each row uniquely instead.

## 1. Datacenter performance (Closed, Available)

### 1a. ResNet-50, H100: v5.0 (latest round with datacenter ResNet-50; no A100 in v5.0)

Offline in samples/s, Server in queries/s. "/ GPU" means divided by the total number of GPUs in the system.

| Result ID | Submitter | System | GPU | #GPU | Offline (samples/s) | Offline / GPU | Server (queries/s) | Server / GPU | Source |
|---|---|---|---|---|---|---|---|---|---|
| 5.0-0010 | Cisco | Cisco UCS C885A M8 (8x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 8 | 715,761 | 89,470.1 | 652,002 | 81,500.3 | [results](https://github.com/mlcommons/inference_results_v5.0/tree/main/closed/Cisco/results/C885A_H100_SXMx8_TRT/resnet50) |
| 5.0-0039 | HPE | HPE Cray XD670 with HPE GreenLake for File Storage (8x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 8 | 718,177 | 89,772.1 | 620,188 | 77,523.5 | [results](https://github.com/mlcommons/inference_results_v5.0/tree/main/closed/HPE/results/HPE_Cray_XD670_H100_SXM_80GBx8_HPE_VAST_TRT/resnet50) |
| 5.0-0040 | HPE | HPE Cray XD670 with Cray ClusterStor (8x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 8 | 717,848 | 89,731 | 620,188 | 77,523.5 | [results](https://github.com/mlcommons/inference_results_v5.0/tree/main/closed/HPE/results/HPE_Cray_XD670_H100_SXM_80GBx8_TRT/resnet50) |
| 5.0-0065 | Quanta_Cloud_Technology | QuantaGrid D74H-7U (8x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 8 | 712,859 | 89,107.4 | 584,161 | 73,020.1 | [results](https://github.com/mlcommons/inference_results_v5.0/tree/main/closed/Quanta_Cloud_Technology/results/D74U_7U_H100_SXM_80GBx8_TRT/resnet50) |
| 5.0-0009 | Cisco | Cisco UCS C245 M8 (2x H100NVL-PCIe-94GB) | H100-NVL-94GB | 2 | 124,595 | 62,297.5 | 109,989 | 54,994.5 | [results](https://github.com/mlcommons/inference_results_v5.0/tree/main/closed/Cisco/results/C245M8_H100NVL_94GBx2_TRT/resnet50) |
| 5.0-0014 | Cisco | Cisco UCS X215c M8 with X440P PCIe node (2x H100NVL-PCIe-94GB) | H100-NVL-94GB | 2 | 136,731 | 68,365.5 | 119,990 | 59,995 | [results](https://github.com/mlcommons/inference_results_v5.0/tree/main/closed/Cisco/results/X215M8_H100NVLx2_TRT/resnet50) |
| 5.0-0044 | HPE | HPE ProLiant Compute DL380a Gen12 (8x H100-NVL-94GB, TensorRT) | H100-NVL-94GB | 8 | 483,928 | 60,491 | 480,097 | 60,012.1 | [results](https://github.com/mlcommons/inference_results_v5.0/tree/main/closed/HPE/results/HPE_ProLiant_DL380a_H100_NVL_94GBx8_TRT/resnet50) |
| 5.0-0050 | Lenovo | ThinkSystem SR650a V4 (4x H100-NVL-94GB, TensorRT) | H100-NVL-94GB | 4 | 278,849 | 69,712.3 | 265,225 | 66,306.3 | [results](https://github.com/mlcommons/inference_results_v5.0/tree/main/closed/Lenovo/results/H100-NVL-94GBx4_TRT/resnet50) |
| 5.0-0064 | Quanta_Cloud_Technology | QuantaGrid D54U-3U (4x H100-PCIe-80GB, TensorRT) | H100-PCIe-80GB | 4 | 226,268 | 56,567 | 188,014 | 47,003.5 | [results](https://github.com/mlcommons/inference_results_v5.0/tree/main/closed/Quanta_Cloud_Technology/results/D54U_3U_H100_PCIe_80GBx4_TRT/resnet50) |

Summary: v5.0 has 9 H100 ResNet-50 systems, all single-node. No NVIDIA-submitted H100 ResNet result appears in v5.0.

### 1b. BERT, H100: v4.1 (latest round with datacenter BERT; BERT was retired from datacenter in v5.0; no A100 in v4.1)

Result IDs: **not found** (see Sources). Offline in samples/s, Server in queries/s.

| Submitter | System | GPU | #GPU | BERT-99 Offline | /GPU | BERT-99 Server | /GPU | BERT-99.9 Offline | /GPU | BERT-99.9 Server | /GPU | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Supermicro | SYS-421GE-TNHR2-LCC (8x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 8 | 72,876 | 9,109.5 | 58,928.5 | 7,366.1 | 62,036.9 | 7,754.6 | 52,049.4 | 6,506.2 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Supermicro/results/SYS_421GE_TNHR2_LCC_H100_SXM_80GBx8_TRT) |
| Supermicro | AS-4125GS-TNHR2-LCC (8x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 8 | 72,222.5 | 9,027.8 | 57,846.1 | 7,230.8 | 61,490.8 | 7,686.4 | 51,049.3 | 6,381.2 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Supermicro/results/AS_4125GS_TNHR2_LCC_H100_SXM_80GBx8_TRT) |
| Fujitsu | GX2560M7_H100_SXM_80GBx4 (4x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 4 | 36,110.8 | 9,027.7 | 28,605.3 | 7,151.3 | 31,575.2 | 7,893.8 | 25,504.8 | 6,376.2 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Fujitsu/results/GX2560M7_H100_SXM_80GBx4_TRT) |
| Dell | Dell PowerEdge XE9640 (4x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 4 | 36,051.2 | 9,012.8 | 28,348.3 | 7,087.1 | 31,412.4 | 7,853.1 | 24,854.8 | 6,213.7 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Dell/results/XE9640_H100_SXM_80GBx4_TRT) |
| Supermicro | AS-8125GS-TNHR (8x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 8 | 71,861.8 | 8,982.7 | 57,488.7 | 7,186.1 | 61,128 | 7,641 | 50,729.5 | 6,341.2 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Supermicro/results/AS_8125GS_TNHR_H100_SXM_80GBx8_TRT) |
| Supermicro | SYS-821GE-TNHR (8x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 8 | 71,806.2 | 8,975.8 | 57,928.3 | 7,241 | 62,153.9 | 7,769.2 | 51,570.7 | 6,446.3 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Supermicro/results/SYS_821GE_TNHR_H100_SXM_80GBx8_TRT) |
| HPE | HPE Cray XD670 (8x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 8 | 71,560.3 | 8,945 | 56,729.3 | 7,091.2 | 62,207.3 | 7,775.9 | 51,210.8 | 6,401.4 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/HPE/results/HPE_Cray_XD670_H100_SXM_80GBx8_TRT) |
| Dell | Dell PowerEdge XE8640 (4x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 4 | 35,524.8 | 8,881.2 | 28,667.8 | 7,167 | 31,392.5 | 7,848.1 | 25,392.6 | 6,348.2 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Dell/results/XE8640_H100_SXM_80GBx4_TRT) |
| ASUSTeK | ESC-N8-E11 (8x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 8 | 70,661.2 | 8,832.7 | 57,005.2 | 7,125.7 | 62,371.4 | 7,796.4 | 51,213.8 | 6,401.7 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/ASUSTeK/results/ESC_N8_E11_H100x8_TRT) |
| Dell | Dell PowerEdge XE9680 (8x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 8 | 70,594 | 8,824.3 | 56,011.6 | 7,001.5 | 61,736.4 | 7,717.1 | 49,611.8 | 6,201.5 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Dell/results/XE9680_H100_SXM_80GBx8_TRT) |
| Sustainable_Metal_Cloud | SMC H100 (8x H100-SXM-80GB, TensorRT) | H100-SXM-80GB | 8 | 69,043.2 | 8,630.4 | 56,008.8 | 7,001.1 | 61,778.8 | 7,722.4 | 49,613 | 6,201.6 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Sustainable_Metal_Cloud/results/SMC_H100_SXM_80GBX8_TRT) |
| Dell | Dell PowerEdge R760xa (4xH100 NVL, TensorRT) | H100-NVL-94GB | 4 | 24,851.2 | 6,212.8 | 20,104.7 | 5,026.2 | 20,729.6 | 5,182.4 | 17,600.1 | 4,400 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Dell/results/R760xa_H100NVL_PCIe_94GBx4_TRT) |
| ASUSTeK | ASUSTeK ESC4000A-E12 (4xH100-NVL-94GB) | H100-NVL-94GB | 4 | 24,173.2 | 6,043.3 | 17,001.6 | 4,250.4 | 20,380 | 5,095 | 16,002.5 | 4,000.6 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/ASUSTeK/results/ESC4000A_E12_4XH100_TRT) |
| HPE | HPE ProLiant DL380a Gen11 (4x H100-NVL-94GB, TensorRT) | H100-NVL-94GB | 4 | 23,937.5 | 5,984.4 | 19,202.4 | 4,800.6 | 20,087.7 | 5,021.9 | 15,003.9 | 3,751 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/HPE/results/HPE_ProLiant_DL380a_H100_NVL_94GBx4_TRT) |
| Lenovo | ThinkSystem SR675 V3 (8x H100-NVL-94GB, TensorRT) | H100-NVL-94GB | 8 | 47,655.3 | 5,956.9 | 35,006.8 | 4,375.9 | n/s | n/s | n/s | n/s | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Lenovo/results/SR675_V3_8xH100_NVL_TRT) |
| Dell | Dell PowerEdge R760 (2xH100_PCIe_80GB, TensorRT) | H100-PCIe-80GB | 2 | 11,758.6 | 5,879.3 | 9,145.7 | 4,572.8 | 10,138.8 | 5,069.4 | 8,252.9 | 4,126.5 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Dell/results/R760_H100_PCIe_80GBx2_TRT) |
| Dell | Dell PowerEdge R760xa (4x H100-PCIe-80GB, TensorRT) | H100-PCIe-80GB | 4 | 23,238.4 | 5,809.6 | 17,880 | 4,470 | n/s | n/s | n/s | n/s | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Dell/results/R760xa_H100_PCIe_80GBx4_TRT) |
| Cisco | Cisco UCS C245 M8 (2x H100-PCIe-80GB, TensorRT) | H100-PCIe-80GB | 2 | 11,576 | 5,788 | 9,060.8 | 4,530.4 | n/s | n/s | n/s | n/s | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Cisco/results/C245M8_H100_PCIe_80GBx2_TRT) |
| Quanta_Cloud_Technology | D54U_3U_H100_PCIe_80GBx4_TRT | H100-PCIe-80GB | 4 | 23,131.4 | 5,782.9 | 17,759.3 | 4,439.8 | n/s | n/s | n/s | n/s | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/Quanta_Cloud_Technology/results/D54U_3U_H100_PCIe_80GBx4_TRT) |
| ASUSTeK | ESC8000A-E12 (8x H100-PCIe-80GB, TensorRT) | H100-PCIe-80GB | 8 | 45,409.8 | 5,676.2 | 35,365.6 | 4,420.7 | 38,464.2 | 4,808 | 32,007.7 | 4,001 | [results](https://github.com/mlcommons/inference_results_v4.1/tree/main/closed/ASUSTeK/results/ESC8000A_E12_H100x8_TRT) |

### 1c. A100: latest datacenter rounds (v4.0 for A100-PCIe, v3.1 for A100-SXM)

Result IDs: **not found** (see Sources). Offline in samples/s, Server in queries/s.

| Round | Submitter | System | GPU | #GPU | Benchmark | Offline | Offline / GPU | Server | Server / GPU | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| v4.0 | Dell | Dell PowerEdge R750xa (4x A100-PCIe-80GB, TensorRT) | A100-PCIe-80GB | 4 | ResNet-50 | 157,826 | 39,456.5 | 144,586 | 36,146.5 | [results](https://github.com/mlcommons/inference_results_v4.0/tree/main/closed/Dell/results/R750xa_A100_PCIe_80GBx4_TRT) |
| v4.0 | Dell | (same) | A100-PCIe-80GB | 4 | BERT-99 | 12,669.6 | 3,167.4 | 11,854.2 | 2,963.6 | (same) |
| v4.0 | Dell | (same) | A100-PCIe-80GB | 4 | BERT-99.9 | 6,491.26 | 1,622.8 | 5,797.6 | 1,449.4 | (same) |
| v3.1 | HPE | HPE ProLiant XL675d Gen10 Plus (8x A100-SXM-80GB, TensorRT) | A100-SXM-80GB | 8 | ResNet-50 | 340,422 | 42,552.8 | 305,033 | 38,129.1 | [results](https://github.com/mlcommons/inference_results_v3.1/tree/main/closed/HPE/results/HPE_ProLiant_XL675d_Gen10_Plus_A100_SXM_80GBx8_TRT) |
| v3.1 | HPE | (same) | A100-SXM-80GB | 8 | BERT-99 | 28,464.2 | 3,558.0 | 25,406.2 | 3,175.8 | (same) |
| v3.1 | HPE | (same) | A100-SXM-80GB | 8 | BERT-99.9 | 14,688.2 | 1,836.0 | 12,824.1 | 1,603.0 | (same) |
| v3.1 | Oracle | BM.GPU.A100-v2.8 (8x A100-SXM-80GB) | A100-SXM-80GB | 8 | ResNet-50 | 325,567 | 40,695.9 | 290,028 | 36,253.5 | [results](https://github.com/mlcommons/inference_results_v3.1/tree/main/closed/Oracle/results/OCI-A100_A100-SXM-80GBx8_TRT) |
| v3.1 | Oracle | (same) | A100-SXM-80GB | 8 | BERT-99 | 28,028.6 | 3,503.6 | 25,406.2 | 3,175.8 | (same) |
| v3.1 | Oracle | (same) | A100-SXM-80GB | 8 | BERT-99.9 | 14,534.4 | 1,816.8 | 12,824.1 | 1,603.0 | (same) |

Other A100-PCIe datacenter results exist in v3.1 (Dell R750xa 4x, Fujitsu PRIMERGY_CDI_V1 4x). They are close to the v4.0 Dell numbers, e.g. Dell v3.1 ResNet-50 Offline 158,285 and BERT-99 Offline 12,652.9.

## 2. Edge performance (Closed, Available)

There are **no A100 or H100 edge results in v4.0, v4.1, v5.0, v5.1, v6.0 or v6.1.** The latest are v3.1 (A100) and v3.0 (H100-PCIe; the only H100 edge ResNet/BERT results). Result IDs: **not found** (pre-v5.0).

- SingleStream (SS) is the early-stopping 90th-percentile latency, in ms. MultiStream (MS) is the early-stopping 99th-percentile latency per 8-sample query, in ms. Offline is in samples/s.
- Latencies are not divided per GPU. Offline / GPU is Offline divided by the number of GPUs.
- BERT has no MultiStream scenario in the edge suite.

| Round | Submitter | System | GPU | #GPU | Benchmark | SS latency (ms) | MS latency (ms) | Offline (samples/s) | Offline / GPU | Source |
|---|---|---|---|---|---|---|---|---|---|---|
| v3.1 | Nutanix | NX_3155G_G8_A100_PCIe_80GBx2 | A100-PCIe-80GB | 2 | ResNet-50 | 0.487629 | 0.728415 | 74,652.6 | 37,326.3 | [results](https://github.com/mlcommons/inference_results_v3.1/tree/main/closed/Nutanix/results/NX_3155G_G8_A100_PCIe_80GBx2_TRT) |
| v3.1 | Nutanix | (same) | A100-PCIe-80GB | 2 | BERT-99 | 1.548562 | n/a | 6,241.74 | 3,120.9 | (same) |
| v3.1 | Nutanix | (same) | A100-PCIe-80GB | 2 | BERT-99.9 | n/s | n/a | 3,275.44 | 1,637.7 | (same) |
| v3.1 | CTuning | One Stop Systems Rigel Edge Supercomputer | HGX A100 SXM | 4 | ResNet-50 | 0.514808 | 0.914575 | 173,501 | 43,375.3 | [results](https://github.com/mlcommons/inference_results_v3.1/tree/main/closed/CTuning/results/rigel-nvidia_original-gpu-tensorrt-vdefault-default_config) |
| v3.1 | CTuning | (same) | HGX A100 SXM | 4 | BERT-99 | 1.794382 | n/a | 14,649.7 | 3,662.4 | (same) |
| v3.0 | NVIDIA | NVIDIA DGX A100 (1x A100-SXM-80GB, TensorRT) | A100-SXM-80GB | 1 | ResNet-50 | 0.457265 | 0.656582 | 42,379.3 | 42,379.3 | [results](https://github.com/mlcommons/inference_results_v3.0/tree/main/closed/NVIDIA/results/DGX-A100_A100-SXM-80GBx1_TRT) |
| v3.0 | NVIDIA | (same) | A100-SXM-80GB | 1 | BERT-99 | 1.603042 | n/a | 3,590.46 | 3,590.46 | (same) |
| v3.0 | NVIDIA | Gigabyte G482-Z54 (1x A100-PCIe-80GB, TensorRT) | A100-PCIe-80GB | 1 | ResNet-50 | 0.476438 | 0.737068 | 39,152.4 | 39,152.4 | [results](https://github.com/mlcommons/inference_results_v3.0/tree/main/closed/NVIDIA/results/A100-PCIe-80GBx1_TRT) |
| v3.0 | NVIDIA | (same) | A100-PCIe-80GB | 1 | BERT-99 | 1.572232 | n/a | 3,168.14 | 3,168.14 | (same) |
| v3.0 | Supermicro | SYS-221HE-FTNR (1xH100-PCIe-80GB) | H100-PCIe-80GB | 1 | ResNet-50 | 0.42069 | 0.602258 | 54,605.7 | 54,605.7 | [results](https://github.com/mlcommons/inference_results_v3.0/tree/main/closed/Supermicro/results/SYS-221HE-FTNR-EDGE_1_H100-PCIe-80GB_TRT) |
| v3.0 | Supermicro | (same) | H100-PCIe-80GB | 1 | BERT-99 | 1.351812 | n/a | 5,720.68 | 5,720.68 | (same) |
| v3.0 | Supermicro | SYS-221HE-FTNR (2xH100-PCIe-80GB) | H100-PCIe-80GB | 2 | ResNet-50 | 0.475394 | 0.642165 | 108,436 | 54,218 | [results](https://github.com/mlcommons/inference_results_v3.0/tree/main/closed/Supermicro/results/SYS-221HE-FTNR-EDGE_2_H100-PCIe-80GB_TRT) |
| v3.0 | Supermicro | (same) | H100-PCIe-80GB | 2 | BERT-99 | 1.363088 | n/a | 11,124 | 5,562 | (same) |

The v3.1 Nutanix system also ran the optional edge Server scenario: ResNet-50 64,520.4 queries/s, BERT-99 5,603.34 queries/s, BERT-99.9 2,803.89 queries/s. The v3.0 NVIDIA systems also had Triton-served variants, which were slightly slower and are omitted here.

## 3. Power division (Closed, Available)

No A100 or H100 ResNet-50/BERT power result exists in v4.1, v5.0, v5.1, v6.0 or v6.1. The v5.0 H100 power entries are all LLMs, GPT-J and 3D-UNet. The latest rounds per GPU are:

- H100-SXM: v4.0.
- H100-PCIe: v3.1.
- A100-PCIe datacenter: v3.0.
- A100 edge: v2.0, BERT-99 only.
- H100 edge: none found in any round.

How the power columns are defined:

- **System W** is the average wall power of the whole system under test (all GPUs, host CPUs and fans), recomputed from the raw logs as described in Sources.
- **Samples/J** = throughput / System W. This matches the checker's `avg_power_efficiency` for Offline/Server.
- **mJ/sample** = 1000 / (samples/J).
- **W/GPU** is simply System W divided by #GPU. It includes the host share.
- All power systems are "MaxQ" (power-tuned) configurations, so their throughput is lower than the MaxP results in sections 1 and 2.

Result IDs: **not found** (all pre-v5.0).

| Round | Submitter | System | GPU | #GPU | Benchmark | Scenario | Throughput (system) | Throughput / GPU | System W (avg) | W / GPU | Samples/J | mJ/sample | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v4.0 | NVIDIA | NVIDIA DGX H100 (8x H100-SXM-80GB, MaxQ, TensorRT) | H100-SXM-80GB | 8 | ResNet-50 | Offline | 473,737 | 59,217.1 | 4,115.4 | 514.4 | 115.11 | 8.69 | [results](https://github.com/mlcommons/inference_results_v4.0/tree/main/closed/NVIDIA/results/DGX-H100_H100-SXM-80GBx8_TRT_MaxQ) |
| v4.0 | NVIDIA | (same) | H100-SXM-80GB | 8 | ResNet-50 | Server | 400,031 | 50,003.9 | 4,176.6 | 522.1 | 95.78 | 10.44 | (same) |
| v4.0 | NVIDIA | (same) | H100-SXM-80GB | 8 | BERT-99 | Offline | 53,726.9 | 6,715.9 | 5,080.3 | 635.0 | 10.58 | 94.56 | (same) |
| v4.0 | NVIDIA | (same) | H100-SXM-80GB | 8 | BERT-99 | Server | 42,386.4 | 5,298.3 | 5,307.8 | 663.5 | 7.99 | 125.22 | (same) |
| v4.0 | NVIDIA | (same) | H100-SXM-80GB | 8 | BERT-99.9 | Offline | 50,998.9 | 6,374.9 | 5,646.6 | 705.8 | 9.03 | 110.72 | (same) |
| v4.0 | NVIDIA | (same) | H100-SXM-80GB | 8 | BERT-99.9 | Server | 39,186.7 | 4,898.3 | 5,610.9 | 701.4 | 6.98 | 143.18 | (same) |
| v4.0 | Dell | Dell PowerEdge XE9680 (8x H100-SXM-80GB, MaxQ, TensorRT) | H100-SXM-80GB | 8 | ResNet-50 | Offline | 456,575 | 57,071.9 | 4,038.0 | 504.7 | 113.07 | 8.84 | [results](https://github.com/mlcommons/inference_results_v4.0/tree/main/closed/Dell/results/XE9680_H100_SXM_80GBx8_TRT_MaxQ) |
| v4.0 | Dell | (same) | H100-SXM-80GB | 8 | ResNet-50 | Server | 400,031 | 50,003.9 | 3,894.3 | 486.8 | 102.72 | 9.73 | (same) |
| v3.1 | NVIDIA | Gigabyte G482-Z54 (8x H100-PCIe-80GB, MaxQ, TensorRT) | H100-PCIe-80GB | 8 | ResNet-50 | Offline | 348,572 | 43,571.5 | 2,268.1 | 283.5 | 153.68 | 6.51 | [results](https://github.com/mlcommons/inference_results_v3.1/tree/main/closed/NVIDIA/results/H100-PCIe-80GBx8_TRT_MaxQ) |
| v3.1 | NVIDIA | (same) | H100-PCIe-80GB | 8 | ResNet-50 | Server | 240,024 | 30,003.0 | 2,272.5 | 284.1 | 105.62 | 9.47 | (same) |
| v3.1 | NVIDIA | (same) | H100-PCIe-80GB | 8 | BERT-99 | Offline | 39,646.9 | 4,955.9 | 3,047.7 | 381.0 | 13.01 | 76.87 | (same) |
| v3.1 | NVIDIA | (same) | H100-PCIe-80GB | 8 | BERT-99 | Server | 33,011.5 | 4,126.4 | 3,348.4 | 418.5 | 9.86 | 101.43 | (same) |
| v3.1 | NVIDIA | (same) | H100-PCIe-80GB | 8 | BERT-99.9 | Offline | 34,374.1 | 4,296.8 | 3,310.2 | 413.8 | 10.38 | 96.30 | (same) |
| v3.1 | NVIDIA | (same) | H100-PCIe-80GB | 8 | BERT-99.9 | Server | 28,513 | 3,564.1 | 3,116.7 | 389.6 | 9.15 | 109.31 | (same) |
| v3.0 | NVIDIA | Gigabyte G482-Z54 (8x A100-PCIe-80GB, MaxQ, TensorRT) | A100-PCIe-80GB | 8 | ResNet-50 | Offline | 256,083 | 32,010.4 | 2,049.7 | 256.2 | 124.93 | 8.00 | [results](https://github.com/mlcommons/inference_results_v3.0/tree/main/closed/NVIDIA/results/A100-PCIe-80GBx8_TRT_MaxQ) |
| v3.0 | NVIDIA | (same) | A100-PCIe-80GB | 8 | ResNet-50 | Server | 203,512 | 25,439.0 | 2,085.1 | 260.6 | 97.60 | 10.25 | (same) |
| v3.0 | NVIDIA | (same) | A100-PCIe-80GB | 8 | BERT-99 | Offline | 22,396.7 | 2,799.6 | 2,524.6 | 315.6 | 8.87 | 112.72 | (same) |
| v3.0 | NVIDIA | (same) | A100-PCIe-80GB | 8 | BERT-99 | Server | 17,299.1 | 2,162.4 | 2,165.0 | 270.6 | 7.99 | 125.15 | (same) |
| v3.0 | NVIDIA | (same) | A100-PCIe-80GB | 8 | BERT-99.9 | Offline | 11,268.6 | 1,408.6 | 2,535.0 | 316.9 | 4.45 | 224.97 | (same) |
| v3.0 | NVIDIA | (same) | A100-PCIe-80GB | 8 | BERT-99.9 | Server | 7,503.01 | 937.9 | 2,158.2 | 269.8 | 3.48 | 287.64 | (same) |
| v2.0 (edge) | Inspur | NE5260M5 (2x A100-PCIe-80GB, TensorRT, MaxQ) | A100-PCIe-80GB | 2 | BERT-99 | Offline | 5,795.9 | 2,897.9 | 813.4 | 406.7 | 7.13 | 140.34 | [results](https://github.com/mlcommons/inference_results_v2.0/tree/master/closed/Inspur/results/NE5260M5_A100-PCIe-80GBx2_TRT_MaxQ) |
| v2.0 (edge) | Inspur | (same) | A100-PCIe-80GB | 2 | BERT-99 | SingleStream | 1.586961 ms (p90) | n/a | 493.4 | 246.7 | 1.36 | 735.38 mJ/query | (same) |

Other H100 power results: v3.1 also had an NVIDIA DGX H100 MaxQ power result, superseded by v4.0. v3.0 had H100-PCIe power results, superseded by v3.1.

## Caveats

1. **Retired benchmarks.**
   - BERT left the datacenter suite in v5.0 and the edge suite in v6.1.
   - ResNet-50 left the datacenter suite in v5.1. In v6.1 it is open-division only, on edge.
   - A100/H100 have no ResNet-50/BERT results in v5.1, v6.0 or v6.1. The "latest" numbers here are therefore from older rounds: v5.0 back to v2.0.
2. **Software drift.** Results from different rounds use different TensorRT/CUDA versions. For example, v4.1 H100 systems report TensorRT 10.2 / CUDA 12.4, and the v4.0 power systems report TensorRT 9.3 / CUDA 12.2. Per-GPU throughput for the same GPU rose slightly across rounds: H100-SXM ResNet-50 Offline was about 88.7-88.8k per GPU in v4.1 (8-GPU systems) and up to about 89.8k per GPU in v5.0. Do not mix rounds in a single comparison without saying so.
3. **System size and per-GPU normalization.**
   - Systems range from 1 to 8 GPUs, all single-node.
   - Per-GPU numbers are raw system throughput divided by the GPU count. MLPerf does not report them officially, and scaling is not perfectly linear.
   - Latency metrics (SingleStream, MultiStream) are system-level and are not normalized.
4. **GPU variants.** "H100" covers three parts with very different TDPs: SXM5-80GB (up to 700 W), PCIe-80GB (350 W) and NVL-94GB (PCIe, 350-400 W). Their per-GPU results differ by about 1.5x. "A100" covers SXM4-80GB (400 W) and PCIe-80GB (300 W). CTuning's v3.1 edge system reports "HGX A100 SXM" without a memory size.
5. **Power numbers.**
   - They are whole-system wall power, host included, measured on MaxQ (power-capped) runs. The throughput in those runs is lower than the MaxP results in sections 1 and 2.
   - W/GPU is simply System W divided by #GPU, not GPU-only power.
   - The wattages were recomputed from raw logs with the official checker algorithm, because the published v4.0-and-older summaries in machine-readable form carry no watts. The algorithm reproduced published v5.0 values exactly. Still, cross-check any value you quote against the MLCommons results table if you can reach it.
   - The v2.0 edge SingleStream energy figure (mJ per query) uses the v4.1 checker formula. I did not check that the v2.0 checker computed it the same way.
6. **Result IDs.**
   - Only v5.0 rows have official IDs, taken from `summary_results.json`.
   - v4.1 and older IDs are "not found": the Tableau tables that showed them are gone, and the visualizer cannot be scripted. The GitHub results path given for each row identifies it uniquely.
   - The v6.1 `summary.json` also has no result-ID field (`PrivateID` is null). This does not matter here, since v6.1 has no A100/H100 rows.
7. **Server metric.** v4.x Server values are the official "completed samples per second". For example, Lenovo SR675 V3 BERT-99: 35,006.82 completed vs. 35,007.55 scheduled. v3.0 values are as published by the MLCommons tables.
8. **Raw files.** The downloaded summaries, cm4mlperf tables and power logs used here are in `C:/Users/nithi/AppData/Local/Temp/claude/s/965429600558/scratchpad/mlperf/` (temporary, not part of the repo).
