# DRAM mats and lockstep activation: sources for D19 (session B, 2026-12-07)

**The claim (D19).** Our SIM-DRAM PE is a 256×256 DRAM **mat**. All mats of a subarray row execute the same row command in lockstep. SIMDRAM itself describes neither mats nor lockstep (see `../SIMDRAM/GUIDE.md`), so it cannot be the source for this claim.

The PDFs in this folder are open copies. The quotes below were checked against the PDF text.

| Source | Backs | Quote (location) | Mat size | Bib key in `references.bib` |
|---|---|---|---|---|
| Vogelsang, "Understanding the Energy Consumption of Dynamic Random Access Memories", MICRO 2010, pp. 363–374 | mats with local SAs and wordline drivers; **mat edge 256–512 cells** | §II, p. 365: "each sub-array … has bitline sense-amplifiers and local wordline drivers surrounding it … Typically local wordlines and bitlines are between 256 cells and 512 cells long while column select lines and master wordlines extend over 16 to 32 sub-arrays." (His "sub-array" is what the others call a mat.) | 256–512 | none (add) |
| O'Connor et al., "Fine-Grained DRAM", MICRO 2017, pp. 41–54 | mats; **one activate drives every mat of the subarray** | §2.2, p. 43: "Each subarray is not monolithic, but consists of several 512×512 arrays of DRAM cells which are typically referred to as mats. When a row is activated in a subarray, each mat activates a section of the row into its local set of sense-amplifiers." §3.2, p. 46: "a MWL is driven across the entire subarray … drives a local wordline (LWL) in each of the mats" | 512×512 (HBM2) | `o2017fine` |
| Chatterjee et al., "Architecting an Energy-Efficient DRAM System for GPUs", HPCA 2017, pp. 73–84 | **"activated in unison"** (the literal word for lockstep) | §III, p. 74: "Each mat is a 512 × 512 array of DRAM cells … A group of 32 mats in the horizontal direction, called a subarray, is activated in unison." | 512×512 | `chatterjee2017architecting` |
| Oliveira et al., "MIMDRAM", HPCA 2024 (arXiv 2402.19080) | mats in a processing-using-DRAM context | §1: "A DRAM subarray is composed of multiple (e.g., 32–128) smaller 2D arrays of 512–1024 DRAM rows and 512–1024 columns, called DRAM mats … During a row access, the DRAM access circuitry simultaneously addresses all columns across all mats in a subarray." | 512–1024 | none (add) |
| Lee et al., "Design-Induced Latency Variation" (DIVA), SIGMETRICS 2017 | mats; the global wordline activates the driver in each mat | §2.1, Fig. 2 | 512 cells per bitline | — |
| Olgun et al., "Sectored DRAM", TACO 2024 | the master wordline enables a local wordline in every mat | §2.2 | — | — |
| Udipi et al., ISCA 2010; Chang et al. (Voltron), SIGMETRICS 2017 | weaker (Udipi: the whole row is read; Voltron: a 512×512 array) | §2.1 / App. C | 512×512 | — |

## What the sources support, and the caveats
- **Mat size.** 256×256 is inside the published range only through Vogelsang (256–512). The HBM2 and GPU sources say 512×512; MIMDRAM says 512–1024. Write 256×256 as our choice within that range, citing Vogelsang. Do not call it "typical".
- **Lockstep holds only in commodity DRAM.** FGDRAM, Subchannels, MIMDRAM, Sectored DRAM and SBA all add hardware that lets mats activate independently. The sentence should therefore say "in commodity DRAM", which is the device SIMDRAM assumes.
- **Terminology.** Vogelsang's "sub-array" is the others' "mat". Define both terms once in the paper.
- **Mats per subarray row.** Sources give 16 (HBM2, FGDRAM), 32 (Subchannels) or 16–32 (Vogelsang). Our D2 row of 1 KB = 32 PEs of 256 columns falls within this.

## Suggested sentence (for session D)
"A DRAM subarray is built from mats, each with its own local sense amplifiers and local wordline drivers, with mat edges of 256–512 cells [Vogelsang'10, O'Connor'17]; we model a 256×256 mat as one PE. An ACTIVATE drives a master wordline that asserts the local wordline of every mat in the subarray, so in commodity DRAM all mats of a row are activated in unison [O'Connor'17, Chatterjee'17] and execute processing-using-DRAM row operations such as triple-row activation in lockstep [MIMDRAM'24]."

Session D must add the bib entries for Vogelsang (MICRO 2010, DOI 10.1109/MICRO.2010.42) and MIMDRAM (HPCA 2024).
