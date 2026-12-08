# GAMMA — notes

PDF page numbers below are 1–9 of the published PDF (the ACM version prints no page numbers).

## (a) Citation + DOI
Sheng-Chun Kao and Tushar Krishna (Georgia Institute of Technology). "GAMMA: Automating the HW Mapping of DNN Models on Accelerators via Genetic Algorithm." In *IEEE/ACM International Conference on Computer-Aided Design (ICCAD '20)*, November 2–5, 2020, Virtual Event, USA. ACM, New York, NY, USA, 9 pages. DOI: 10.1145/3400302.3415639. ISBN 978-1-4503-8026-3/20/11.
Checked against the ACM Reference Format and copyright block on PDF p.1. The PDF gives no proceedings page range, only "9 pages".

## (b) Baselines it compares against
Sec. 2.7 (p.3) names them: "We leverage eight optimization methods, including Random Search, Genetic Algorithm (GA) ..." Sec. 4.2 (p.5) groups the comparison into "three sets of methods": baseline optimizers, fixed dataflows, and GAMMA. All methods get the same budget of 10K samples. The optimizer implementations come from Nevergrad [40] (J. Rapin and O. Teytaud, "Nevergrad – A gradient-free optimization platform," GitHub, 2018). Table 4 (p.6) lists their settings.

**Baseline optimization methods** (Table 4, p.6; Fig. 6 and Fig. 8 legends: "standardGA, pPortfolio, CMA-ES, TBPSA, PSO, DE, (1+1)-ES"):
- **Random Search (RS)**: no citation. Fig. 6 leaves it out because "it ends up finding no solution for most of the cases" (Sec. 5.1, p.6).
- **Genetic Algorithm (GA / "standardGA")** [23]: John H. Holland, "Genetic algorithms," *Scientific American* 267(1), 1992. Mutation rate 0.1, crossover rate 0.1.
- **Differential Evolution (DE)** [38]: Kenneth V. Price, "Differential evolution," in *Handbook of Optimization*, Springer, 2013. Local and global DV weights 0.8.
- **(1+λ)-ES** [42]: Ingo Rechenberg, "Evolutionsstrategie..." (1973/1994), with "Step-Size Adaptation Based on Non-Local Use of Selection Information," PPSN3, 1994. Run as (1+1)-ES.
- **CMA-ES** [20]: Nikolaus Hansen, "The CMA evolution strategy: a comparing review," in *Towards a new evolutionary computation*, Springer, 2006. Elite group is the best 1/2 of the population.
- **TBPSA** [22]: Michael Hellwig et al., "Evolution under strong noise: A self-adaptive evolution strategy can reach the lower performance bound – the pcCMSA-ES," PPSN, Springer, 2016. Initial population 50.
- **PSO** [26]: James Kennedy et al., "Particle swarm optimization," ICNN, IEEE, 1995. Weights 0.8/0.8, momentum ω 1.6.
- **Passive Portfolio (pPortfolio)** [13]: Christopher C. Cox, "A Comparison of Active and Passive Portfolio Management," 2017. Run as a passive portfolio of CMA-ES and DE.

**Fixed dataflows from prior accelerators** (Sec. 4.2, pp.5–6; Fig. 6 and Fig. 8 legends "Dla-like, Eye-like, Shi-like"; Table 5). The paper hand-sets tile sizes so that each fits the SL buffers:
- **NVDLA-like** (parallelizes K and C) [1]: "NVDLA Deep Learning Accelerator," http://nvdla.org, 2017.
- **Eyeriss-like** (parallelizes Y and R) [10]: Yu-Hsin Chen et al., "Eyeriss: A spatial architecture for energy-efficient dataflow for convolutional neural networks," ISCA 2016.
- **ShiDianNao-like** (parallelizes Y and X) [15]: Zidong Du et al., "ShiDianNao: Shifting vision processing closer to the sensor," ISCA 2015.

**Headline numbers** (all from the paper; per-layer runs are on ResNet-18):
- Fig. 6(a,b), S1 Fixed 2D, latency (Sec. 5.1, p.6): GAMMA's solutions cost "224× to 440× less latency in Edge platform and 153× to (1.3E+7)× less latency in Cloud platform".
- Fig. 6(c,d), S2 Flexible 2D, latency (Sec. 5.2.1, p.6): "209× to 1,035× less latency in Edge and 337× to (7.1E+5)× less latency in Cloud".
- Fig. 8, S2, energy (Sec. 5.2.2, p.6): "11× to 36× less energy in Edge platform and 2× to 42× less energy in Cloud platform".
- Fig. 6(e,f), S3 Scale-out, latency (Sec. 5.3.1, p.6): "241× to 644× less latency in Edge platform and 657× to (1.2E+5)× less latency in Cloud platform".
- Table 5 (p.7), end-to-end on S3, compared only with the fixed dataflows: "5× to (1.2E+5)× less latency and 2× to (1.6E+4)× less energy".
- Fig. 6 also counts NAN layers, where a method found no valid mapping within 10K samples. Examples from the rendered figure: S1-Edge has pPortfolio 8 and DE 5. S3-Edge has CMA-ES 12 and (1+1)-ES 12. GAMMA has 0 everywhere.
- Table 6 (p.8), two-stage pipelined S3, compared with GAMMA's own stage-1 result: power −95% (ResNet-18) and −99% (VGG16); energy −58% (ResNet-18) and −78% (VGG16).

## (c) Target hardware
- **Hardware class:** spatial DNN accelerators, meaning a 2D PE array with a MAC and local scratchpad (SL) per PE, a shared global scratchpad (SG), and a NoC (Sec. 2.2.1, p.2). Dataflow is assumed configurable at compile time, as in flexible accelerators such as MAERI and FlexFlow (Sec. 2.4, p.3).
- **Platforms** (Table 2, p.5):
  - Edge ("resembles ... Eyeriss chip"): 168 PEs, 512B SL, 108KB SG.
  - Cloud ("resembles ... cloud TPU"): 65,536 PEs, 4MiB SL, 24MiB SG.
- **Target systems** (Table 3, p.5):
  - S1 Fixed 2D Accel: fixed aspect ratio, 2 parallelism levels (e.g., TPU, NVDLA).
  - S2 Flexible 2D Accel: 1 or 2 levels (e.g., Eyeriss, Eyeriss_v2).
  - S3 Scale-out Flexible 2D Accel: multiple PE arrays, 2 or 3 levels (e.g., Simba, Tetris).
- **Cost model:** MAESTRO [2] (http://maestro.ece.gatech.edu/), an analytical model that outputs latency, energy, power and area (Sec. 2.5 p.3, Sec. 3.6.3 p.5).
- **Tech node, NoC bandwidth, DRAM:** not stated.

## (d) Search method and objective
- **Method:** a domain-specific genetic algorithm (Sec. 3, pp.3–5).
  - Encoding: one gene pair (dimension, tile size) per loop dimension. Pair order gives the loop order, and the first pair gives the parallel dimension (Fig. 3). Each extra level of parallelism adds another 1-level genome, with a parallelism-degree gene for the number of parallel L1-mappers.
  - Operators: crossover (swaps tile sizes), mutation of the parallel dimension, mutation of tile size, and three new operators: Reorder (swaps loop order), Growth (adds a parallelism level) and Aging (removes one) (Sec. 3.5, p.5).
- **Map space:** loop order, tile sizes, parallel dimensions, and up to 3 parallelism levels. The paper puts it at O(10^36) for one VGG16 layer with 3 levels (Sec. 2.6, p.3).
- **Knobs:** population 200, 50 generations, and 0.5 for the mutation, crossover and other operator rates (Sec. 4.2, p.6). The sampling cap is 10K points for every method. For S2, each baseline gets 5K samples for 1-level and 5K for 2-level search, and the better result is kept (Sec. 5.2.1).
- **Objective:** minimize a single metric from MAESTRO; latency and energy are used in the evaluation (Sec. 3.6.2 lists latency, power, energy, area and EDP). Mappings whose tiles exceed the SL/SG buffers get fitness −∞ (Eq. 1, p.5).
- **Two-stage mode** (Sec. 5.4, p.8): stage 1 minimizes latency to find the pipeline bottleneck. Stage 2 minimizes power or energy for every layer, with a penalty above the pipeline latency.

## (e) Code availability
- The paper promises code but gives no URL: "We will open-source the GAMMA infrastructure after the paper gets published" (Sec. 1, p.2).
- Not stated in the paper; found at https://github.com/maestro-project/gamma (MIT license, MAESTRO backend). Web search also shows a sister repo, Gamma-Timeloop, which runs GAMMA on Timeloop.

## (f) GPU / CPU numbers reported
None reported. The paper gives no GPU or CPU performance comparison and no wall-clock search time; it does not state what machine ran the search. Every result is a MAESTRO-modeled latency in cycles or energy in nJ.

## Notes for the survey
- **Workloads:**
  - Per-layer results are on the 20 layers of ResNet-18 (Fig. 6, Fig. 8). End-to-end results are in Table 5.
  - Sec. 4.1 lists VGG16, MobileNet-V2, ResNet-50, ResNet-18 and MnasNet. The rendered Table 5, however, covers MobileNet-V2, MnasNet, **ShuffleNet** and ResNet50: ShuffleNet is not in the Sec. 4.1 list, and VGG16 appears only in Table 6. Treat this as an inconsistency in the paper.
  - Workloads are CONV layers (MLPs are mentioned as in scope); there are no transformer layers.
- **Fairness and reproducibility:**
  - All methods share a budget of 10K samples. Baselines are off-the-shelf Nevergrad optimizers on GAMMA's own encoding, not other DNN mappers. Timeloop's mapper, Interstellar and dMazeRunner are discussed only in Related Work.
  - The very large ratios (e.g., 1.3E+7×) are measured against whichever baseline did worst, including ones that barely found a valid mapping. The low end of each range is the more meaningful number.
- **Hardware model:** edge and cloud configs are Table 2 values evaluated only in MAESTRO. Tech node and NoC parameters are not stated, so absolute cycles depend on the MAESTRO version.
- **Reuse as a baseline:** the public repo makes GAMMA easy to run as a mapping baseline. DiGamma (DATE'22) reuses it as the Mapping-opt baseline.
