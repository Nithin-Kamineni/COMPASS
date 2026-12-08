# DiGamma — notes

PDF pages 1–6 correspond to printed proceedings pages 232–237.

## (a) Citation + DOI
Sheng-Chun Kao (Georgia Institute of Technology), Michael Pellauer (NVIDIA), Angshuman Parashar (NVIDIA), and Tushar Krishna (Georgia Institute of Technology). "DiGamma: Domain-aware Genetic Algorithm for HW-Mapping Co-optimization for DNN Accelerators." In *Design, Automation and Test in Europe Conference (DATE 2022)*, pp. 232–237. EDAA, 2022. ISBN 978-3-9819263-6-1.
- DOI: 10.23919/DATE54114.2022.9774568. The DOI is not printed on the IEEE PDF; it comes from the task brief.
- arXiv: 2201.11220. Web search shows arxiv.org/abs/2201.11220 indexed alongside DiGamma, but the PDF does not mention it.
- Title, authors, venue footer and page numbers are checked against PDF p.1 (printed p.232).

## (b) Baselines it compares against
Evaluation setup is in Sec. V-A (p.4–5). There are two groups of baselines, and both use a 40K-sample budget.

**1. Baseline optimization algorithms**, plugged into the same co-optimization framework and encoding (Sec. V-A p.4, Fig. 5 p.5). The paper's wording: "The algorithms include: Random search, standard GA (stdGA), Particle Swarm Optimization (PSO) ..." The full list is Random search, standard GA (stdGA), Particle Swarm Optimization (PSO), Test-based Population-Size Adaptation (TBPSA), (1+1)-evolution strategy ((1+1)-ES), Differential Evolution (DE), Passive Portfolio (Portfolio), and Covariance matrix adaptation evolution strategy (CMA).
- The paper gives **no per-algorithm citations**. It cites only the library they come from: nevergrad [9] (J. Rapin et al., "Nevergrad – A gradient-free optimization platform," GitHub, 2018), in Sec. IV-A.
- Headline (Fig. 5 and Sec. V-B, p.5–6): "comparing to best-performing baseline algorithm (CMA, Portfolio), DiGamma achieves (geomean) 3.0x and 10.0x better latency performance at edge and cloud settings, respectively."
- Fig. 5 values are normalized to CMA. DiGamma's geomean latency is 0.3 (edge) and 0.1 (cloud), and its latency-area-product geomean is 0.3 and 0.1.
- Some baselines return N/A. For example, Random is N/A on 5 of 7 edge models, and DE found no solution for NCF at edge (Sec. V-B).

**2. Baseline HW and mapping optimization schemes** (Sec. V-A p.5, Fig. 6 p.5):
- **HW-opt:** grid search ("Grid-S") over PE count and buffer sizes, with a fixed manual mapping. The three mappings are:
  - NVDLA (dla)-like [8]: NVIDIA, "NVIDIA Deep Learning Accelerator (NVDLA)," 2018.
  - ShiDianNao (shi)-like [2]: Z. Du et al., "ShiDianNao: Shifting vision processing closer to the sensor," ISCA 2015.
  - Eyeriss (eye)-like [1]: Y.-H. Chen et al., "Eyeriss: A spatial architecture for energy-efficient dataflow for convolutional neural networks," ISCA 2016.
- **Mapping-opt:** fixed hardware with the mapping searched by GAMMA [4] (S.-C. Kao et al., "Gamma: automating the hw mapping of dnn models on accelerators via genetic algorithm," ICCAD 2020). The paper hand-picks three hardware configurations: Buffer-focused, Medium-Buf-Com, and Compute-focused.
- **Headline numbers** (Sec. V-C, p.6). Fig. 6 is normalized to "Compute-focused + Gamma", the best baseline scheme:
  - Against HW-opt: DiGamma is "(geomean) 3.25x and 4.8x better than the best-performing method (Grid-S + dla-like), in edge and cloud settings".
  - Against Mapping-opt: DiGamma is "1.25x and 2.0x better than the best-performing method (Compute-focused + Gamma)". The Fig. 6 geomeans are 0.8 (edge) and 0.5 (cloud).
- Fig. 7 (p.5), MnasNet at edge: DiGamma reaches 3.8× better latency than HW-opt and 1.6× better than Map-opt (Sec. V-D, p.6).
- Related work: Fig. 1 (p.1) is a feature table listing RELEASE, ConfuciuX, Interstellar, AutoSA, AutoTVM, Timeloop, dMazeRunner, SIMBA, GAMMA, FlexTensor, CoSA, MindMapping and HASCO. None of these appear in the experiments except GAMMA.

## (c) Target hardware
- **Hardware class:** spatial DNN accelerator built from a PE array (MAC plus private L1 buffer per PE), a shared global L2 buffer, and NoCs (Sec. II-A, p.2). Its hierarchy of 1-D PE arrays can be 2-level or 3-level (Sec. III-C, Fig. 3).
- **What is searched:**
  - Hardware: the PE array size and shape through the L1 and L2 genes. Buffer sizes are not searched; they are set to the minimum the mapping requires.
  - Mapping: parallel dimension, loop order, tile sizes and clustering.
- **Budget:** chip area of PEs plus on-chip buffers.
  - Edge: 0.2 mm², citing Eyeriss [1] and Simba [11]. Cloud: 7.0 mm², citing Simba [11] (Sec. V-A, p.4).
  - Fig. 7 (p.5) prints "Area Constraint: 2.00E+5 (mm2)". This is probably µm² mislabeled, since the text says 0.2 mm²; treat as uncertain.
  - The area excludes NoC, logic and routing (footnote 2, p.3).
- **Cost model:** MAESTRO [5] (Kwon et al., MICRO 2019) for latency and performance (Sec. III-B, p.3).
- **Area model:** components written in RTL and synthesized with Synopsys DC on the Nangate 15nm library, then placed and routed with Cadence Innovus. SRAM buffers come from the Synopsys SAED32 education library (Sec. V-A, p.4).
- No concrete PE counts are fixed, since hardware is a search variable. One example found for MnasNet at edge appears in Fig. 7, with L2 = 33 and L1 = 12 as the PE-array dimensions.

## (d) Search method and objective
- **Method:** a domain-aware genetic algorithm (Sec. IV-C, p.4).
  - Mapping operators (tiling, order, parallelism, clustering) are adapted from GAMMA.
  - A new HW operator mutates the PE configuration (the L1 and L2 genes).
  - Buffers are allocated to the exact minimum the mapping needs (Fig. 3(f)).
  - Fig. 4 summarizes the operators: Mutate-HW, Mutate-Map, and the others.
- **Hyperparameters:** mutation rate, crossover rate, elite ratio, and the ratio of population size to generations. They were set by a Bayesian-optimization search [7] (F. Nogueira's BayesianOptimization, footnote 3, p.5). Exact values are not stated.
- **Budget:** 40K samples for every algorithm; for DiGamma, population × generations ≤ 40K. This "takes about 20 mins of CPU-time" (Sec. V-A, p.4).
- **Objective:** minimum latency in all experiments; latency-area-product is also reported. Power, energy and EDP are possible objectives but not evaluated (Sec. V-A).
- **Constraint handling:** a design over the area budget gets a negative fitness (Sec. III-B, p.3).
- **Motivation:** the paper argues against a naive two-loop scheme with GAMMA as the inner loop. GAMMA needs "about 10 mins" per hardware point, so the nested search would need 1.6M samples and more than 1,600 hours (Sec. II-C, p.2).

## (e) Code availability
Stated in the paper: "This work is available at https://github.com/maestro-project/digamma" (footnote, p.1).

## (f) GPU / CPU numbers reported
None reported as performance comparisons. The only compute-cost numbers are search times:
- DiGamma takes about 20 minutes of CPU time for 40K samples (Sec. V-A, p.4).
- GAMMA takes about 10 minutes per hardware configuration (Sec. II-C, p.2).
- The CPU model and machine are not stated.

## Notes for the survey
- **Workloads:** 7 DNNs: MobileNetV2, ResNet18, ResNet50 and MnasNet (vision), BERT (language), DLRM and NCF (recommendation). Results are per model, under edge (0.2 mm²) and cloud (7.0 mm²) budgets. The metrics are latency and latency-area-product, normalized to CMA (Fig. 5) or to Compute-focused + GAMMA (Fig. 6).
- **What makes it a co-design baseline:** it optimizes hardware and mapping jointly under an area budget. The public repo plus MAESTRO makes it runnable.
- **Caveats:**
  - Results are only relative (normalized); the one exception is Fig. 7's absolute cycles and area.
  - The area model mixes Nangate 15nm logic with SAED32 SRAM.
  - DiGamma's GA hyperparameters are not listed.
  - The unit in Fig. 7's area column ("mm2") conflicts with the text.
- **Baselines are generic optimizers or the authors' own GAMMA.** It does not compare experimentally with other co-design tools such as HASCO, Interstellar, ConfuciuX or Timeloop's mapper, even though Fig. 1 lists them.
