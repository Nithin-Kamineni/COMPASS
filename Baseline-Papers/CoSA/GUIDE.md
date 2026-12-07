# GUIDE — CoSA

*Per-paper cheat sheet. The general rules for explaining are in the root `CLAUDE.md`.*

## Paper facts
- **PDF:** `CoSA/CoSA.pdf` (arXiv version, 2105.01898v1, 5 May 2021).
- **Title:** *CoSA: Scheduling by Constrained Optimization for Spatial Accelerators.*
- **Authors:** Qijing Huang, Minwoo Kang, Grace Dinh, Thomas Norell, James Demmel, John Wawrzynek, Yakun Sophia Shao (UC Berkeley); Aravind Kalaiah (Facebook).
- **Venue:** ISCA '21 (48th International Symposium on Computer Architecture, virtual), pp. 554–566. The arXiv PDF itself prints no venue or DOI; venue, pages and DOI [10.1109/ISCA52012.2021.00050](https://doi.org/10.1109/ISCA52012.2021.00050) are taken from OptiPIM's reference [23]. arXiv: [2105.01898](https://arxiv.org/abs/2105.01898).
- **Code:** the PDF gives **no code link**. A public repository `github.com/ucb-bar/cosa` is commonly associated with this paper, but the paper does not cite it; check it before quoting it.
- **Text copy:** `CoSA/paper_text.txt` (PyMuPDF). Running text is clean. Math is **badly garbled**: hats on Util/Comp/Traf become a separate `ˆ`, Π/Σ limits are split onto separate lines, and the if/else of Eq. 1 is broken up. Table III and Table IV lose all their checkmarks (they become blank or `` characters), so the A and B matrices **cannot be read from the text**. Every formula below was checked against rendered page images of the PDF.
- **Page numbers:** 13 pages. The printed page number equals the PDF page number. Body pp. 1–11 (Conclusion and acknowledgements on p. 11), references pp. 12–13. No appendix.
- **Figures:** `CoSA/Figures/Figure_01.png` … `Figure_11.png`, each with its caption. Listing 1 (the example loop nest, p. 3) sits next to Fig 2 and is **not** in `Figure_02.png`; it is reproduced as text below. Tables I–VI are not saved as images; Tables III–IV are transcribed below from the PDF.

## The paper in plain words (cheat sheet)

**The problem.** A DNN accelerator (an "ASIC" with a grid of processing elements, PEs, and several buffer levels) must be told how to run each layer: how to cut the loops into tiles for each buffer (**tiling**), in what order to run the loops (**permutation**), and which loops run in parallel across PEs or MAC units (**spatial mapping**). This plan is a **schedule** (the paper's word; others say "mapping"). There can be billions of them (§II-A).

**Why it matters (§II-A, Figs 1, 3, 4).** For one ResNet-50 layer (3×3, 256 in/out channels, 14×14 output), half of randomly sampled tilings break buffer limits. Among 40K valid ones, the best is **7.2×** faster than the worst (Fig 1). Changing only the loop order gives **1.7×** (Fig 3). Changing only the spatial mapping gives **4.3×** (Fig 4).

**Why existing tools fall short (§II-B).** Brute-force tools (Timeloop, dMazeRunner, Interstellar, Marvel, Triton) search with a cheap cost model and are slow on big hardware. Feedback tools (AutoTVM, Halide, FlexFlow, Gamma, Mind Mappings) need lots of training measurements. Polyhedral tools take tile sizes as input, so they cannot choose them together with loop order.

**The key idea (§III).** Write the whole schedule as a **mixed-integer program (MIP)** and let a solver (Gurobi) pick it in one shot.
1. Split every loop bound into its **prime factors**. Each prime factor gets exactly one "configuration": a memory level, spatial or temporal, and a rank in the loop order (§III-B1).
2. Encode this as a **binary matrix X** (one-hot choices).
3. Products of factors (tile sizes, PE counts) are made **linear by taking logs**: log(product) = sum of logs.
4. Constraints: buffer capacity (Eq. 1–2), spatial resources (Eq. 3–4).
5. Objective: weighted sum of **utilization**, **compute** and **traffic** terms (Eq. 5–12).

**The X matrix (Table III), the example layer R=3, S=1, P=1, Q=1, C=1, K=4, N=3:**
```
 prime factors per dim j:  R:[3]  S:[1]  P:[1]  Q:[1]  C:[1]  K:[2,2]  N:[3]
 columns = (dimension j, prime factor n, k in {s, t})
 rows    = memory level i;  the "permutation level" (GlobalBuf in the example)
           is split into rank rows O_0 ... O_Z (O_0 = innermost loop)

                R=3      K=4 (2)   K=4 (2)   N=3
                s  t     s  t      s  t      s  t
 InputBuf       .  .     X  .      .  .      .  .
 GlobalBuf O_1  .  .     .  .      .  .      .  X     <- N=3 temporal, rank 1
 GlobalBuf O_2  .  .     .  .      X  .      .  .     <- K's 2nd factor spatial
 GlobalBuf O_Z  X  .     .  .      .  .      .  .     <- R=3 spatial
```
(Read off the PDF's Table III. Both K factors are spatial, as the caption says.)

**Listing 1 (p. 3): a schedule as a loop nest, layer R=S=3, P=Q=28, C=8, K=4, N=3.**
```
// DRAM level
for q2 = [0:2)
 // Global Buffer level
 for p2 = [0:7)
  for q1 = [0:7)
   for n0 = [0:3)
    spatial_for r0 = [0:3)
     spatial_for k1 = [0:2)
      // Input Buffer level
      spatial_for k0 = [0:2)
       // Weight Buffer level
       for c1 = [0:2)
        for p1 = [0:2)
         // Accumulation Buffer level
         for s0 = [0:3)
          for p0 = [0:2)
           spatial_for c0 = [0:8)
            // Register
            for q0 = [0:2)
```

**The constant matrices (Table IV), transcribed from the PDF image:**
```
 A (dimension j  x tensor v)            B (memory level i x tensor v)
        W    IA   OA                              W    IA   OA
  R     ✓    -                         Register   ✓    ✓    ✓
  S     ✓    -                         AccBuf               ✓
  P          ✓    ✓                    WBuf       ✓
  Q          ✓    ✓                    InputBuf        ✓
  C     ✓    ✓                         GlobalBuf  ✓    ✓
  K     ✓         ✓                    DRAM       ✓    ✓    ✓
  N          ✓    ✓
```
Note the **"-"** (not a check, not blank) for R, S vs. input IA. The text does not explain it.

**The target hardware (Table V, "Simba-like", §IV-C):**
```
          DRAM
            |
     Global Buffer 128 KB  (holds W and IA per matrix B)
            |
   4x4 mesh NoC, wormhole routers, 64-bit flits, X-Y routing, multicast
            |
   PE (x16):  Input Buf 8 KB | Weight Buf 32 KB | Accum Buf 3 KB
              64 MACs, 64 B registers
   8-bit weights/inputs, 24-bit partial sums
```

**Key ideas by section:**
- **§II, Table I:** Survey of schedulers by search type (brute-force, feedback, constrained optimization). CoSA is the only MIP one listed.
- **§III-A:** Workload = 7-loop nest R, S, P, Q, C, K, N (Fig 2). Matrix multiply fits too. Target = PE array + NoC + multi-level memory.
- **§III-B:** Variables (X) and constants (A, B), Tables II–IV.
- **§III-C:** Constraints, Eq. 1–4.
- **§III-D:** Objectives, Eq. 5–12. Fig 5 shows how A decides multicast / unicast / reduction traffic.
- **§III-E (limits):** dense CNNs only, no sparsity. Best for deterministic hardware with software-managed scratchpads.
- **§IV:** Two evaluation platforms: Timeloop (latency + energy, assumes perfect double buffering) and the authors' cycle-exact NoC simulator (Matchlib SystemC routers, 2-D mesh, X-Y routing, DRAMSim2).
- **§V-A, Table VI:** time to solution.
- **§V-B, Figs 6–9:** Timeloop speed, energy, objective breakdown, other hardware sizes.
- **§V-C, Fig 10:** NoC simulator speed.
- **§V-D, Fig 11:** GPU (NVIDIA K80) vs. TVM.

**Results (numbers from the paper):**
- **Time to solution (Table VI, §V-A):** CoSA 4.2 s/layer, 1 sample, 1 evaluation. Random 4.6 s, 20K samples, 5 valid. Timeloop Hybrid 379.9 s, 67M samples, 16K+ evaluations. So CoSA is >90× faster than Hybrid and 1.1× faster than Random.
- **Timeloop latency (Fig 6, §V-B1):** geomean speedup over Random: CoSA **5.2×**, Hybrid 3.5×. CoSA vs. Hybrid = **1.5×**. A 2× longer Hybrid search (32K valid schedules) improves latency only 7.5%.
- **Timeloop energy (Fig 7, §V-B2):** geomean improvement over Random: CoSA 3.3×, Hybrid 2.7×. CoSA is **22%** more energy-efficient than the best Hybrid result. The traffic objective is the one used for energy.
- **Objective breakdown (Fig 8, §V-B3):** on ResNet-50 layer 3_7_512_512_1, CoSA has the lowest value of every term and of the total. Its schedule runs 7× faster there.
- **Other hardware (Fig 9, §V-B4):** 8×8 PEs (4× PEs, 2× NoC and DRAM bandwidth): CoSA 4.4×, Hybrid 4.0× over Random (CoSA/Hybrid = 1.1×). Larger buffers (local 2×, global 8×): CoSA 5.7×, Hybrid 4.1× (1.4×).
- **NoC simulator (Fig 10, §V-C):** CoSA **3.3×** over Random and **2.5×** over Hybrid (Hybrid = 1.3×). FC layers show little difference (DRAM-bound).
- **GPU (Fig 11, §V-D):** 1.10× geomean over TVM (XGBoost tuner, 50 trials) on ResNet-50; time to solution 0.02 s vs. 50 s per layer (2,500×).
- **Abstract/Conclusion headline:** "up to 2.5×" speedup, 22% better energy, 90× shorter time to solution.

## Figure / table guide
Figure images: `Figures/Figure_NN.png`. Tables: text copy or the transcriptions above.

| Item | Where | What it shows |
|---|---|---|
| Fig 1 | §II-A, p.2 | Histogram of latency (MCycles) for 40K valid schedules of one ResNet-50 layer. Clusters near 0.5, 0.7, 1.3, 2.3 MCycles and a "3+" bar |
| Table I | §II-B, p.2 | Scheduler list by search method: brute-force, feedback-based, constrained optimization (CoSA = MIP) |
| Fig 2 | §II, p.3 | Left: DNN layer (inputs W×H×C, weights R×S×C×K, outputs P×Q×K; W=(P−1)·Stride+R). Middle: 4×4 PE mesh with routers, DRAM, global buffer. Right: one PE (input, weight, accumulation buffers, MULT array, adder tree). Bottom: CoSA = variables + constraints + objectives → schedule |
| Listing 1 | §III-A3, p.3 | Example schedule as a loop nest (copied above). Not in Figure_02.png |
| Fig 3 | §III-A3, p.4 | Latency of six loop orders (CKP…PKC) at the global buffer, layer R=S=3, P=Q=8, C=32, K=1024. PCK/PKC ≈0.21 vs. ≈0.36 MCycles |
| Fig 4 | §III-A3, p.4 | Latency of 23 spatial/temporal splits on 16 PEs, layer R=S=1, P=Q=16, C=256, K=1024. Worst s:(none) ≈1.7, best s:P2C4K2 ≈0.4 MCycles |
| Table II | §III-B, p.4 | Notation: X (schedule), A (dim→tensor), B (level→tensor); indices i (level), j (dim), n (prime factor), k (s/t), z (permutation rank), v (tensor) |
| Table III | §III-B1, p.5 | Example X matrix (transcribed above) |
| Table IV | §III-B2, p.5 | Constant matrices A and B (transcribed above) |
| Fig 5 | §III-D3, p.7 | Traffic patterns on the 4×4 mesh: (a) P spatial → weight multicast (A_P,W=0); (b) C spatial → weight unicast (A_C,W=1); (c) C spatial → output reduction (A_C,OA=0); (d) P spatial → output unicast (A_P,OA=1) |
| Table V | §IV-C, p.8 | Baseline Simba-like architecture (drawn above) |
| Table VI | §V-A, p.8 | Time to solution: runtime, samples, evaluations per layer |
| Fig 6 | §V-B1, p.9 | Timeloop speedup over Random per layer for AlexNet, ResNet-50, ResNeXt-50, DeepBench; OVERALL 1.0 / 3.5 / 5.2. Labels R_P_C_K_Stride; numbers in boxes are clipped bars above 10 |
| Fig 7 | §V-B2, p.9 | Timeloop energy improvement over Random per network; geomean 1.0 / 2.7 / 3.3 |
| Fig 8 | §V-B3, p.9 | Bars of −w_U·Util, w_C·Comp, w_T·Traf and Total for one layer. CoSA lowest on all. Roughly: Comp ≈170–190, Traf ≈50–60, Total ≈185–220 (read off the bars) |
| Fig 9 | §V-B4, p.10 | Timeloop speedup on (a) 8×8 PEs: 1.0/4.0/4.4; (b) larger buffers: 1.0/4.1/5.7 |
| Fig 10 | §V-C, p.10 | NoC-simulator speedup over Random per layer; OVERALL 1.0 / 1.3 / 3.3. Boxed numbers are clipped bars above 5 |
| Fig 11 | §V-D, p.11 | K80 GPU speedup over TVM per ResNet-50 layer; geomean 1.0 / 1.2 (text says 1.10×) |

**Method names in results:** `CoSA` = this paper's MIP scheduler. `Random` = random sampling until 5 valid schedules are found; the best of 5 is kept (§IV-B). `Timeloop Hybrid` = Timeloop's mapper: random tiling factorization, prune redundant loop orders, linear search of the pruned subspace; 32 threads, each stops after 500 consecutive valid but non-improving mappings (§IV-B). `TVM` = TVM with XGBoost tuner, 50 trials/layer (§V-D). Workloads: AlexNet, ResNet-50, ResNeXt-50 (32x4d), DeepBench (OCR and face recognition). 8-bit inputs/weights, 24-bit partial sums. Dimensions are **not** padded (§IV-C).

## Facts our revision needs

*Context: the COMPASS "ASIC/CoSA" baseline = our GA with the CoSA cost (no PIM layout or reuse terms), optimizing CoSA's objective. Everything below is from the PDF pages (checked as images). Items marked **AMBIGUOUS** are not settled by the paper; they are listed, not resolved.*

### 1. Indices and constants (§III-B, Tables II–IV)
- **j** = layer dimension, 7 of them: R, S, P, Q, C, K, N (sums run "j = 0 … 6").
- **n** = index of a prime factor of dimension j; **N_j** = number of prime factors of dimension j. `prime_factor_{j,n}` is that factor's value.
- **k** = spatial or temporal. From Eq. 4 and Eq. 6: **k = 0 is spatial, k = 1 is temporal.**
- **i** = memory level (Table IV order: Register, AccBuf, WBuf, InputBuf, GlobalBuf, DRAM). **I** is used both as "the level being constrained" (Eq. 1–4, 8) and as an upper sum limit (Eq. 5–7).
- **z** = permutation rank O_0 … O_Z at "the memory level of interest"; O_0 = innermost loop. **Z** = number of valid permutation levels. Only one prime factor per rank (text, no equation number). Enough rank slots are reserved for all prime factors at all levels; not all are filled (§III-B1).
- **v** = data tensor: W, IA, OA (sums run v = 0 … 2).
- **A_{j,v}** = 1 if dimension j indexes tensor v (Table IV left). **B_{I,v}** = 1 if level I can store tensor v (Table IV right).
- **M_{I,v}** = capacity of buffer I for tensor v. **S_I** = number of spatial resources at level I. **precision_v** = datatype size of tensor v.

### 2. Decision variables (§III-B1)
- **X_{(j,n),i,k} ∈ {0,1}.** Four axes: dimension j, prime factor n, spatial/temporal k, memory-and-permutation level i. "Each prime factor has exactly one scheduling configuration" = (memory level, permutation rank, spatial-or-temporal).
- Tiling = which level each prime factor goes to. Spatial mapping = k column. Permutation = which rank row O_z (only at the level(s) given rank rows; in Table III that is GlobalBuf).
- Large prime bounds "can" be padded (§III-B1), but the experiments do **not** pad (§IV-C).
- **Y_{v,z}** — auxiliary traffic-iteration variable (Eq. 9), per tensor v and rank z.

### 3. Constraints (§III-C)
- **Eq. 1 — buffer utilization of level I (tile size, product form):**
  `∏_{i=0}^{I−1} ∏_{j=0..6, n=0..N_j} ∏_{k=0}^{1} { prime_factor_{j,n} if X_{(j,n),i,k}·A_{j,v}·B_{I,v} = 1 ; 1 otherwise }`
  Both spatial and temporal factors count.
- **Eq. 2 — log-linear capacity constraint:**
  `U_{I,v} = Σ_{i=0}^{I−1} Σ_{j,n} Σ_{k=0}^{1} log(prime_factor_{j,n})·A_{j,v}·B_{I,v}·X_{(j,n),i,k} ≤ log(M_{I,v}),  ∀I`
  Different precisions: "add the logarithm of the datatype sizes precision_v to U_{I,v}".
- **Eq. 3 — spatial or temporal, not both:** `Σ_{k=0}^{1} X_{(j,n),i,k} == 1,  ∀(j,n), i`
- **Eq. 4 — spatial resource limit:** `Σ_{j,n} log(prime_factor_{j,n})·X_{(j,n),I,0} ≤ log(S_I),  ∀I`
- One prime factor per permutation rank: stated in text (§III-B1), no equation.
- Hardware for these constants (Table V): 16 PEs (4×4), 64 MACs/PE, registers 64 B/PE, AccBuf 3 KB/PE, WBuf 32 KB/PE, InputBuf 8 KB/PE, GlobalBuf 128 KB.

### 4. Objective terms (§III-D) — all in log form
- **Utilization, Eq. 5 (maximize):** `Util = Σ_{i=0}^{I−1} Σ_{v=0}^{2} U_{i,v}`. Sum of logs = maximizing the **geometric mean** of buffer utilization. Users "can also attach weights" per level or tensor (§III-D1).
- **Compute, Eq. 6 (minimize):** `Comp = Σ_{i=0}^{I} Σ_{j,n} log(prime_factor_{j,n})·X_{(j,n),i,1}` = log of the product of **all temporal factors** = estimated compute cycles per PE.
- **Traffic, Eq. 7–11 (minimize).** Traffic = (data size per transfer) × (spatial unicast/multicast factor) × (temporal iterations); taking logs makes it a sum:
  - **Eq. 7, data size per transfer:** `D_v = Σ_{i=0}^{I−1} Σ_{j,n} Σ_{k=0}^{1} log(prime_factor_{j,n})·A_{j,v}·X_{(j,n),i,k}` (like Eq. 2 but without B).
  - **Eq. 8, spatial factor:** `L_v = Σ_{j,n} log(prime_factor_{j,n})·X_{(j,n),I,0}·A_{j,v}`. Only spatial factors at level I **related** to v (A=1 → unicast) add traffic. Unrelated spatial factors (A=0 → multicast for inputs/weights, reduction for outputs, Fig 5) add nothing.
  - **Eq. 9, reuse indicator:** `Y_{v,z} ≥ Σ_{j,n} X_{(j,n),z,1}·A_{j,v}·B_{I,v}, ∀z,∀v` and `Y_{v,z} ≥ Y_{v,z−1}, ∀z>0, ∀v`. So Y turns on at the innermost rank holding a temporal factor related to v, and stays on for every outer rank.
  - **Eq. 10, temporal iterations:** `T_v = Σ_{z=0}^{Z−1} Σ_{j,n} log(prime_factor_{j,n})·Y_{v,z}·X_{(j,n),z,1}`. A temporal factor at rank z counts for tensor v if it is at or outside the innermost related factor, **even if it is unrelated to v** (§III-D3: "regardless of whether it is related"). Inner unrelated loops = reuse, not counted. Y·X makes the program **quadratic**.
  - **Eq. 11:** `Traf = Σ_{v=0}^{2} (D_v + L_v + T_v)`.
- **Combined, Eq. 12 (minimize):** `Ô = −w_U·Util + w_C·Comp + w_T·Traf`. w_U, w_C, w_T are "user-selected". With double buffering, w_T "can be set to map the traffic sizes to the cycles for memory accesses", giving w_T·Traf the same importance as w_C·Comp. Alternative: minimize `D̂ = w_T·Traf − w_C·Comp`. Weights "can be determined by using a set of micro-benchmarks" (§III-D4); per architecture they are customized with a micro-benchmark and reused across layers on the same architecture (§V-B4). **The paper gives no weight values.**
- For energy, the traffic objective is what is used (§V-B2).

### 5. How traffic / footprint is estimated
- Tile size of tensor v = **product of the prime factors of the dimensions related to v** (A_{j,v}=1) at inner levels (Eq. 1, Eq. 7). There is no sliding-window (halo) formula for inputs such as (P−1)·stride + R.
- OptiPIM (§3.2.2, §5.3.3, its Fig 7; see `OptiPIM/GUIDE.md`) says this product-of-related-bounds method "leads to significant overestimation" of input elements, "on average 70% error" and "over 70% errors for most sampling points". That number is OptiPIM's, measured on PIM column inputs; **CoSA itself reports no accuracy figure for this estimate.**
- **AMBIGUOUS:** Table IV marks R and S vs. IA with "-", not ✓ and not blank. The paper never says whether R, S factors enter the input tile size. OptiPIM describes CoSA as multiplying "all related loop bounds".

### 6. Solver and solve time
- Gurobi (ref [32], 2020 manual) (§IV-C). "The solver takes at most seconds to return a schedule."
- Average 4.2 s per layer (Table VI); 0.02 s per layer for the GPU formulation (§V-D). The machine running the solver is not stated.
- CoSA returns one schedule per layer; it is then evaluated in Timeloop and the NoC simulator. The MIP objective itself is a proxy, not the reported latency.

### 7. Architecture and baselines
- Simba-like spatial array, Table V (see §"The target hardware" above). Variants: 8×8 PEs with 2× NoC and DRAM bandwidth; local buffers 2× and global buffer 8× (§V-B4). GPU: K80, 2496 CUDA cores, 1.5 MB L2, 48 KB shared memory, 64 KB registers, ≤1024 threads/block (§V-D).
- Baselines: Random (best of 5 valid; 20K samples), Timeloop Hybrid (32 threads, 500-consecutive-suboptimal stop, 16,000+ valid evaluated), TVM for GPU (§IV-B, §V-D).
- Headline: 5.2× / 1.5× (Timeloop, vs. Random / Hybrid), 3.3× / 2.5× (NoC sim), 22% energy vs. Hybrid, >90× faster to solve than Hybrid (§V).

### 8. How to reproduce CoSA's objective in our GA
Given a mapping = for each dimension j, a loop factor f_{j,i,s} (spatial) and f_{j,i,t} (temporal) at each level i, plus a loop order at the permuted level. Our GA works with factors, not prime factors; since log(∏ primes) = log(factor), sums of log prime factors equal log of the assigned factor product.

1. **Feasibility (Eq. 2–4):** for each level I and tensor v with B_{I,v}=1:
   `log(precision_v) + Σ_{i<I} Σ_j A_{j,v}·[log f_{j,i,s} + log f_{j,i,t}] ≤ log(M_{I,v})`.
   For each spatial level I: `Σ_j log f_{j,I,s} ≤ log(S_I)`. Reject (or repair) mappings that break these; CoSA has no penalty term, it is a hard constraint.
2. **U_{I,v}** = left side of the capacity line above (Eq. 2). **Util = Σ_I Σ_v U_{I,v}** (Eq. 5).
3. **Comp = Σ_i Σ_j log f_{j,i,t}** (Eq. 6) = log(total MACs) − log(∏ spatial factors).
4. **D_v = Σ_{i<I} Σ_j A_{j,v}·[log f_{j,i,s} + log f_{j,i,t}]** (Eq. 7).
5. **L_v = Σ_j A_{j,v}·log f_{j,I,s}** at the spatial (NoC) level I (Eq. 8).
6. **T_v:** walk the temporal loops of the permuted level from innermost (rank 0) outward. Find the innermost loop whose dimension is related to v (A_{j,v}=1). T_v = sum of log f over that loop and every loop outside it (Eq. 9–10).
7. **Traf = Σ_v (D_v + L_v + T_v)** (Eq. 11).
8. **Fitness = −w_U·Util + w_C·Comp + w_T·Traf** (Eq. 12), minimized.
9. Drop all PIM layout, copy and reuse terms; keep only the hardware constants A, B, M, S, precision.

**Ambiguities to flag (do not resolve by assumption):**
- **Weights w_U, w_C, w_T:** user-selected, set per architecture by micro-benchmarks; no values in the paper (§III-D4, §V-B4). Fig 8 shows magnitudes for one layer only.
- **Which level is "I" in Eq. 7, 8, 9:** D_v, L_v and B_{I,v} use a single level I. The text ties traffic to "the NoC level" (§III-D3) and Fig 5 shows global buffer ↔ PEs, but the equations do not name the level. With several spatial levels (Listing 1 has spatial_for under three level headers: Global Buffer, Input Buffer, Accumulation Buffer), only one I is used per term.
- **Sum ranges:** Eq. 1, 2, 7 sum i = 0 … I−1 (levels strictly inside I). Whether the loops written *at* level I belong to level I's tile is not stated. Eq. 5 sums i = 0 … I−1 and Eq. 6 sums i = 0 … I, with I here meaning the number of levels; the boundary (does it include DRAM?) is not explained.
- **Permutation outside the ranked level:** Eq. 9–10 only cover ranks z of "the memory level of interest" (GlobalBuf in Table III). How temporal factors at other levels (e.g., DRAM) enter T_v is not given.
- **Eq. 3 as written** says Σ_k X = 1 for every (j,n) **and every level i**, which would put each factor on every level. The text says each factor has exactly one configuration. The constraint tying a factor to exactly one level is not written as an equation.
- **Eq. 9 uses B_{I,v}** with an unspecified I (see above).
- **Sum of logs across tensors (Eq. 11):** as written, Traf = log(traffic_W × traffic_IA × traffic_OA), a product of the three tensors' traffic, not log of their sum. The paper says the same for Util (geometric mean). Whether that is the intent for traffic is not discussed.
- **Reduction traffic:** Fig 5c says C spatial gives reduction traffic for OA, but Eq. 8 adds nothing for A=0 factors. No separate reduction term exists.
- **Input halo / R,S "-" in A:** see §5 above.
- **precision_v units** (bits vs. bytes) and **M_{I,v} for shared buffers** (e.g., GlobalBuf holding W and IA) are not specified. Eq. 2 constrains each tensor separately against M_{I,v}; whether shared capacity is split or summed is not stated.
- **Log base:** not stated (does not change the argmin with fixed weights, but changes the scale of the weights).
- **Code repo:** not cited in the PDF. Any detail taken from `github.com/ucb-bar/cosa` is outside the paper and should be labeled as such.

## Plain-language glossary
- **Spatial accelerator:** a chip with many processing elements laid out in a grid, joined by an on-chip network, each with its own small buffers.
- **PE (processing element):** one compute tile in the grid; here 64 MAC units plus buffers.
- **MAC:** multiply-and-accumulate, the basic DNN operation.
- **NoC (network-on-chip):** the on-chip network linking PEs and the global buffer. Here a 2-D mesh with routers.
- **Wormhole routing / flit / X-Y routing:** a packet is split into small pieces (flits) that stream through routers; X-Y routing goes along the row first, then the column.
- **Multicast / unicast / reduction:** one message to many PEs / one message to one PE / many partial results summed on the way back.
- **Global buffer / scratchpad:** shared on-chip SRAM; "software-managed" means the schedule decides exactly what is in it.
- **Double buffering:** load the next tile while computing on the current one, hiding memory time.
- **Schedule (= mapping):** the full plan for one layer: tiling, loop order, spatial mapping.
- **Loop tiling / tile:** cutting a loop into chunks that fit a buffer / one such chunk.
- **Loop permutation:** the order of loops; the inner loops decide what data gets reused.
- **Spatial vs. temporal mapping:** running iterations in parallel on different hardware vs. one after another.
- **Prime-factor allocation:** split each loop bound into primes (e.g., 12 = 2·2·3) and assign each prime to a level, s/t and rank.
- **Binary / one-hot matrix:** a table of 0/1 choices, exactly one "1" per choice group.
- **MIP / ILP (mixed-integer / integer linear programming):** optimization with whole-number (here 0/1) unknowns, linear rules and a cost. A solver returns the best answer under that cost model.
- **Log transform:** log(a·b) = log a + log b, used to turn products of tile sizes into sums so the program stays (mostly) linear.
- **Quadratic term:** product of two variables (Y·X in Eq. 10). Gurobi supports it.
- **Gurobi:** a commercial MIP solver.
- **Utilization / compute / traffic objectives:** how full the buffers are / how many sequential steps each PE runs / how much data crosses the network.
- **Geometric mean:** the n-th root of a product; maximizing a sum of logs maximizes it.
- **Micro-benchmark:** a tiny test program run to measure compute, memory and network speeds, used here to set the weights.
- **Timeloop:** NVIDIA's analytical model and mapper for DNN accelerators. "Hybrid" is its default search mode.
- **Energy reference table:** Timeloop's per-access energy numbers; energy = Σ access count × energy per access.
- **Matchlib / SystemC / DRAMSim2:** NVIDIA's synthesizable hardware library / a C++ hardware modeling language / a cycle-accurate DRAM simulator.
- **Simba:** NVIDIA's multi-chip-module DNN accelerator; CoSA's baseline copies its single-chip PE array.
- **TVM / AutoTVM / XGBoost tuner:** a DNN compiler / its auto-tuner / the learned cost model it uses to pick trials.
- **Geomean speedup:** geometric mean of per-layer speedups.
- **R_P_C_K_Stride:** the paper's layer label (S = R, Q = P), e.g., 3_7_512_512_1.
- **Polyhedral compilation:** a compiler method that models loops as integer sets; needs tile sizes given up front.
