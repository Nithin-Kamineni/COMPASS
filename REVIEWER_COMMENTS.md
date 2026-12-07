# COMPASS — ACM TODAES Major Revision: Reviewer Comments

> **Decision:** Major Revision (all three referees) · **Revised manuscript due: 21-Dec-2026** (extended; the original email said 01-Dec-2026)
> Revised paper and comments will be re-reviewed by the original reviewers.
> Reviewer text below is copied verbatim from the decision email; only the Outlook "safelinks" were replaced by the real URLs.

**Contents**
- [At a glance](#at-a-glance)
- [Comment tracker](#comment-tracker)
- [Editor's letter](#editors-letter)
- [Referee 1](#referee-1)
- [Referee 2](#referee-2)
- [Referee 3](#referee-3)
- [Referee 1 reference list (R1–R23)](#referee-1-reference-list-r1r23)

---

## At a glance

| | Referee 1 | Referee 2 | Referee 3 |
|---|---|---|---|
| Recommendation | Major Revision | Major Revision | Major Revision |
| Innovative ideas? | No | Yes | Yes |
| Sound, factual, accurate? | Yes | Yes | **No** |
| Contribution to DA (1–5) | 2 | 4 | 3 |
| Writing quality (1–5) | 3 | 4 | 3 |
| Presentation of ideas (1–5) | **1** | 3 | 2 |
| Appropriate references? | No | No | Yes |
| Treatment complete? | Yes | Yes | No |
| Copy editing needed | Heavy | Moderate | Light |

---

## Comment tracker

Use the IDs (e.g. `R3.1`) in the response letter.

**Tag legend** (shown next to every comment title): `[effort][code][status]`
- **Effort:** `[low]` · `[medium]` · `[high]` — how much work the change takes
- **Code:** `[no code]` = paper text / figures / response letter only · `[need code]` = needs code changes or new runs
- **Status:** `[✅]` done · `[❌]` not done yet

| ID | Tag | Reviewer's point (short) |
|---|---|---|
| [R1.1](#r11) | [medium][no code][❌] | Name "COMPASS" collides with [R12], [R13] |
| [R1.2](#r12) | [medium][no code][❌] | Missing citations on PIM/CIM compiler mapping & scheduling [R1]–[R20] |
| [R1.3](#r13) | [low][no code][❌] | Constrained GA is not new — cite/position vs [R21]–[R23] |
| [R1.4](#r14) | [low][no code][❌] | Hierarchical MIP decomposition (Sec. 3.1.3) = rolling horizon |
| [R1.5](#r15) | [low][no code][❌] | Sec. 4.4 baseline mislabeled: ref [5] is ARES, not PIM-DL [44] |
| [R1.6](#referee-1-additional-questions) | [medium][no code][❌] | No dedicated related-work section; novelty beyond combining methods unclear |
| [R2.1](#r21) | [high][need code][❌] | Idealistic architecture: no back-pressure, traffic, non-uniform PE access |
| [R2.2](#r22) | [medium][no code][❌] | Data-flow unclear: pipelining across layers? round trip to host per op? |
| [R2.3](#r23) | [medium][no code][❌] | How PyTorch is lowered through MLIR dialects; at which level optimization happens |
| [R2.4](#r24) | [high][need code][❌] | Only one cache level modeled; no global / disaggregated memory |
| [R2.5](#r25) | [high][need code][❌] | k and m tuned empirically on a fixed problem; need low-cost tuning heuristic + its cost |
| [R2.6](#r26) | [medium][need code][❌] | Ablations for GA population size and k-tournament |
| [R2.7](#r27) | [low][no code][❌] | SIMDRAM ISA and bank organization; channels; command interleaving |
| [R2.8](#r28) | [low][no code][❌] | Missing related work (ASPLOS'24 link); what MLIR infra is existing vs new |
| [R2.9](#r29) | [low][no code][❌] | Why is code not open-sourced? |
| [R3.1](#r31) | [high][need code][❌] | **MIP formulation incorrect** (Eq. 5 order, continuous vars, t=\|V\| bound, release before processed) |
| [R3.2](#r32) | [low][no code][❌] | Hardware capacity inconsistent: 4GB vs 2.12GB |
| [R3.3](#r33) | [high][need code][❌] | Eq. (25) energy omits filter-loading & intra-subarray transfers; same model everywhere |
| [R3.4](#r34) | [high][need code][❌] | 30.15% gain confounds mapper & scheduler; need matched factorial ablation |
| [R3.5](#r35) | [medium][need code][❌] | Method only formal for 2-D conv; BERT/U-Net coverage, fallback, accuracy |
| [R3.6](#r36) | [medium][need code][❌] | GA not reproducible: seeds, restarts, generations, mutation rate, stopping, selection, reporting |
| [R3.7](#r37) | [low][no code][❌] | Fig. 11 axis labels / caption inconsistent; "under 10 hours" vs 11-hour 32-bit |
| [R3.8](#r38) | [medium][need code][❌] | Pareto dominance overstated; Fig. 16 omits PIM-DL and OptiPIM |
| [AE](#editors-letter) | [medium][no code][❌] | Position the work w.r.t. R1's suggested works; answer R2 and R3 questions/errors |

---

## Editor's letter

> The ACM TODAES Editorial Board received the reviews on your submission to TODAES. The reviewers are in general agreement that the paper has potential technical contribution and should undergo major revisions due to fundamental concerns that should be completely cleared before it can be considered for publication in TODAES. We would like to note that failure in proper corrections and clarifications of the issues may make this paper rejected in the next review round.
>
> The paper appears to be missing several related works. Please position the works wrt to several of the works suggested by reviewer R1. Please take a look at the concrete questions and errors raised by all reviewers, in particular R2 and R3.

**Submit via** <http://mc.manuscriptcentral.com/todaes> → *Revised Manuscripts* → title of this manuscript.

**Files to upload**

1. The correctly formatted revised Manuscript (pdf or ps). File Type Designation: "Manuscript." (ACM format: <http://www.acm.org/pubs/submissions/submission.htm>)
2. Revision Comments (pdf or ps) that detail the changes you made to the paper in response to reviewers comments.
3. An additional copy of the revised manuscript with highlighted changes made in response to reviewer comments.

All files should be anonymized unless the paper is a conference extension.

Your revised manuscript is due on 01-Dec-2026. **[Deadline since extended to 21-Dec-2026.]** You may request to reject this paper and resubmit the revised version as a new paper if you need longer than six weeks to make the necessary revisions.

— Prof. Jiang Hu, Editor-in-Chief, TODAES

---

## Referee 1

**Recommendation:** Needs Major Revision (revised paper will be sent out for re-review)

### Comments

<a id="r11"></a>
**1. Name collides with existing works:** [medium][no code][❌]

The name of the proposed framework, COMPASS, collides with two recent PIM related
papers using a similar name. See [R12, R13]

<a id="r12"></a>
**2. Missing citations:** [medium][no code][❌]

The paper does not cite several closely related recent works on compiler-driven
mapping and scheduling for PIM/CIM (compute-in-memory) accelerators. See [R1] to [R20].

<a id="r13"></a>
**3. Usage of constrained genetic algorithm is not new:** [low][no code][❌]

COMPASS's algorithm-level method (Sec. 3.2.2) encodes a mapping as an chromosome, discards candidates that violate the hard mapping
constraints, scores the remaining legal candidates with an
energy model, and evolves the population via mutation
with restarts to avoid local optima. The "chromosome
encoding + hard-constraint feasibility filtering + resource-aware fitness +
evolutionary refinement" formulation is not new; it is standard practice in the
broader constrained-GA-for-hardware-mapping literature, e.g.:

- [R21, R23] Extends a GA task apper specifically to minimize memory/storage
  requirement while keeping mappings schedulable,
  discarding infeasible chromosomes.

- [R22] Same domain as COMPASS (DNN-to-
  accelerator mapping): encodes the mapping as a chromosome and evaluates
  a multi-objective fitness (energy, latency, area) with penalty-based
  constraint handling. COMPASS's own multi-objective extension uses same idea.

None of them are cited in the paper.

<a id="r14"></a>
**4. Hierarchical MIP decomposition (Sec. 3.1.3) is not new:** [low][no code][❌]

The scheme in Sec. 3.1.3, splitting the netlist into P subproblems, solve
each with MIP, overlap consecutive subproblems by only fixing a fraction
of each window, and coarsen the granularity of the unfixed look-ahead
region, is a standard OR technique known as rolling horizon.

<a id="r15"></a>
**5. minor: Baseline mislabeled in Section 4.4:** [low][no code][❌]

"Search-Based Mapping [5]. The PIM-DL [5] method performs mapping by
enumerating..." — ref [5] is ARES (Cui et al. 2023), not PIM-DL (which is
correctly cited as [44] everywhere else in the paper). Looks like a
copy-paste error.

*(References [R1]–[R23] are listed [at the end of this file](#referee-1-reference-list-r1r23).)*

### Referee 1 additional questions

| Question | Answer |
|---|---|
| Review's recommendation for paper type | Full length technical paper |
| Should this paper be considered for a best paper award? | No |
| Does this paper present innovative ideas or material? | No |
| In what ways does this paper advance the field? | The paper addresses an important problem in PIM systems, where inefficient mapping and scheduling can increase storage requirements and data movement. However, similar problems have been studied in earlier works (see Comments to the Author). The paper does not clearly explain what is new beyond applying and combining existing methods. It also lacks a dedicated related-work section and omits several relevant studies. |
| Is the information in the paper sound, factual, and accurate? | Yes |
| Contribution to the body of knowledge in DA (none=1, very important=5) | 2 |
| What are the major contributions of the paper? | The paper presents COMPASS, a compiler framework that combines logic-level scheduling with algorithm-level mapping for PIM systems. The logic-level scheduler uses MIP to minimize intermediate storage for in-memory arithmetic, with hierarchical decomposition to handle large netlists. The mapper uses constrained genetic search to assign DNN kernels to PIM resources, primarily targeting energy efficiency while accounting for latency and utilization. The two levels are linked through the available rows in each subarray, reducing intermediate storage leaves more space for mapped data. |
| Overall quality of the writing (very poor=1, excellent=5) | 3 |
| How well the ideas are presented (very difficult=1, very easy=5) | 1 |
| Does this paper cite and use appropriate references? | No |
| If not, what important references are missing? | The paper does not cite several closely related recent works on compiler-driven mapping and scheduling for PIM/CIM (compute-in-memory) accelerators. See [R1] to [R20]. |
| Should anything be deleted from or condensed in the paper? | No |
| Is the treatment of the subject complete? | Yes |
| Amount of copy editing needed | Heavy |
| Of potential interest to developers and engineers? | Maybe |

---

## Referee 2

**Recommendation:** Needs Major Revision (revised paper will be sent out for re-review)

### Comments

In this paper, the authors formulate the assignment of AI kernels to PIM resources as an optimization problem and solve it using a constrained genetic search algorithm to optimize system performance. Building upon MLIR, they demonstrate that their approach reduces intermediate memory requirements and energy efficiency by >30%.

I have the following comments:

<a id="r21"></a>
**1. Idealistic PIM architecture and topology:** [high][need code][❌]

The authors implementation appears to be dependent on an idealistic underlying PIM architecture and topology/physical layout.  For example, when determining performance objectives, the latency for data transfer from the host to the PEs and for computation does not account for back-pressure, communication traffic, and PEs with non-uniform (placement-dependent) access times.

<a id="r22"></a>
**2. Data-flow is unclear (pipelining vs. host round trips):** [medium][no code][❌]

The exact data-flow is unclear to me. One would reason, if there are a sequence of convolutional layers, execution would be pipelined and mapping/placing sequences of operators closer to each other would result in better performance. Isi t assumed for each operation, a round trip to the host is performed?

<a id="r23"></a>
**3. MLIR lowering path and optimization level are unclear:** [medium][no code][❌]

I don't get a good feel of exactly how the authors lower a PyTorch model through various MLIR dialects and at what exact level of abstraction, the optimization is performed.

<a id="r24"></a>
**4. Only one memory/cache level is modeled:** [high][need code][❌]

Along these lines, it appears the authors only model one level of cache, e.g., there is no notion of global and dis-aggregated memory in the system or different cache levels? If so, this a major oversimplification of a realistic system.

<a id="r25"></a>
**5. Empirical k and m tuning is misleading; tuning cost not counted:** [high][need code][❌]

I assume the k and m were determined empirically using a fixed problem, with a fixed number of constraints? If this is indeed the case, it is misleading to take the result of this then only consider the solving time with the optimal empirical values of k and m. I think what would make more sense is to develop a set of heuristics to tune these parameters at low cost for different problem sets, and to account for this cost.

<a id="r26"></a>
**6. Missing ablations for GA population size and k-tournament:** [medium][need code][❌]

When performing the genetic-based search optimization, the authors introduce two other hyper-parameters, the population size and the k-tournament value, which appear to be determined empirically. While understandable, ablations should be performed for each.

<a id="r27"></a>
**7. SIMDRAM ISA, bank organization and channels not described:** [low][no code][❌]

For the SIM-DRAM architecture, the ISA and bank organization was not made clear. Were multiple independent channels considered? Where commands interleaved?

<a id="r28"></a>
**8. Missing related work; existing vs. new MLIR infrastructure unclear:** [low][no code][❌]

I do feel some related work is inadequately cited, e.g., <https://dl.acm.org/doi/abs/10.1145/3622781.3674189>, and it is unclear what of the existing MLIR infrastructure is open-sourced/existing versus developed for the paper.

<a id="r29"></a>
**9. Code is not open-sourced:** [low][no code][❌]

Is there any reason the codes are not open sourced?

### Referee 2 additional questions

| Question | Answer |
|---|---|
| Review's recommendation for paper type | Full length technical paper |
| Should this paper be considered for a best paper award? | No |
| Does this paper present innovative ideas or material? | Yes |
| In what ways does this paper advance the field? | It presents a novel collection of existing optimization approaches to a relevant problem. |
| Is the information in the paper sound, factual, and accurate? | Yes |
| Contribution to the body of knowledge in DA (none=1, very important=5) | 4 |
| What are the major contributions of the paper? | It presents a novel collection of existing optimization approaches to a relevant problem. |
| Overall quality of the writing (very poor=1, excellent=5) | 4 |
| How well the ideas are presented (very difficult=1, very easy=5) | 3 |
| Does this paper cite and use appropriate references? | No |
| If not, what important references are missing? | Some key references are missing - I suggested one. |
| Should anything be deleted from or condensed in the paper? | No |
| Is the treatment of the subject complete? | Yes |
| Amount of copy editing needed | Moderate |
| Of potential interest to developers and engineers? | Yes |

---

## Referee 3

**Recommendation:** Needs Major Revision (revised paper will be sent out for re-review)

### Comments

<a id="r31"></a>
**1. MIP formulation is incorrect:** [high][need code][❌]

The stated MIP is incorrect. 1) In equation 5, the difference is written in the wrong order, causing the number of processed nodes to decrease rather than increase. 2) Decision variables are defined continuous instead of discrete 0, 1. 3) The index out of bound is not taken care of, when t = |V|.  4) Nothing prevents a node (especially a sink node) from being released before it has been processed.

<a id="r32"></a>
**2. Hardware capacity is inconsistent (4GB vs. 2.12GB):** [low][no code][❌]

The hardware capacity is inconsistent (4GB instead of 2.12GB) : An unstated two-bit factor may exist, please mention it (Sorry if I missed it, double checked though). This must be resolved because capacity drives feasibility, utilization, and energy.

<a id="r33"></a>
**3. Energy model (Eq. 25) is incomplete and not used consistently:** [high][need code][❌]

Eq. (25) counts only input/output transfers and compute energy. It omits filter-loading and intra-subarray transfers. Yet Table 4 and Fig. 13 report both costs. Please clarify which energy model the GA optimizes, and use the same complete model for optimization, evaluation, and all baselines.

<a id="r34"></a>
**4. 30.15% gain confounds mapper and scheduler effects:** [high][need code][❌]

The claimed 30.15% gain confounds mapper and scheduler effects. Section 4.5 fixes the COMPASS schedule for all mappers. Section 4.6 instead gives COMPASS MIP scheduling and baselines CONE scheduling. A matched factorial ablation is necessary.

<a id="r35"></a>
**5. Method formalized only for 2-D convolution, yet BERT/U-Net results claimed:** [medium][need code][❌]

The method is formally described only for 2-D convolution. Yet the paper claims end-to-end BERT and U-Net results. It does not state operator coverage, fallback execution, inter-layer traffic, numerical accuracy, or model correctness.

<a id="r36"></a>
**6. GA is not reproducible (settings missing):** [medium][need code][❌]

The GA is not reproducible. Key settings are absent: seed count, restarts, generations, mutation rate, stopping rule, selection policy, and reporting policy.

<a id="r37"></a>
**7. Fig. 11 labels, caption and runtime claim are inconsistent:** [low][no code][❌]

Fig. 11 is inconsistent. Both x-axes say "Addition Resolution," while the caption claims one panel is multiplication. Its "under 10 hours" statement also conflicts with the reported 11-hour 32-bit result.

<a id="r38"></a>
**8. Pareto dominance is overstated; Fig. 16 omits baselines:** [medium][need code][❌]

The claimed Pareto dominance is overstated. Fig. 16 omits PIM-DL and OptiPIM. A weighted-sum GA gives an empirical frontier, not a proven Pareto-optimal boundary.

### Referee 3 additional questions

| Question | Answer |
|---|---|
| Review's recommendation for paper type | Full length technical paper |
| Should this paper be considered for a best paper award? | No |
| Does this paper present innovative ideas or material? | Yes |
| In what ways does this paper advance the field? | The problem is relevant. The two-level coupling of scheduling and PIM mapping is promising. The paper also attempts broad evaluation across two PIM styles. |
| Is the information in the paper sound, factual, and accurate? | No |
| If not, please explain why. | See comments to the authors. |
| Contribution to the body of knowledge in DA (none=1, very important=5) | 3 |
| What are the major contributions of the paper? | - COMPASS a compiler-based framework for mapping AI workloads into PIM systems.<br>- A MIP based scheduling formulation to reduce peak intermediate storage.<br>- A genetic mapper that selects tiling, ordering, and PIM resource allocation.<br>- All connected with an MLIR Workflow. |
| Overall quality of the writing (very poor=1, excellent=5) | 3 |
| How well the ideas are presented (very difficult=1, very easy=5) | 2 |
| Does this paper cite and use appropriate references? | Yes |
| Should anything be deleted from or condensed in the paper? | No |
| Is the treatment of the subject complete? | No |
| Amount of copy editing needed | Light |
| Of potential interest to developers and engineers? | Yes |

---

## Referee 1 reference list (R1–R23)

R1 gave the references twice (a short list and a detailed list with authors and DOIs); both are merged here.

**Compiler-driven mapping / scheduling for PIM/CIM — "See [R1] to [R20]"**

| Ref | Authors | Title | Venue / Year | Link |
|---|---|---|---|---|
| R1 | Bo Mai, Jin Wang, Zhen Zhai, Liang Zhang, Yufu Zhang, Longyang Lin | CIMWise: An IREE-based End-to-End AI Compiler with Auto-Tuning for CIM Processors | ICCAD 2025 | [doi](https://doi.org/10.1109/ICCAD66269.2025.11240989) |
| R2 | Xiaolin He, Cenlin Duan, Yingjie Qi, Xiao Ma, Jianlei Yang | MIREDO: MIP-Driven Resource-Efficient Dataflow Optimization for Computing-in-Memory Accelerator | ASP-DAC 2026 | [doi](https://doi.org/10.1109/ASP-DAC66049.2026.11420477) |
| R3 | Xinmo Li, Weidong Yang, Naifeng Jing, Qin Wang, Zhigang Mao, Weiguang Sheng | HARMONY: A Hardware-Aware Mapping and Optimizing Framework for Computing-in-Memory Accelerators | IEEE TCAD vol. 45, no. 8, pp. 3572-3585, 2026 | [doi](https://doi.org/10.1109/TCAD.2025.3641044) |
| R4 | Ziqian Zhu, Yifei Zhou, Jinsen Zhu, Yuxuan Wang, Hongbing Pan | PIMapping: A Tile-Level Dataflow Optimization Framework for PIM Architecture | IEEE TCAD vol. 45, no. 6, pp. 2569-2582, 2026 | [doi](https://doi.org/10.1109/TCAD.2025.3621513) |
| R5 | Jin Wang, Yufu Zhang, Longyang Lin | TriCIM: A General CIM-Capacity-Aware Framework for Optimizing Model, Layer, and Tile-Stationary Dataflows in CIM Accelerators | IEEE TVLSI vol. 34, no. 7, pp. 2187-2200, 2026 | [doi](https://doi.org/10.1109/TVLSI.2026.3688907) |
| R6 | Wanqian Li, Xiaotian Sun, Xinyu Wang, Lei Wang, Yinhe Han, Xiaoming Chen | PIMSYN: Synthesizing Processing-in-Memory CNN Accelerators | DATE 2024 | [doi](https://doi.org/10.23919/DATE58400.2024.10546740) |
| R7 | Yu Zhu, Zhenhua Zhu, Guohao Dai, Fengbin Tu, Hanbo Sun, Kwang-Ting Cheng, Huazhong Yang, Yu Wang | PIM-HLS: An Automatic Hardware Generation Tool for Heterogeneous Processing-In-Memory-based Neural Network Accelerators | DAC 2023 | [doi](https://doi.org/10.1109/DAC56929.2023.10247755) |
| R8 | Minxuan Zhou, Xuan Wang, Tajana Rosing | OverlaPIM: Overlap Optimization for Processing In-Memory Neural Network Acceleration | DATE 2023 | [doi](https://doi.org/10.23919/DATE56975.2023.10137223) |
| R9 | Xuan Wang, Minxuan Zhou, Tajana Rosing | Fast-OverlaPIM: A Fast Overlap-Driven Mapping Framework for Processing In-Memory Neural Network Acceleration | IEEE TCAD vol. 44, no. 1, pp. 130-143, 2025 | [doi](https://doi.org/10.1109/TCAD.2024.3426308) |
| R10 | Rebecca Pelke, Jose Cubero-Cascante, Nils Bosbach, Felix Staudigl, Rainer Leupers, Jan Moritz Joseph | CLSA-CIM: A Cross-Layer Scheduling Approach for Computing-in-Memory Architectures | DATE 2024 | [doi](https://doi.org/10.23919/DATE58400.2024.10546668) |
| R11 | Yunping Zhao, Sheng Ma, Jianmin Zhang, Tiejun Li, Yuhua Tang | HiSo: Co-optimizing the Intra-layer and Inter-layer Scheduling Schemes with the Hybrid Data Flow for PIM Architectures | ACM TACO vol. 22, no. 4, Article 158, 2025 | [doi](https://doi.org/10.1145/3772286) |
| R12 | Jihoon Park, Jeongin Choe, Dohyun Kim, Jae-Joon Kim | COMPASS: A Compiler Framework for Resource-Constrained Crossbar-Array Based In-Memory Deep Learning Accelerators | arXiv 2025 — *(see naming collision, point 2)* | [arXiv](https://arxiv.org/abs/2501.06780) |
| R13 | Seunghyuk Yu, Hyeonu Kim, Kyoungho Jeun, Sunyoung Hwang, Seongmin Cho, Eojin Lee | ComPASS: A Compatible PIM Protocol Architecture and Scheduling Solution for Processor-PIM Collaboration | MICRO 2025 — *(see naming collision, point 2)* | [doi](https://doi.org/10.1145/3725843.3756017) |
| R14 | Xin Gao, Hongyue Wang, Yiyan Chen, Yuhao Zhang, Zhaoyan Shen, Lei Ju | Static Scheduling of Weight Programming for DNN Acceleration with Resource Constrained PIM | ACM TECS vol. 23, no. 6, Article 89, 2024 | [doi](https://doi.org/10.1145/3615657) |
| R15 | Dawen Xu, Cheng Chu, Cheng Liu, Ying Wang, Xianzhong Zhou, Lei Zhang, Huaguo Liang, Huawei Li | Multi-task Scheduling for PIM-based Heterogeneous Computing System | GLSVLSI 2020 | [doi](https://doi.org/10.1145/3386263.3406946) |
| R16 | Xinyu Chen, Zhongle Xie, Huan Li, Ke Chen, Lidan Shou, Dawei Jiang, Gang Chen | PimShare: Scheduling for Multi-DNN Inference on Processing-in-Memory Accelerated Edge Server | IEEE TCAD vol. 45, no. 8, pp. 3957-3970, 2026 | [doi](https://doi.org/10.1109/TCAD.2025.3641876) |
| R17 | Shunchen Shi, Xueqi Li, Zhaowu Pan, Peiheng Zhang, Ninghui Sun | CoPIM: A Collaborative Scheduling Framework for Commodity Processing-in-memory Systems | ICCD 2024 | [doi](https://doi.org/10.1109/ICCD63220.2024.00018) |
| R18 | Mengyuan Liu, Junpeng Wang, Song Chen | A Fine-grained Workload Orchestration Framework for Processing-in-Memory Architecture | ISCAS 2026 | [doi](https://doi.org/10.1109/ISCAS66217.2026.11563020) |
| R19 | Yu Huang, Long Zheng, Pengcheng Yao, Jieshan Zhao, Xiaofei Liao, Hai Jin, Jingling Xue | A Heterogeneous PIM Hardware-Software Co-Design for Energy-Efficient Graph Processing | IPDPS 2020 | [doi](https://doi.org/10.1109/IPDPS47924.2020.00076) |
| R20 | Milad Tanavardi Nasab, Abdolah Amirany, Mohammad Hossein Moaiyeri, Kian Jafari | Process-in-Memory realized by nonvolatile Task-Scheduling and Resource-Sharing XNOR-Net hardware Accelerator architectures | AEU – Int. J. Electronics and Communications vol. 178, Article 155284, 2024 | [doi](https://doi.org/10.1016/j.aeue.2024.155284) |

**Constrained GA for hardware mapping — comment 3 (no DOIs given by the reviewer)**

| Ref | Authors | Title | Venue / Year |
|---|---|---|---|
| R21 | Still and Indrusiak | Memory-Aware Genetic Algorithms for Task Mapping on Hard Real-Time Networks-on-Chip | Euromicro PDP 2018 |
| R22 | Russo, Palesi, Monteleone, Patti, Ascia, and Catania | MEDEA: A Multi-objective Evolutionary Approach to DNN Hardware Mapping | DATE 2022 |
| R23 | Kim and Ha | Energy-Aware Scenario-Based Mapping of Deep Learning Applications Onto Heterogeneous Processors Under Real-Time Constraints | IEEE Transactions on Computers, vol. 72, no. 6, 2023 |

**Referee 2's suggested reference:** <https://dl.acm.org/doi/abs/10.1145/3622781.3674189>
