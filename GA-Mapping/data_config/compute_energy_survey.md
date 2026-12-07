# Compute-energy survey: bit-serial digital PIM, per-lane 16-bit add

Target quantity: energy (pJ) for ONE 16-bit addition in ONE column / SIMD lane of a
256x256 array. Multiplication in the model = 16 additions. Reference point: off-chip
HBM2 movement 3.97 pJ/bit (O'Connor MICRO'17) = 63.5 pJ per 16-bit value.

Surveyed 2026-12-07. "Read: full text" means the number was checked in the paper text
(PDF downloaded to /tmp/claude-6745/s/352660100140/scratchpad/dl_energy2/ or the earlier
dl_* dirs). "Quoted only" means seen in a secondary source / press / repo, not the paper.
1 KB is taken as 8192 bits throughout.

---------------------------------------------------------------------------------------

## A. DRAM processing-using-DRAM (SIMDRAM-style TRA/majority)

### A.1 Source values

| # | Source | Value as published | What it covers | Where | Read |
|---|--------|--------------------|----------------|-------|------|
| A1 | Ambit, Seshadri et al., MICRO'17 (same table in arXiv 1611.09988 "Buddy-RAM") | NOT 1.6, AND/OR 3.2, NAND/NOR 4.0, XOR/XNOR 5.5 nJ/KB ("DRAM & Channel Energy"); DDR3 baseline 93.7/137.9 | Energy per KB of result, whole bulk op, DDR3-1333, Rambus power model; "include only the DRAM and channel energy"; +22% activation energy per extra wordline raised (TRA) | Table 3, Sec. 7 | Full text (MICRO version https://www.microsoft.com/en-us/research/wp-content/uploads/2017/09/MICRO-50_347.pdf, and arXiv 1611.09988) |
| A1' | derived from A1 | NOT = 2 AAP -> 0.8 nJ/KB/AAP; AND/OR = 4 AAP (one TRA) -> 0.8; NAND/NOR = 5 AAP -> 0.8 | **0.0977 pJ per bit-lane per AAP** (ACTIVATE-ACTIVATE-PRECHARGE). Per output bit: NOT 0.195, AND/OR 0.391, XOR 0.671 pJ | Ambit Sec. 5.2 (AAP sequences) + Table 3 | Full text; division is ours |
| A2 | SIMDRAM, Hajinazar, Oliveira et al., ASPLOS'21 (arXiv 2105.12839) | addition 8n+1 AAP/APs; multiplication 11n^2-5n-1 AAP/APs | Command (uOp) count per n-bit op, per lane (all lanes of the row in parallel) | Table 5 | Full text |
| A2' | SIMDRAM energy | Only relative: 257x/31x/2.6x energy efficiency of CPU/GPU/Ambit (Fig. 10, throughput/W, CACTI + 22%/extra row); Fig. 12 energy for 64M ops is log-scale graph only. Text says "energy per bit to perform computation in DRAM (13.3nJ/bit [101,147])" | No absolute per-op number usable; the 13.3 nJ/bit is evidently a unit slip (would be 1000x Ambit) and should not be cited | Sec. 7.2, 7.4 | Full text. Per-op absolute: NOT FOUND |
| A3 | Chatterjee et al., HPCA'17 | 112 fJ/bit activation (1.8 nJ per 2 KB row) | Row activation energy per bit of row | (user-supplied) | Not re-read here |
| A4 | O'Connor et al., FGDRAM, MICRO'17 | Row activation 909 pJ (HBM2, 1 KB row), 909 (QB-HBM), **227 pJ (FGDRAM, 256 B row)** | Per activation. Per bit of row: 909/8192 = 0.111, 227/2048 = 0.111 pJ/bit -> **fine-grained activation does NOT lower per-bit activation energy**; it only stops over-fetch. Average HBM2 activation 1.21 pJ per *accessed* bit; total HBM2 3.92-3.97 pJ/bit | Table 3, Sec. 2 | Full text (dl_fgdram) |
| A5 | MIMDRAM, Oliveira et al., HPCA'24 (arXiv 2402.19080) | 14.3x energy efficiency vs SIMDRAM, 30.6x/6.8x vs CPU/GPU | Gains come from activating only the mats a loop uses (SIMD utilization); energy via CACTI + 22% per extra row; no per-bit/per-lane absolute energy published. Per active lane it is unchanged | Abstract, Sec. 7-8 | Full text. Absolute per-lane value: NOT FOUND |
| A6 | ELP2IM, Xin, Zhang, Yang, HPCA'20 | AND in 3 primitives (Ambit 4); power 3% lower than Ambit on basic ops (Fig. 12b), 17-27% lower in case studies; APP activate power +31% vs AP | Relative only (DDR3-1600, SPICE + Micron datasheet). No majority-based adder | Sec. 6.2 | Full text (https://par.nsf.gov/servlets/purl/10216636). Absolute: NOT FOUND |
| A7 | DRISA, Li et al., MICRO'17 | 1.2x energy efficiency vs ASIC, 15x vs GPU (quoted) | Relative only | - | Quoted only; per-op NOT FOUND |
| A8 | pLUTo, Ferreira et al., MICRO'22 (arXiv 2104.07699) | E = (E_RCD + E_RP) x LUT#Elems (BSA), similar for GSA/GMC | Parametric LUT-query formulas; no numeric per-bit value in text | Sec. 5 | Full text; numeric per-op: NOT FOUND |
| A9 | FracDRAM (Gao et al., MICRO'22) | - | - | - | NOT FOUND (not retrieved) |
| A10 | Low-voltage / low-swing DRAM PIM with an absolute per-bit compute energy | - | - | - | NOT FOUND |

### A.2 Per-lane 16-bit add, lowest to highest (n = 16, SIMDRAM add = 8n+1 = 129 AAP/APs)

| Rank | Basis | Arithmetic | pJ per lane per 16-bit add | 16-bit mul (16 adds / SIMDRAM 11n^2-5n-1 = 2735) |
|------|-------|-----------|------------------------|------------------------|
| 1 | Ambit Table 3, per-AAP energy (A1'), every uOp costed as an AAP (APs are cheaper, so this is an upper bound for the command mix) | 129 x 0.0977 | **12.6** | 201.6 / 267.1 |
| 2 | Same, worst case: every uOp a TRA-AAP with +22% | 129 x 0.0977 x 1.22 | 15.4 | 245.9 / 325.8 |
| 3 | Chatterjee 112 fJ/bit x 2 ACT per AAP | 129 x 2 x 0.112 | 28.9 | 462 / 613 |
| 4 | Current model (2-3 ACT per command, 0.112 pJ/bit) | 129 x ~2.5 x 0.112 | ~36 | ~578 |

(ELP2IM's 17-27% power reduction applied to row 1 would give ~9.2-10.5 pJ, but that is an
extrapolation across mechanisms and not a published number; not recommended.)

**Lowest defensible (DRAM): 12.6 pJ per lane per 16-bit add** = 129 SIMDRAM AAP/APs
(Table 5) x 0.0977 pJ/bit/AAP from Ambit MICRO'17 Table 3 (0.8 nJ/KB per AAP, identical
for NOT, AND/OR and NAND/NOR, i.e. TRA included). Why: both are peer-reviewed numbers from
the same group whose mechanism SIMDRAM builds on, and the Ambit value covers whole-command
DRAM energy (not cell-only). Caveat for reviewers: DDR3-1333 Rambus model (2017), excludes
controller energy.

---------------------------------------------------------------------------------------

## B. ReRAM / memristive stateful logic (MAGIC NOR/NOT)

Gate count used for the per-lane add: 162 gates (118 NOR + 44 NOT) per 16-bit add, each
needing an output initialisation (SET to LRS) before evaluation. Cross-check: AritPIM
counts 18N+1 = 289 operations per N=16 bit-serial add with 9-NOR full adder and one INIT
per gate ("1-INIT") (README, https://github.com/oleitersdorf/AritPIM).

### B.1 Source values

| # | Source | Value as published | What it covers | Where | Read |
|---|--------|--------------------|----------------|-------|------|
| B1 | RACER, Truong et al., MICRO'21 | Switch energy 0.8 pJ (current tech), 0.09 (conservatively scaled), 0.0064 pJ (aggressively scaled) - "derived from other attributes". Simulation uses Verilog-A cell at **0.0128 pJ per switch transition** (aggressive params, 1 ns, 1:500) | Device-level per switching event; CMOS periphery modelled separately (FreePDK 15 nm), no per-gate total published | Table 1, Sec. 6 | Full text (https://ghose.cs.illinois.edu/papers/21micro_racer.pdf) |
| B2 | AritPIM, Leitersdorf et al., IEEE TETC 2023 (arXiv 2206.04218) + repo README | 32-bit bit-serial fixed add: 577 gates (incl. INITs), 34.89 TOPS, 0.271 TOPS/W, "parameters from the RACER architecture" | Derived: 1/0.271 TOPS/W = 3.69 pJ per 32-bit add -> **6.4 fJ per gate-op** (equals RACER's aggressive 0.0064 pJ; appears device-only) | README tables; paper Sec. 7, Fig. 9 | Repo README read directly; the paper defers the numbers to the repo. 6.4 fJ is our division |
| B3 | FloatPIM, Imani et al., ISCA'19 | E_set 23.8 fJ, E_reset 0.32 fJ, E_NOR 0.29 fJ, E_search 5.34 pJ; T_NOR 1.1 ns | Per cell operation, HSPICE 28 nm. Output init of a MAGIC gate = SET -> **24.09 fJ per gate incl. init**. Unclear whether driver/decoder energy is in E_set (likely not) | Sec. 6 (operation-cost table after the E_Add formula) | Full text (dl_floatpim) |
| B4 | Bitlet model, Ronen et al., ACM JETC 2022 (arXiv 2107.10308) | E_bitPIM = 0.1 pJ "PIM energy for operation (OC=1) per bit", citing Lanza et al. 2019 (Adv. Electron. Mater., "Recommended methods to study resistive switching devices"); notes FloatPIM equivalent is 0.29 fJ (345x lower) | Per gate-cycle per row (lane); a modelling parameter, not a measurement | Table 4/params, Sec. 5, Table 10 | Full text |
| B5 | Talati et al., IEEE TNANO 2016 | MAGIC NOR 7.73/81.6/81.6/35.73 fJ for inputs 00/01/10/11 (avg 51.7 fJ); SET 219.7 fJ (2 V), RESET 34.26 fJ (1 V); "switching energy assumed as low as 1 pJ" | Per gate, SPICE, VTEAM model; NOR energies explicitly exclude init/FALSE (SET/RESET) | Table V, Sec. V-C | Full text (https://asic2.group/wp-content/uploads/2017/05/TNANO-MAGIC-Talati.pdf) |
| B6 | MemSPICE, ASP-DAC'24 (arXiv 2309.04868) | c432 (101 NOT + 148 NOR): exec 15.23 pJ, init 1142 pJ, total 1157 pJ (512-device row) | Execution ~0.061 pJ/gate; initialising a row of 512 devices ~2.23 pJ/device; "re-initialization energy is approximately 70x higher than the execution energy" (SET applied to devices already in LRS draws large current) | Table I, Sec. IV | Full text |
| B7 | Kvatinsky et al., MAGIC, TCAS-II 2014 | - | No per-gate energy in local copy | - | Full text (local); NOT FOUND |
| B8 | SIMPLER, Ben-Hur et al., TCAD'20 | - | Cycle/area only, no energy | - | Full text (local); NOT FOUND |
| B9 | MultPIM, IMAGING, DUAL | - | - | - | Not retrieved; NOT FOUND |
| B10 | Device: Govoreanu et al., IEDM'11 (imec 10x10 nm2 Hf/HfOx) | switching energy < 0.1 pJ per bit | Device only | - | Quoted only (press: newelectronics.co.uk, eejournal) |
| B11 | Device: Lee et al., graphene-edge HfOx RRAM (Stanford; arXiv 1502.02675, Nano Lett. 2015) | ~230 fJ (0.2 V x 2.3 uA x 500 ns) | Device only | Main text | Full text (arXiv) |
| B12 | Device: Pi et al., Nat. Nanotech. 2019 (6 nm half-pitch) | tens-of-nA switching current; energy NOT FOUND | Device only | - | Quoted only |

### B.2 Per-lane 16-bit add, lowest to highest (162 gates unless stated)

| Rank | Basis | Arithmetic | pJ per lane per 16-bit add | x16 (mul) | Peripherals included? |
|------|-------|-----------|------------------------|-----------|------|
| 1 | AritPIM/RACER, 289 ops incl. INIT | 289 x 6.4 fJ | 1.85 | 29.6 | No (aggressive device) |
| 2 | RACER Verilog-A, 1 switch per gate | 162 x 12.8 fJ | 2.07 | 33.2 | No (aggressive device) |
| 3 | **FloatPIM: SET + NOR per gate** | 162 x (23.8 + 0.29) fJ | **3.90** | 62.4 | Cell-level HSPICE; drivers unclear |
| 4 | RACER Verilog-A, 2 switches per gate (init + eval) | 162 x 25.6 fJ | 4.15 | 66.4 | No |
| 5 | Bitlet 0.1 pJ per op-bit, gate only | 162 x 0.1 pJ | 16.2 | 259 | Model parameter |
| 6 | Bitlet, init counted as a separate op | 324 x 0.1 pJ | 32.4 | 518 | Model parameter |
| 7 | Talati: SET + avg NOR (current model) | 162 x (219.7 + 51.7) fJ | 43.96 | 703 | Cell-level SPICE |
| 8 | MemSPICE: exec + per-device re-init | 162 x (0.061 + 2.23) pJ | ~371 | ~5940 | Crossbar SPICE incl. half-select |

**Lowest defensible (ReRAM): 3.90 pJ per lane per 16-bit add** = 162 gates x 24.09 fJ
(FloatPIM ISCA'19: E_set 23.8 fJ output init + E_NOR 0.29 fJ). Why: it is the lowest
peer-reviewed, circuit-simulated (28 nm HSPICE) per-gate energy that explicitly includes
the output-initialisation SET, and the Bitlet JETC paper uses it as the published FloatPIM
reference point. The 1.85-2.07 pJ RACER/AritPIM values rest on "aggressively scaled"
device parameters that RACER itself says need further research.

---------------------------------------------------------------------------------------

## C. SRAM / digital CIM bit-serial (sanity reference)

| Source | Value as published | Per bitline-cycle | 16-bit add (n+1 = 17 cycles) per lane | Read |
|--------|--------------------|-------------------|-------------------------------------|------|
| Neural Cache, Eckert et al., ISCA'18 (arXiv 1805.03718) | 15.4 pJ per compute cycle over 256 bitlines (22 nm; 25.7 pJ at 28 nm); add takes n+1 cycles | 0.060 pJ | 17 x 0.060 = **1.02 pJ** | Full text, Sec. V/VI |
| Duality Cache (as reproduced in RACER Table 2) | 10.26 pJ/cycle/32 B compute (scaled to 15 nm) | 0.040 pJ | 17 x 0.040 = 0.68 pJ | Quoted in RACER (full text read); Duality Cache paper not read |

---------------------------------------------------------------------------------------

## Summary

| Substrate | Recommended (lowest defensible) | Lowest found | Current model |
|-----------|-------------------------------|--------------|---------------|
| SIM-DRAM | 12.6 pJ / lane / 16-bit add (129 x 0.0977 pJ; SIMDRAM Table 5 x Ambit Table 3) | 12.6 pJ (published-basis); ~9.2 pJ only by extrapolating ELP2IM | ~36 pJ |
| MAGIC ReRAM | 3.90 pJ / lane / 16-bit add (162 x 24.09 fJ; FloatPIM) | 1.85 pJ (AritPIM/RACER aggressive device) | 43.95 pJ |
| SRAM (reference) | - | 0.68-1.02 pJ | - |

Weak points a reviewer would attack:
- ReRAM values from RACER/AritPIM (6.4-12.8 fJ) and device papers (Govoreanu < 0.1 pJ,
  graphene HfOx 230 fJ) are switching-event energies; they exclude wordline/bitline
  drivers, decoders, controller and half-select currents.
- FloatPIM's E_set is cell-level; MemSPICE shows re-initialisation (SET applied to cells
  already in LRS, plus half-select) can dominate by ~70x over execution. Ask whether
  init is bulk or per-gate (AritPIM's "1-INIT" assumption).
- Ambit's per-AAP figure is from a 2017 DDR3 Rambus model; SIMDRAM/MIMDRAM publish only
  relative energy efficiency, and SIMDRAM's quoted "13.3 nJ/bit" is a unit slip.
- Fine-grained/partial activation (FGDRAM, MIMDRAM) reduces energy for UNUSED lanes; per
  ACTIVE bit-lane activation energy is unchanged (0.111 pJ/bit in FGDRAM Table 3).
- Mult = 16 adds understates SIMDRAM's own count: 11n^2-5n-1 = 2735 uOps vs 16 x 129 = 2064.
