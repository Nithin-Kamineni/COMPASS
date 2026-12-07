# GUIDE — SIMPLER (SIMPLER MAGIC)

## Paper facts
- **Title:** *SIMPLER MAGIC: Synthesis and Mapping of In-Memory Logic Executed in a Single Row to Improve Throughput*
- **Authors:** Rotem Ben-Hur, Ronny Ronen, Ameer Haj-Ali, Debjyoti Bhattacharjee, Adi Eliahu, Natan Peled, Shahar Kvatinsky (Technion; UC Berkeley; Nanyang Technological University)
- **Venue:** IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems (TCAD), vol. 39, no. 10, pp. 2434–2447, Oct. 2020
- **DOI:** [10.1109/TCAD.2019.2931188](https://doi.org/10.1109/TCAD.2019.2931188)
- **Code:** https://github.com/RotemBenHur/SIMPLER-MAGIC (OptiSIMPLER, the comparison tool: https://github.com/debjyoti0891/arche)
- **Files:** `SIMPLER.pdf` (IEEE open-access version, 14 pages), `paper_text.txt`, `Figures/Figure_01.png` … `Figure_08.png`

## The paper in plain words

**The problem.** MAGIC NOR gates (see the MAGIC paper) let a memristive memory compute. Earlier mapping tools spread one function over many rows and columns to minimize *latency* for a single computation. In-memory computing pays off when **many** data items are processed at once (SIMD), so *throughput* and *area* are what matter.

**The method.** Fit the whole logic function into **one row**, then repeat it on every row in parallel:
1. **Synthesis.** The ABC tool turns any combinational function into a netlist of NOR/NOT gates, the only MAGIC gates used (Fig. 5).
2. **Graph view.** The netlist becomes a DAG. Each node gets a *fan-out* (FO) and a *cell-usage* (CU) score; CU is a register-allocation-style estimate of how many cells a subtree needs (Fig. 6).
3. **Ordering and cell reuse.** Gates are scheduled in CU order. When the row runs out of cells, cells whose values are no longer needed are re-initialized and reused, like register allocation in a compiler (Fig. 4).
4. The result is a sequence of MAGIC NOR operations plus initialization cycles that fits a size-limited row. All rows execute the same sequence at once, so N instances finish together (Figs. 1, 7).

**Hardware targeted.** Memristive crossbar memory (a memristive memory processing unit, mMPU) running MAGIC NOR/NOT gates; the paper assumes a 512×512 memory array (MAT), with some 1024×1024 results.

**Main results.** EPFL, LGsynth91 and ISCAS85 benchmark suites. The 435× figure assumes a 512-row array.

| Comparison | Result |
|---|---|
| vs latency-optimized tools (Yadav et al., SAID) | **435×** average throughput gain |
| vs those tools parallelized the same way | ≥5× throughput, ≥23× area, ≥20× area efficiency |
| Cost | up to 17% higher latency on average |

## Figure list
| Fig | Shows |
|---|---|
| 1 | Three aligned MAGIC NOR gates running in parallel |
| 2 | Two NOR gates run serially in one row |
| 3 | 1-bit full adder: netlist, single-row execution, N parallel rows |
| 4 | Step-by-step row state for the full adder, with cell reuse |
| 5 | SIMPLER flow: ABC synthesis, then the mapping tool |
| 6 | Netlist to DAG with FO/CU values |
| 7 | Aligning many instances in a 64×64 array |
| 8 | EPFL results for NOR2 vs NOR4 |
