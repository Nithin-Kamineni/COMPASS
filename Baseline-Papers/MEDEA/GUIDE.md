# GUIDE — MEDEA

## Paper facts
- **Title:** *MEDEA: A Multi-objective Evolutionary Approach to DNN Hardware Mapping*
- **Authors:** Enrico Russo, Maurizio Palesi, Salvatore Monteleone, Davide Patti, Giuseppe Ascia, Vincenzo Catania (University of Catania; Niccolò Cusano University)
- **Venue:** DATE 2022 (Design, Automation & Test in Europe), pp. 226–231
- **DOI:** [10.23919/DATE54114.2022.9774747](https://doi.org/10.23919/DATE54114.2022.9774747) (from Crossref; the PDF has no DOI printed)
- **Code:** https://github.com/Haimrich/medea. The paper only says MEDEA is open source and gives no URL; this repository was found by web search and cites the DATE 2022 paper.
- **Files:** `MEDEA.pdf` (DATE 2022 proceedings archive copy, 6 pages), `paper_text.txt`, `Figures/Figure_01.png` … `Figure_04.png`

## The paper in plain words

**The problem.** To run a DNN layer on an accelerator you must choose a *mapping*: how loops are tiled, ordered and spread across buffers and PEs. The mapping space is huge. Each mapping changes energy, latency **and** the buffer and PE sizes it needs (area). Existing mappers (the Timeloop mapper, CoSA) return one "best" mapping for one objective.

**The method.** A multi-objective genetic algorithm based on NSGA-II (Fig. 3):
- Each individual is a mapping (loop nest).
- Domain-specific crossover and mutation operators change the tiling, loop order and spatial splits.
- Each offspring is evaluated with **Timeloop/Accelergy** on a reference architecture. MEDEA then builds the **minimal architecture** the mapping actually needs (smallest buffers and PE count) and re-evaluates energy, latency and area on it. Mapping and architecture are therefore co-explored.
- Non-dominated sorting plus crowding distance keep a **Pareto set** of energy / latency / area trade-offs.
- The paper also discusses choosing one mapping per layer to form a network-level *mapping set* (Table II).

**Hardware targeted.** Spatial DNN accelerators. The evaluation uses a **Simba-like chiplet** (PE array with weight, input and accumulation buffers, a global buffer, DRAM; Table I), with 8-bit weights and inputs and 24-bit partial sums.

**Main results.** On layers from VGG16, ResNet50 and DenseNet (Fig. 4):
- MEDEA's Pareto set **dominates the CoSA solution in some cases**. In others it offers alternatives with better energy, or much smaller area, at a small latency cost.
- MEDEA gives the designer a spectrum of trade-offs instead of one point.
- Table II reports end-to-end percentage changes vs CoSA for the mapping sets.
- There is no single headline speedup: the claim is that MEDEA's solutions dominate those of state-of-the-art mappers "in most cases".

## Figure list
| Fig | Shows |
|---|---|
| 1 | Loop-nest notation: a dot product mapped spatially |
| 2 | Mapping loop nest for a conv layer on a Simba-like chiplet |
| 3 | MEDEA overview: the NSGA-II loop with Timeloop evaluation |
| 4 | Parallel-coordinate plots of Pareto mappings vs CoSA and the Timeloop mapper |
