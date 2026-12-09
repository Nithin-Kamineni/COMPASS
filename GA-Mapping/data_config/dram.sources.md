# dram.json sources: cited hardware parameters for the PIM cost model

Compiled 2026-12-07. Each row gives the value, its unit, the exact source, whether it is
**published** (printed in the source) or **derived** (computed from published numbers, with
the derivation shown), and how it maps into the model. "NOT FOUND" means no source we could
read prints the value. We did not invent any value.

Sources read in full text for this file (local copies or arXiv/author PDFs):

| Key | Reference | Where read |
|---|---|---|
| [OCONNOR17] | M. O'Connor et al., "Fine-Grained DRAM: Energy-Efficient DRAM for Extreme Bandwidth Systems", MICRO-50, 2017, pp. 41-54 (bib `o2017fine`) | UT Austin author PDF |
| [CHATTERJEE17] | N. Chatterjee et al., "Architecting an Energy-Efficient DRAM System for GPUs", HPCA 2017, pp. 73-84 (bib `chatterjee2017architecting`) | UT Austin author PDF |
| [MICRON-HBM2E] | Micron Technical Brief, "Integrating and Operating HBM2E Memory" | Micron PDF |
| [HYNIX-HC28] | K. Tran (SK hynix), "The Era of High Bandwidth Memory", Hot Chips 28 tutorial, 2016 | Hot Chips PDF |
| [JESD235A] | JEDEC JESD235A, Sec. 3.2.1 (single excerpted page only) | excerpt PDF |
| [HBM-PIM] | S. Lee et al., "Hardware Architecture and Software Stack for PIM Based on Commercial DRAM Technology", ISCA 2021 (industry track), pp. 43-56 | `ESO/Baseline-Papers/HBM-PIM` |
| [SIMDRAM] | N. Hajinazar et al., "SIMDRAM: An End-to-End Framework for Bit-Serial SIMD Computing in DRAM", ASPLOS 2021 (arXiv 2105.12839v2) | arXiv PDF |
| [AMBIT-AR] | V. Seshadri et al., "Buddy-RAM: Improving the Performance and Efficiency of Bulk Bitwise Operations Using DRAM", arXiv 1611.09988v1, 2016 (the arXiv version of Ambit, MICRO 2017) | arXiv PDF |
| [ROWCLONE] | V. Seshadri et al., "RowClone: Fast and Energy-Efficient In-DRAM Bulk Data Copy and Initialization", MICRO 2013 | ETH author PDF |
| [LISA] | K. K. Chang et al., "Low-Cost Inter-Linked Subarrays (LISA)", HPCA 2016 | ETH author PDF |
| [SALP] | Y. Kim et al., "A Case for Exploiting Subarray-Level Parallelism (SALP) in DRAM", ISCA 2012 | ETH author PDF |
| [OPTIPIM] | J. Liu et al., "OptiPIM", ISCA 2025, pp. 867-883 (bib `liu2025optipim`) and its code (`ESO/Baselines/OptiPIM`) | local PDF + code |
| [MAGIC14] | S. Kvatinsky et al., "MAGIC - Memristor-Aided Logic", IEEE TCAS-II 61(11), 2014 (author manuscript) | `ESO/Baseline-Papers/MAGIC` |
| [SIMPLER] | R. Ben-Hur et al., "SIMPLER MAGIC", IEEE TCAD 39(10), 2020 | `ESO/Baseline-Papers/SIMPLER` |
| [FLOATPIM] | M. Imani et al., "FloatPIM", ISCA 2019, pp. 802-815 (bib `imani2019floatpim`) | NSF PAR PDF |
| [ISAAC] | A. Shafiee et al., "ISAAC", ISCA 2016 (bib `ISAAC`) | Utah author PDF |
| [PUMA] | A. Ankit et al., "PUMA", ASPLOS 2019 (arXiv 1901.10351) | arXiv PDF |

We could **not** read `talati2016logic` (IEEE TNANO 2016, paywalled, no open copy found),
`kvatinsky2015vteam` (paywalled), or `DUEL` (DUAL, MICRO 2020, paywalled). Any value the
paper attributes to them is **not verified** here.

---

## 1. Shared table (both substrates)

| # | Parameter | Value | Unit | Source (exact location) | Pub./derived | Maps into model |
|---|---|---|---|---|---|---|
| S1 | **E_data: host <-> memory transfer energy (kept at 3.98 as `io.E_data_pJ_per_bit`)** | **3.97** (published); 3.98 is used | pJ/bit | [OCONNOR17] Sec. 1, p. 42: "The energy to access a bit in HBM2 is approximately 3.97pJ/bit". Fig. 1(b), p. 42, labels the HBM2 bar "3.9pJ/bit" (bar split into Activation / On-die Data Movement / I/O). Sec. 2.1, p. 43 gives the split: 1.21 pJ/bit activation (average) + 2.24 pJ/bit on-die datapath + 0.3 pJ/bit interposer I/O, "In total ... 3.92 pJ/bit of energy (including ECC overhead)". | Published (3.97). **3.98 is not printed anywhere**; it is 0.25 % above 3.97. | Per bit moved between host and memory. **Caution:** 3.97 is the *whole* HBM2 access energy (row activation + on-die movement + I/O), not the I/O alone. If the model also charges row activation (S9) or on-die movement (S4) for the same bits, those parts are counted twice. |
| S2 | I/O part only (interposer/off-stack) | 0.80 (Table 3, 50 % activity); 0.3 (Sec. 2.1, measured toggle rates) | pJ/bit | [OCONNOR17] Table 3 "DRAM Energy", p. 48, row "I/O (pJ/b)", HBM2 column; Sec. 2.1 p. 43 | Published | Off-stack wire energy only. |
| S3 | On-die movement, GSA -> I/O pins (incl. TSV, base die) | 1.17 | pJ/bit | [OCONNOR17] Table 3, p. 48, "Post-GSA data movement (pJ/b)", HBM2 (at 50 % activity) | Published | Part of E_host (bank periphery -> stack I/O). |
| S4 | On-die movement, row buffer -> GSA (LDL/MDL) = **E_local** candidate | 1.51 | pJ/bit | [OCONNOR17] Table 3, p. 48, "Pre-GSA data movement (pJ/b)", HBM2 (data-independent) | Published | Bank-internal movement between a mat's row buffer and the bank's global sense amps: the closest published number to "bank buffer -> PE" inside one bank. |
| S5 | Same split from the second cited paper | column 1.48 (toggle-independent) + 2.31 (column, 50 % toggle) + I/O 0.54 | pJ/bit | [CHATTERJEE17] Sec. VII-A (energy model), p. 9 text beside Table II | Published | Cross-check of S2-S4 (2 KB-row HBM model). |
| S6 | E_host (host -> bank buffer), derived | 1.97 (= 1.17 + 0.80) | pJ/bit | Derived from S3 + S2 ([OCONNOR17] Table 3) | Derived | Host <-> bank periphery without row activation and without the pre-GSA hop. |
| S7 | Full access without activation | 3.48 (= 1.51 + 1.17 + 0.80) | pJ/bit | Derived from [OCONNOR17] Table 3 | Derived | Cross-check: + activation 0.111 pJ/bit (S9, full-row use) = 3.59; + 1.21 (average low-locality activation, Sec. 2.1) = 4.69. The paper's own 3.97 uses measured toggle rates, so it does not equal the Table 3 sum. |
| S8 | Row activation energy (precharge + activate) per 1 KB row | 909 | pJ / activation | [OCONNOR17] Table 3, p. 48, "Row activation (pJ)", HBM2 (1 KB row per activate, Table 2) | Published | Per ACT of one HBM2 pseudo-channel row. |
| S9 | Row activation per bit | 0.111 (= 909 / 8192) | pJ/bit | Derived from S8 | Derived | Per activated bit. |
| S10 | Row activation per 256-column PE | 28.4 (= 909 / 32) | pJ / ACT of 256 bitlines | Derived from S8, assuming energy proportional to bitlines (which [CHATTERJEE17] states, Sec. VII-A) | Derived | **Only valid if a 256-column slice can be activated alone; a standard HBM2 ACT opens all 16 mats of the 1 KB row (see G7).** |
| S11 | Row activation, second source | 112 fJ/bit; 1.8 nJ per 2 KB row; prior work/CACTI-3DD 5-6 nJ per 2 KB | as stated | [CHATTERJEE17] Sec. VII-A, p. 9 | Published | Range check for S8/S9. |
| S12 | HBM2 timing | tRC=45, tRCD=16, tRP=16, tRAS=29, tCL=16, tFAW=12 (8 ACTs in tFAW) | ns | [OCONNOR17] Table 2, p. 48 (HBM2 column) | Published | Real-device row timing; compare with OptiPIM's (S14). |
| S13 | HBM2 timing, second source | tRC=47, tRCD=14, tRP=14, tRAS=33, tFAW=16 | ns | [CHATTERJEE17] Table II, p. 9 | Published | Same. |
| S14 | OptiPIM timing (used by legacy dram.json) | tRC 19, tRAS 17, tRP 7, tFAW 15 | cycles | [OPTIPIM] Table 2, p. 875 (names read from the PDF image) | Published | Matches Ramulator2 preset `HBM3_2Gbps` (nRC 19, nRAS 17, nRP 7, nFAW 15, tCK_ps 1000) in `ESO/Baselines/OptiPIM/simulator/src/dram/impl/HBM3_PIM.cpp` line 20. At 1 ns/cycle tRAS = 17 ns, about half of HBM2's 29-33 ns (S12/S13); also tRC 19 < tRAS + tRP = 24, which JEDEC does not allow. |
| S15 | Cycle time for legacy latencies | 1 | ns | OptiPIM simulator: `simdram_config.yaml` uses `HBM3_2Gbps`, whose `tCK_ps` = 1000; analytical model docstrings say "cycles" (`validation/analytical_modeling/analytical.py` lines 94-125) | Derived (code) | mulLat, addLat, rowAct are in these cycles. The paper never states the clock. |
| S16 | Channel bandwidth HBM2E (JEDEC) | 3.2 Gb/s/pin x 128 bits = 51.2 GB/s per channel = 409.6 bit/ns; 25.6 GB/s (204.8 bit/ns) per pseudo-channel; 410 GB/s per stack | as stated | [MICRON-HBM2E] Table 1 (3.2 Gb/s, 410 GB/s per device, 8 channels), "Pseudo Channel Mode" section (64 DQ per PC) | Published (per-pin, per-device); per-channel derived | Host <-> stack bandwidth. Vendor parts: Samsung Flashbolt 3.2 Gb/s, 410 GB/s, 16 GB (AnandTech 14110); SK hynix 3.6 Gb/s, 460 GB/s, 16 GB (AnandTech 15892). OptiPIM assumes 500 GB/s host link ([OPTIPIM] Sec. 6.2). |
| S17 | Channel bandwidth HBM2 (reference) | 2 Gb/s/pin; 256 GB/s per stack; 16 GB/s per 64-bit pseudo-channel; 32 GB/s = **256 bit/ns per 128-bit channel** | as stated | [HYNIX-HC28] p. "HBM2 spec" (8 ch, 128 IO/ch, up to 256 GB/s); [OCONNOR17] Table 2 (16 GB/s per channel in PC mode) | Published; 256 bit/ns derived | Legacy `SysBandWidth = 256` bits/cycle at 1 ns equals one HBM2 legacy-mode channel at 2 Gb/s. |
| S18 | Bank-internal datapath per column access | 256 | bits | [HBM-PIM] Sec. III-A ("a total of 4096 bits (i.e., 256 bits per bank x 16 banks)"), Table IV (datapath 256 bits); [MICRON-HBM2E] Table 3 (prefetch 256 bits per PC) | Published | Legacy `PEBandWidth = 256`. |
| S19 | `BandwidthEnergy` = 0.000005 | - | unknown | NOT FOUND. Not read by any `.py` in `ESO_A/GA-Mapping` (grep). | - | Unused; no provenance. |

## 2. Geometry (HBM2E) and the 8 GiB / 2 GiB chip

| # | Parameter | Value | Unit | Source | Pub./derived | Note |
|---|---|---|---|---|---|---|
| G1 | Channels per stack | 8 (16 pseudo-channels) | - | [MICRON-HBM2E] "Channel Architecture" and "Pseudo Channel Mode"; [JESD235A] Sec. 3.2.1 | Published | Same for 4-high and 8-high. |
| G2 | Density per channel | 8 Gb (4-high, 8 GB) / 16 Gb (8-high, 16 GB) | - | [MICRON-HBM2E] Table 3 | Published | |
| G3 | Banks | 16 per channel (4-high); 2 x 16 = 32 per channel (8-high, via SID bit) | - | [MICRON-HBM2E] Table 3 | Published | In PC mode each pseudo-channel addresses the same bank set (BA4 selects PC; [JESD235A] 3.2.1). [OPTIPIM] Table 2 counts 16 channels/stack x 32 banks x 32 MB. |
| G4 | Row (page) size | 1 KB per pseudo-channel (2 KB per channel in legacy mode) | - | [MICRON-HBM2E] Table 3; [HYNIX-HC28] (HBM2 page 2 KB) | Published | = 8192 bit lanes per row. |
| G5 | Rows per bank | 32768 (RA[14:0]) | - | [MICRON-HBM2E] Table 3 | Published | Bank = 32768 x 1 KB = 32 MiB per PC (derived), matching [OPTIPIM] Table 2 "32MB". |
| G6 | Rows per subarray; subarrays per bank | 512 rows; 32 subarrays (16K-row HBM2 bank) | - | [OCONNOR17] Sec. 2.2, p. 43 | Published (HBM2) | For a 32K-row HBM2E bank: 64 subarrays of 512 rows (derived, assuming the same 512-row subarray). SIMDRAM assumes 1024-row subarrays ([SIMDRAM] Sec. 3.1). |
| G7 | Mat size; mats per row | 512 x 512 cells; 1 KB row = 16 mats of 512 bits | - | [OCONNOR17] Sec. 2.2, p. 43; [CHATTERJEE17] Sec. III ("Each mat is a 512x512 array", 32 mats per 2 KB subarray row) | Published | **No HBM source has 256-column or 256-row mats.** |
| G8 | Partial-row activation (published design, not a product) | 256 B per activation (2048 bits = 4 mats) | - | [OCONNOR17] Table 2 (FGDRAM row-size/activate 256B); [CHATTERJEE17] Sec. IV (subchannels, 1/8 of the row) | Published | The finest published activation granularity; a 256-bit (1-PE) activation is not published. |

**Check of the default chip (8 ch x 32 banks x 4096 PEs of 256x256 = 8 GiB):**

- Capacity: 8 x 32 x 4096 x 65536 bit = 2^36 bit = 8 GiB (derived). Bank = 4096 x 8 KiB = 32 MiB = one HBM2E PC-bank (32768 rows x 1 KB, G4/G5).
- Matches a real device if "32 banks per channel" means **16 banks x 2 pseudo-channels of the 8 GB 4-high HBM2E stack** (8 ch x 2 PC x 16 banks x 32 MiB = 8 GiB). It equals half of OptiPIM's 16 GB 8-high configuration.
- 4096 PEs per bank = 32768/256 row groups x 8192/256 column groups = 128 x 32 (derived).
- 2 GiB variant (1024 PEs per bank): bank = 8 MiB = 8192 rows x 1 KB (derived). HBM2 stacks of 2 GB exist ([HYNIX-HC28]: 2/4/8 GB per stack, 8 or 16 banks/channel). We found **no** published device with exactly 8 ch x 32 banks x 8 MiB. Treat it as the 8 GiB part with 1/4 of the rows per bank (8192 rows = 16 subarrays of 512).

**Where the geometry deviates from published devices:**

1. **PE size 256 x 256.** Published HBM2 mats are 512 x 512 and subarrays have 512 rows (G6, G7). A 256-row PE is half a subarray; a 256-column PE is half a mat.
2. **Lockstep group size.** A standard ACT opens the whole 1 KB row of the subarray (16 mats, 8192 bitlines). All 32 PEs side by side in one subarray row therefore receive the same row operation. The finest published activation is 256 B = 8 PEs (G8). Independent operations per 256-column PE are NOT FOUND.
3. **Concurrent compute per bank.** SIMDRAM computes in **one subarray per bank at a time** and gets parallelism only from banks ([SIMDRAM] Sec. 6, p. 12: "banks in the same channel can operate in parallel"; footnote 5: capability "can be further increased by enabling and exploiting subarray-level parallelism", i.e. not done). SALP/MASA activates several subarrays per bank: evaluated with **8 subarrays per bank** and swept from 1 to 128 ([SALP] Sec. 6 "In most of our evaluations, we assume 8 subarrays-per-bank"; Sec. 9.2, Fig. 14). So per bank, published concurrency is 32 PEs (one 1 KB row) under SIMDRAM, up to 8 x 32 = 256 PEs under MASA with 8 subarrays. **4096 PEs computing at once in one bank is not published.** tFAW also limits activations: 8 ACTs per tFAW in HBM2 ([OCONNOR17] Table 2).
4. **Reserved rows.** SIMDRAM reserves 18 rows of a 1024-row subarray (16 B-group + 2 C-group, 1006 D-group; [SIMDRAM] Sec. 3.1). The model reserves 16 of 256.

## 3. SIM-DRAM table

| # | Parameter | Value | Unit | Source | Pub./derived | Maps into model |
|---|---|---|---|---|---|---|
| D1 | AAP/AP count, n-bit addition | 8n + 1 -> **129** for n = 16 | commands | [SIMDRAM] Appendix C, Table 5 | Published formula; 129 derived | Per PE-wide (row-wide) 16-bit add; all lanes of the activated row at once. |
| D2 | AAP/AP count, n-bit multiplication | 11n^2 - 5n - 1 -> **2735** for n = 16 | commands | [SIMDRAM] Appendix C, Table 5 | Published formula; 2735 derived | Per row-wide 16-bit multiply. |
| D3 | AAP/AP counts used by OptiPIM | mul 7n^2 + 1 = 1793; add 5n + 1 = 81 | commands | OptiPIM code `simulator/src/pim_codegen/impl/simdram.cpp` lines 56-58 ("We emulate 7n^2+1 MAJ operations"); 81 inferred from addLat (R5) | Code; not in any paper | Differs from D1/D2. OptiPIM paper only says add is Theta(P), mul Theta(P^2) (Sec. 2.2). |
| D4 | tAAP (latency of one AAP) | 49 (with split row decoder); 80 naive (= 2 tRAS + tRP) | ns | [AMBIT-AR] Sec. 5.3, DDR3-1600 (8-8-8): "reduces the latency of AAP from 80 ns to 49 ns"; second ACT is "4 ns larger than tRAS" | Published (DDR3) | OptiPIM also states "each AAP takes around 50 ns [SIMDRAM]" ([OPTIPIM] Sec. 2.2). No HBM2E tAAP is published (NOT FOUND); tRAS + 4 ns + tRP with HBM2 timing (S12) = 49 ns (derived, same recipe). |
| D5 | Energy per AAP | NOT FOUND as a single number. SIMDRAM: CACTI, "each additional simultaneous row activation increases energy consumption by 22%" ([SIMDRAM] Sec. 7.2). Ambit per-op energy: not 1.6, and/or 3.2, nand/nor 4.0, xor/xnor 5.5 nJ/KB vs DDR3 interface 93.7-137.9 nJ/KB ([AMBIT-AR] Table 3). | nJ/KB of result | Published (per op) | Derived: not = 2 AAPs ([AMBIT-AR] Fig. 8), so ~0.8 nJ/KB per single-wordline AAP = 0.098 pJ/bit = **25 pJ per 256-lane PE per AAP** (DDR3, 55 nm model). With HBM2 activation 909 pJ/1 KB (S8) and +22 % per extra wordline, a TRA-AP is 909 x 1.44 = 1309 pJ per 1 KB row (derived). |
| D6 | Concurrency in SIMDRAM evaluation | 1, 4, 16 banks (of 16 in one channel); one computing subarray per bank; 65,536 lanes per bank (8 KB row) | - | [SIMDRAM] Sec. 6 + Table 2 (DDR4-2400, 1 ch, 1 rank, 16 banks, 8 KB row) | Published | No SALP used (footnote 5). |
| D7 | SALP concurrency | MASA: multiple subarrays activated per bank; 8 subarrays-per-bank default, swept 1-128 | - | [SALP] Sec. 6 and Sec. 8 config (default "8 subarrays-per-bank"), Sec. 9.2 Fig. 14 | Published | Upper bound on simultaneously active subarrays in a published design. |
| D8 | RowClone FPM (intra-subarray row copy), 4 KB | 90 ns, 0.04 uJ | per copy | [ROWCLONE] Table 3 (DDR3-1066), Fig. 6 | Published | Copy inside one subarray (reload into the same PE). |
| D9 | RowClone PSM inter-bank / intra-bank, 4 KB | 540 ns, 1.1 uJ / 1050 ns, 2.5 uJ (baseline memcpy 1046 ns, 3.6 uJ) | per copy | [ROWCLONE] Table 3 | Published | Weight reload into another bank ("pipelined reload"). |
| D10 | LISA-RISC inter-subarray copy, 8 KB | 148.5 / 196.5 / 260.5 ns and 0.09 / 0.12 / 0.17 uJ for 1 / 7 / 15 hops; RC-InterSA 1363.75 ns, 4.33 uJ; RC-IntraSA 83.75 ns, 0.06 uJ | per copy | [LISA] Table 1 (DDR3-1600, 16 subarrays/bank, 512-row subarrays) | Published | Partial-sum movement between PEs in different subarrays of one bank. Derived: 8 ns per extra hop ((196.5 - 148.5)/6). |
| D11 | SIMDRAM data-movement overhead | intra-bank (LISA) 0.39 % avg latency; inter-bank (RowClone PSM) 17.5 % avg | % of op latency | [SIMDRAM] Sec. 7.6, Fig. 13 | Published | Sanity check for D8-D10. |
| D12 | Bank-level buffer (D6 "one input buffer per bank") | HBM-PIM: one PIM unit per **2 banks**; GRF = 16 x 256-bit registers (8 per bank: GRF_A even, GRF_B odd) = 512 B; SRF 16 x 16-bit; CRF 32 x 32-bit; 8 PIM units per pCH; 250-300 MHz | - | [HBM-PIM] Sec. IV-A (p. 47-48), Table IV, Table V | Published | A real device has a 256 B register buffer per bank, not a large buffer. Energy per GRF access: NOT FOUND (only relative MAC energy, Table I, and power breakdown, Fig. 11). Otherwise the row buffer (1 KB per PC-bank) is the bank's buffer. |

## 4. MAGIC (ReRAM) table

| # | Parameter | Value | Unit | Source | Pub./derived | Maps into model |
|---|---|---|---|---|---|---|
| M1 | MAGIC NOR delay | 1.3 (at V0 = 1 V; memristor switching 1 ns) | ns | [MAGIC14] Sec. V, Fig. 5(b) (0.18 um CMOS, VTEAM) | Published | One NOR row-operation step. |
| M2 | NOR energy and delay used in FloatPIM | E_NOR 0.29 fJ, T_NOR 1.1 ns; E_set 23.8 fJ, E_reset 0.32 fJ; search 5.34 pJ / 1.5 ns | per cell (per lane) | [FLOATPIM] Sec. 6, inline table before Sec. 7 (p. 809-810); VTEAM parameters Table 1 | Published | Per-lane energy; a 256-lane PE-wide NOR = 256 x 0.29 fJ = 74 fJ, plus output initialization (derived). |
| M3 | MAGIC NOR energy/latency per `talati2016logic` | NOT VERIFIED (paper not accessible) | - | bib `talati2016logic` | - | Cited by the paper; could not check. |
| M4 | ReRAM cell write (SET/RESET) | 1 ns switching for 1 V RESET / 2 V SET pulses; energy E_set 23.8 fJ, E_reset 0.32 fJ | ns, fJ | [FLOATPIM] Sec. 7.1 and the table in M2; [MAGIC14] Sec. V | Published (device-model values) | Writing weights/inputs into a crossbar row. Measured-device write latency/energy: NOT FOUND in the papers read. (PipeLayer numbers quoted by FloatPIM Sec. 7.2: read/write 29.31 / 50.88 ns, 1.08 pJ / 3.91 nJ per spike, a different, multi-bit device.) |
| M5 | Endurance | sensitivity at 10^9 and 10^15 writes per cell | writes | [FLOATPIM] Sec. 7.8 | Published (assumed values, not a measured device) | Lifetime check only. |
| M6 | Crossbar size | 512 x 512 (also 1024 x 1024) mats for MAGIC; 1K x 1K blocks (FloatPIM); 128 x 128 (ISAAC, PUMA analog) | cells | [SIMPLER] Sec. II-A; [FLOATPIM] Sec. 5 + Table 2; [ISAAC] Table I; [PUMA] Table 3 | Published | 256 x 256 lies inside the published range 128-1024. |
| M7 | Tile organization with buffer (ISAAC) | eDRAM buffer 64 KB, 2 banks, 256-bit bus, 20.7 mW, 0.083 mm^2; eDRAM-to-IMA bus 384 wires, 7 mW; tile at 1.2 GHz; crossbar read cycle 100 ns; IR 2 KB per IMA | as stated | [ISAAC] Table I, Sec. VI | Published | Per-tile input buffer. Energy per access NOT published; derived upper bound if one 256-bit access per 1.2 GHz cycle at 20.7 mW: 17.25 pJ per 256-bit access (assumption, not in paper). |
| M8 | Tile organization with buffer (PUMA) | Tile data memory 64 KB eDRAM, 17.66 mW; tile memory bus 384 bits, 7 mW; tile at 1 GHz, 32 nm | as stated | [PUMA] Table 3 | Published | Second source for M7. |
| M9 | FloatPIM tile | 256 blocks of 1 Mb per tile, 0.96 mm^2, 7.64 mW; 32 tiles = 8 Gb | as stated | [FLOATPIM] Table 2 | Published | A published 8 Gb digital ReRAM PIM chip. |

## 5. Reproduction of legacy dram.json values

Gate counts of the netlists (`ESO/MILP-Scheduling/data/`), counted with `awk` over all gate lines:

| Netlist | Gates |
|---|---|
| `MAJORITY-NOT/add16_MAJ-NOT.txt` | 168 (123 MAJ3, 45 NOT) |
| `MAJORITY-NOT/mul16_MAJ-NOT.txt` | 3187 (2596 MAJ3, 591 NOT) |
| `MAGIC-NOR/adder_16bit.txt` | 162 (89 NOR2, 29 NOR3, 44 NOT) |
| `MAGIC-NOR_iscas85/c6288.txt` (ISCAS-85 16x16 multiplier; there is no other MAGIC multiplier netlist) | 1970 (996 NOR2, 873 NOR3, 101 NOT) |

The legacy latency values come from OptiPIM: `ESO/Baselines/OptiPIM/data/dram.json` has the same `dataWidth`, `PEBandWidth`, `SysBandWidth`, `mulLat`, `addLat`, `rowAct`, `interColTransLat`, `interPETransLat` (OptiPIM uses numRow = numCol = 8192). The energy keys are not in OptiPIM.

| # | Key | Legacy | Reproduced? | Derivation | Unit |
|---|---|---|---|---|---|
| R1 | `rowAct` | 27 | **No** (provenance = OptiPIM `data/dram.json`). | Not equal to any Table 2 combination: tRAS + tRP = 24 (OptiPIM's own `rowActLat` default in `analytical.py` line 115), tRAS + 4 + tRP = 28 (Ambit recipe). OptiPIM's `hbm_pim.json` uses 25 instead (R5). | cycles (1 ns, S15) per AAP/AP |
| R2 | `mulLat` | 48411 | **Yes, exactly**: 48411 = 1793 x 27 = (7n^2 + 1) x rowAct, n = 16 (D3) | OptiPIM's emulated AAP count, not SIMDRAM's 2735 (D2). With SIMDRAM counts: 2735 x 27 = 73,845 cycles. | cycles per row-wide 16-bit multiply (all lanes) |
| R3 | `addLat` | 2187 | **Yes, exactly**: 2187 = 81 x 27 = (5n + 1) x rowAct | 5n + 1 is not SIMDRAM's 8n + 1 (D1); with SIMDRAM: 129 x 27 = 3483. | cycles per row-wide 16-bit add |
| R4 | `mulEnergy_maj` | 3920.896 | **Yes, exactly**: 3920.896 = 2735 x 1.4336 = (11n^2 - 5n - 1) x e_AAP | Uses SIMDRAM Table 5 count (D2). The factor **1.4336 per AAP is not found in any source** read; unit therefore unknown (pJ per row-wide AAP if the model's energies are pJ). | (unknown unit) per row-wide 16-bit multiply |
| R5 | `addEnergy_maj` | 184.94 | **Yes, to 0.003 %**: 129 x 1.4336 = 184.9344 (stored rounded up to 184.94) | Same e_AAP and SIMDRAM count 8n + 1 (D1). | same |
| R6 | `mulEnergy_magic` | 3013.34 | **No.** Observed: 3013.34 / 188.33 = 16.0003, i.e. mul = n x add (shift-and-add with n = 16 adds; 3013.34 / 16 = 188.334). | Tried gates (162, 1970), cells (471), cycle formulas (12n+1, 13n, 9n, 13n^2-14n+6) x {0.29, 0.32, 23.8 fJ and sums} x {1, 16, 240, 256, 1024 lanes}: no match within 1 %. | unknown |
| R7 | `addEnergy_magic` | 188.33 | **No.** Per gate it would be 1.1625 (162 gates); no cited per-gate energy matches. | | unknown |
| R8 | `interColTransLat` / `interPETransLat` | 5 / 15 | **No.** OptiPIM's analytical model says "Following two parameters are not used" (`analytical.py` line 117). | No source. LISA gives 8 ns per extra subarray hop and RowClone FPM 90 ns per 4 KB (D8, D10) if real values are needed. | cycles |
| R9 | `dataWidth`, `PEBandWidth`, `SysBandWidth` | 16, 256, 256 | Yes (as OptiPIM inputs). 256 bit/cycle = HBM2 128-bit channel at 2 Gb/s (S17) and the 256-bit bank datapath (S18). | | bits, bits/cycle |
| R10 | `numRow` 240, `numCol` 256 | | Model choice (256-row PE minus 16 scheduler rows); see G-deviations 1 and 4. | | rows, columns |
| R11 | `BandwidthEnergy` | 0.000005 | **No.** Not used in GA code. | | unknown |
| R12 | `inLoadingWeight` / `outTransWeight` (knobs.json) | 3.98 | **Close, not exact**: [OCONNOR17] prints 3.97 pJ/bit (S1). | Kept as E_data by the user's decision. | pJ/bit |

Inconsistency inside dram.json: the SIM-DRAM **latencies** use OptiPIM's 7n^2+1 / 5n+1 command counts, while the SIM-DRAM **energies** use SIMDRAM's 11n^2-5n-1 / 8n+1. The two keys describe different command sequences for the same operation.

## 6. Open items

1. **e_AAP = 1.4336** (behind R4/R5): source and unit unknown. Candidates from cited papers do not equal it: 909 pJ per 1 KB ACT ([OCONNOR17]); 1309 pJ per 1 KB TRA (derived, D5); ~25 pJ per 256-lane AAP (derived from Ambit, D5).
2. **MAGIC energies (R6/R7)**: not reproduced. Only the ratio mul/add = 16 is explained. `talati2016logic` could not be read; it may hold the per-add value.
3. **rowAct = 27 cycles (R1)**: no derivation; OptiPIM's HBM-PIM file uses 25 with the same 7n^2+1 / 5n+1 counts (44825 = 1793 x 25, 2025 = 81 x 25).
4. **Latency vs energy command counts disagree** (Section 5 note). Choose one sequence (SIMDRAM Table 5 is the published one).
5. **OptiPIM timing (S14) is faster than published HBM2** (tRAS 17 vs 29-33 ns; tRC < tRAS + tRP).
6. **E_data double counting**: 3.97 pJ/bit already contains row activation and on-die movement (S1). If E_local (S4) and activation (S8) are also billed for host-loaded data, the same bits pay twice.
7. **Geometry concurrency**: the model's 4096 independently-operating 256x256 PEs per bank have no published counterpart; published bounds are one 1 KB row per bank (SIMDRAM) or 8 subarrays per bank (SALP/MASA), with lockstep over at least 256 B (partial activation) or the whole 1 KB row (standard HBM).
8. **2 GiB variant**: no published device with 32 banks x 8 MiB per channel.
9. **NOT FOUND**: HBM2E tAAP; energy per HBM-PIM GRF access; measured ReRAM write energy/latency for a 1-bit MAGIC cell; per-access energy of ISAAC's eDRAM (only power); `BandwidthEnergy`; `interColTransLat`/`interPETransLat`.
10. Not verified: `kvatinsky2015vteam`, `DUEL` (DUAL, MICRO 2020), `talati2016logic` - all paywalled.

---

## 7. Values used in dram.json (rev1, session A, 2026-12-07)

| dram.json key | Value | Source / status |
|---|---|---|
| `io.E_data_pJ_per_bit` | 3.97 | [OCONNOR17] Sec. 1 prints 3.97 pJ/bit (user decision 2026-12-07: use the cited value instead of the earlier 3.98) for an HBM2 access (activation + on-die movement + I/O). Used for every transfer host <-> PE, in fitness, evaluation and every baseline. |
| `io.E_local_pJ_per_bit` | 1.62 | Derived: bank-internal movement 1.51 + row activation 0.111 pJ/bit, [OCONNOR17] Table 3 (HBM2). Used only with the input buffer (D6): a unique bit pays E_data - E_local once to reach the bank buffer, each copy pays E_local. With no replication this equals E_data. |
| `io.chBW_bits_per_ns` | 409.6 | HBM2E 51.2 GB/s per channel ([MICRON-HBM2E]). Latency only. |
| `geometry` 8 x 32 x 4096 x 256x256 | 8 GiB | Decision D2; capacity consistent with an 8 GB HBM2E stack (Section 2). |
| `substrates.majority.concurrentPEsPerBank` | 32 | One 1 KB row (32 PEs of 256 columns) active per bank, as in [SIMDRAM] (one subarray per bank, no SALP). Latency only. |
| `substrates.magic.concurrentPEsPerBank` | 4096 | ReRAM crossbars have their own drivers and operate concurrently ([ISAAC], [PUMA]). Latency only. |
| `substrates.majority.E_array_write_pJ_per_bit` | 0 | DRAM write is inside E_data. |
| `substrates.magic.E_array_write_pJ_per_bit` | 0.0238 | ReRAM SET energy 23.8 fJ (Section 4). |
| `E_mul_pJ`, `E_add_pJ` (both substrates) | 3013.34 / 188.33 (MAGIC), 3920.896 / 184.94 (SIM-DRAM) | **Unchanged legacy values.** SIM-DRAM = SIMDRAM Table 5 command counts x 1.4336 (unit unverified); MAGIC not reproduced (open items 1-2). Kept until the authors decide. |
| `L_mul_ns`, `L_add_ns` | 48411 / 2187 | **Unchanged legacy values** (OptiPIM preset: (7n^2+1) x 27 and (5n+1) x 27 cycles of 1 ns). SIMDRAM Table 5 x 49 ns would give 134015 / 6321 ns (open item 4). |

## 8. Inter-subarray copies (session B, 2026-12-07)

These values are used only to score converted bank-level baseline mappings (OptiPIM and its HEUR traces). A layer's column that is taller than one subarray pulls each operand use into the compute subarray by a row copy (Baseline-Papers/OptiPIM/GUIDE.md, rule 2). Our own mappings never copy.

| dram.json key | Value | Source / status |
|---|---|---|
| `substrates.majority.LISA_copy` | 0.09 / 0.12 / 0.17 µJ and 148.5 / 196.5 / 260.5 ns per 8 KB row (65,536 bits) for 1 / 7 / 15 hops | Published: D10, [LISA] Table 1 (LISA-RISC). Linear interpolation between the table points, linear extrapolation beyond 15 hops. Energy is applied per bit to our 256-bit PE rows. |
| `substrates.magic.E_intra_pJ_per_bit` | **0.80292** (2026-12-08, user decision: read + in-bank H-tree + RESET/SET; history in the table below) | **Derived** from published values only, for the full tile-buffer copy path (table below). |
| `substrates.magic.intraCopy` | 2 bus crossings at 460.8 bit/ns per tile + 2.2 ns row write | **Derived** (table below). Per row copy of one PE: `2 × 256 bit × (PEs of the tile copying at once) / 460.8 bit/ns + 2.2 ns`; the bus is shared by the layer's PEs in that tile, spread evenly over the chip's 256 tiles. |

**MAGIC inter-crossbar copy, per bit (D24).** Path: source row → tile bus → eDRAM buffer write → eDRAM read → tile bus → destination cell write.

| Term | Value (pJ/bit) | Source |
|---|---|---|
| tile bus, ×2 | 2 × 0.01519 | [ISAAC] Table I: eDRAM-to-IMA bus 384 wires, 7 mW, tile at 1.2 GHz → 7 mW / 1.2 GHz / 384 bit (M7, W7) |
| eDRAM buffer write + read, ×2 | 2 × 0.06738 | [ISAAC] Table I: eDRAM buffer 20.7 mW, 256-bit bus, 1.2 GHz → 20.7 mW / 1.2 GHz / 256 bit (M7; one access per cycle, the upper bound noted in M7) |
| destination cell write | 0.0238 | E_set 23.8 fJ, [FLOATPIM] (M2, M4) |
| destination cell initialisation (RESET before the write) | 0.00032 | E_reset 0.32 fJ, [FLOATPIM] (M2, M4); added 2026-12-08 (user decision) |
| ~~tile bus ×2 + eDRAM write/read ×2 (0.16477)~~ | replaced 2026-12-08 | replaced by the in-bank H-tree term below (user decision) |
| **H-tree movement inside the bank** | **0.754** | **Derived.** LerGAN (Mu et al., MICRO 2018, Table IV "Hardware Configurations", ReRAM main memory, 2 GB per bank, 128 MB per tile): "H-Tree 29.9ns latency, 386pJ energy" per H-tree access; interconnect modelled with CACTI 6.5, device values from DESTINY. The paper prints no transfer width: 386 pJ / 512 bits = 0.754 pJ/bit, taking 512 bits = the bits read in parallel in Marinella et al.'s digital ReRAM array (Sec. III.G, "512 bits read in parallel"); with 1024 bits it would be 0.377. Read at storage.cs.tsinghua.edu.cn/papers/micro18-lergan.pdf. User decision 2026-12-08 |
| source row read (array + sense amp) | 0.0248 | Marinella et al., IEEE JETCAS 8, 2018, Table IV: "Read: 1MB ReRAM 208 nJ" over 1024×1024×8 bits (Sec. III.G: array 166 nJ + sense amps 5 fJ per bit), digital 1S1R ReRAM, arXiv 1707.09952v2; added 2026-12-08 (user decision, option b) |
| **sum used** | **0.80292** | read 0.0248 + H-tree 0.754 + RESET 0.00032 + SET 0.0238 (dram.json `magic.E_intra_pJ_per_bit`). History: 0.0238 (session B) → 0.18895 (D24, tile path) → 0.21407 (+ read, RESET) → 0.80292 (H-tree, 2026-12-08). The copy latency still uses the tile-bus model (`magic.intraCopy`) |

No published energy for moving data between ReRAM mats inside one bank was found (searched 2026-12-08: Xu HPCA'15, FloatPIM, RACER, Marinella, DATE'11 Xu et al.; DATE'11 includes H-tree routing in a per-access read energy of unknown width).

Latency per row copy: 2 × 256 bit / 460.8 bit/ns = 1.11 ns per PE on the bus (W7), plus the 2.2 ns row write (W8, [FLOATPIM] Sec. 4.1 + Sec. 7.1).

**Literature search (≤ 30 min, 2026-12-08), for a published per-bit inter-crossbar copy energy.** None found: no paper we could read prints the energy of copying a row between two ReRAM crossbars. Printed values that exist are for copies **inside one array** or are not per bit, so D24's "use a published value if it is larger" does not apply:
- Singh et al., "In-Memory Mirroring: Cloning Without Reading", VLSI-SoC 2024 (arXiv 2407.02921, Sec. V.C, Table II): read + write-back copy ≈ 18–23 pJ per bit, in-array clone ≈ 10 pJ per bit. Device-level JART VCM simulation of a single cell with a 20 pJ SET (our device model: 23.8 fJ, FloatPIM), same crossbar, no bus or buffer; not comparable to our device constants.
- Sun et al., Micromachines 15(6):770, 2024, Table 6: IMPLY peer movement 0.235 pJ per operation, inside one array (PSpice).
- RACER (MICRO'21), FloatPIM (ISCA'19, "N+1 cycles for N-bit transfer", no energy), Du Nguyen et al. DTIS'17 (1–3 fJ per bit at a 5 nm memristor node), Marinella et al. JETCAS'18 (1 MB read 208 nJ / write 676 nJ, communication per bit not stated), IMP ASPLOS'18 and PUMA (power only): no per-bit inter-crossbar copy energy.

## 9. Compute energy per lane (rev1, 2026-12-07; replaces the E_mul/E_add rows of section 7)

Charged per 16-bit addition **per column (lane)**; a multiplication is `mulAsAdds` = 16 additions (shift-and-add, user decision). SIM-DRAM charges all 256 columns of a PE (an activation charges every bitline of the row); MAGIC charges only the columns the mapping uses (only those cells switch). Survey of candidates: `compute_energy_survey.md`.

| Key | Value | Derivation and sources |
|---|---|---|
| `majority.E_add_pJ_per_lane` | 3.1494 | 129 commands (8n+1, SIMDRAM ASPLOS'21 Table 5, https://arxiv.org/pdf/2105.12839) × 0.0977 pJ per lane per command (Ambit MICRO'17 Table 3: every bulk operation = 0.8 nJ/KB per command; https://arxiv.org/pdf/1611.09988) × 256/1024. The last factor scales the activation energy by bitline length: Ambit's subarrays have 1024 rows ("typical subarray size of 1024 rows", Ambit Sec. 5), our PE has 256, and the activation energy is proportional to the bitline capacitance switched (Chatterjee HPCA'17: "proportional to the number of bitlines"; per bitline it grows with the cells on it). The scaling is linear in bitline length per lane; the quadratic (rows × columns) scaling of a whole array is already contained in charging 256 lanes. |
| `majority.L_add_ns` | 6321 | 129 commands × 49 ns (Ambit AAP latency). |
| `magic.E_add_pJ_per_lane` | 1.9748 | 162 gates (118 NOR + 44 NOT; 16-bit adder netlist `MILP-Scheduling/data/MAGIC-NOR/adder_16bit.txt`, as in Talati TNANO'16) × (0.5 × 23.8 fJ + 0.29 fJ). 23.8 fJ = SET of the output cell before a gate, 0.29 fJ = NOR evaluation (FloatPIM ISCA'19 Table). The SET is paid only when the output cell holds 0 before initialisation; with random data that is half the cells (factor 0.5). |
| `magic.L_add_ns` | 210.6 | 162 gates × 1.3 ns (MAGIC NOR, Kvatinsky TCAS-II'14); output cells are initialised in bulk, so initialisation adds no per-gate cycle. |
| `mulAsAdds` | 16 | n-bit shift-and-add multiplication (user decision). |

## 10. Writing weight copies into the arrays (P3b A2-6, session A2, 2026-12-07)

Used only on the layer-group fallback path (a model that does not fit even with passes): the
unique weight bits cross the host link (timed since P3), and then every replicated copy is
written from the bank (tile) buffer into the arrays of the receiving banks. Banks write in
parallel; copies are spread evenly over the group's banks. Model:
`t_array_write(G) = array_bits(G) / (banks(G) × array_write_bw_per_bank)`, added to the reload
time of the step (pipelined: overlapped with the previous group's compute, D4b/D19).

| # | Parameter | Value | Unit | Source (exact location) | Pub./derived | Maps into model |
|---|---|---|---|---|---|---|
| W1 | Data per column WRITE per pseudo-channel | 256 bit (BL4 on 64 DQ, 2 tCK) | bit | [MICRON-HBM2E] "Pseudo Channel Mode", PDF p.4: "Each WRITE or READ operation lasts for two clock cycles and transfers 256 bits of data as a burst of four (BL4) on 64 DQs" | Published | 32 WRITEs per 1 KB (8192-bit) row (G4). [JESD235A] 3.2.1 prints a 128-bit prefetch per PC; we use Micron's HBM2E value |
| W2 | tCCD_L (same bank group) | 4 | ns | [OCONNOR17] Table 2 and Sec. 2.3 ("tCCDL =4 ns"); [HBM-PIM] Sec. III-B: "tCCD S (2 tCK) is typically a half of tCCD L (4 tCK)" | Published | consecutive WRITEs to one bank |
| W3 | tRCD, tWL, tBURST, tWR, tRP | 16, 2, 2, 16, 16 | ns | [OCONNOR17] Table 2 (HBM2) | Published | row open, write latency, burst, write recovery, precharge |
| W4 | **One 1 KB row written in one bank** | **176** (= 16 + 31×4 + 2 + 2 + 16 + 16) | ns | derived from W1–W3 | Derived | `majority.arrayWrite`: 8192 bit / 176 ns = 46.5 bit/ns per bank |
| W5 | Banks written while others run | yes | — | [MICRON-HBM2E] PDF p.4: "Row activation and precharge operations can be initiated in parallel on the row command bus without impacting reads or writes"; [HBM-PIM] Sec. III-A/B: in all-bank mode "each bank can operate at every tCCD L" | Published | banks write in parallel, each from its own buffer (D6) |
| W6 | Activation limit | tFAW 12 ns with 8 ACTs, tRRD 2 ns | ns | [OCONNOR17] Table 2 | Published | not binding: one ACT per 176 ns row per bank |
| W7 | ReRAM tile memory bus | 384 bits per cycle, 1.2 GHz (ISAAC); 384 bits, 1 GHz (PUMA) | bit, GHz | [ISAAC] Table I (M7); [PUMA] Table 3 (M8) | Published | `magic.arrayWrite`: 384 bit per 0.833 ns = 460.8 bit/ns per bank/tile |
| W8 | ReRAM crossbar row write | 2 cycles (SET phase, RESET phase) × T_NOR 1.1 ns = 2.2 ns | ns | [FLOATPIM] Sec. 4.1, p.806 ("row-parallel write operation that writes the same value to all rows only in two cycles"); Sec. 7.1, p.810 (T_NOR 1.1 ns) | Derived | not binding: crossbars have their own row drivers ([FLOATPIM] Sec. 4.4), so 4096 crossbars × 256 bit / 2.2 ns far exceeds the bus |
| W9 | Not used (recorded) | RowClone FPM 90 ns per row (same subarray, same columns, DDR3); PSM 540 ns per 4 KB; LISA RBM per hop (section 8) | — | [ROWCLONE] Table 3; [LISA] Table 1 | Published | Faster for extra copies in the same columns of one subarray, but cannot shift a copy to other columns; kept as a possible refinement, not modelled |
| W10 | NOT FOUND | HBM2E tCCD_L and tWR in ns; a cap on concurrent ReRAM crossbar writes | — | — | — | we use the HBM2 timings (W2, W3) |

## 11. P7 hardware sweep configurations (session C4, 2026-12-08)

`tools/hw_sweep.py make` writes one dram.json per configuration (channels × rows per PE × input
buffer) into `results_rev1/sweep/<cfg>/dram.json`; every other value is section 7's. What each
axis changes and where it is published:

| # | Axis | Values | Source | Status | Maps into model |
|---|---|---|---|---|---|
| H1 | Channels per stack | 8 (HBM2E, G1); **16** (HBM3: 16 channels of 64 bits, 2 pseudo-channels each, 6.4 Gb/s per pin, JEDEC JESD238, Jan. 2022; read via The Register 2022-01-28 and Synopsys' HBM3 bulletin, the standard itself was not readable) | as stated | Published (secondary for HBM3) | `geometry.numChannels`; per-channel bandwidth stays 409.6 bit/ns = 64 × 6.4 Gb/s (HBM3) = 128 × 3.2 Gb/s (HBM2E, S16) |
| H2 | Channels per stack | **4**: no HBM or PIM DRAM device with 4 channels found. The closest published stacked part is Wide I/O DRAM (Samsung ISSCC 2011, 4 × 128 I/O channels, 12.8 GB/s; abstract only, not verified), whose channels are far slower than 409.6 bit/ns | — | **NOT FOUND** (rule 9): the 4-channel rows are a sensitivity point, not a device | same field |
| H3 | Rows per PE | 256 (default, D19); **512** | DRAM: 512-row subarrays and 512 × 512 mats in HBM2 ([OCONNOR17] Sec. 2.2; [CHATTERJEE17] Sec. III), G6/G7. ReRAM: "Reasonable sizes of RRAM arrays are 512 × 512 and 1024 × 1024" and evaluation on 512 × 512 MAGIC arrays (Haj-Ali et al., IMAGING, IEEE TCAS-I 65(12), 2018, Sec. III-E, Table IV, Sec. V); 22 nm ReRAM CIM macro with 512 × 512 subarrays (Xue et al., ISSCC 2020, 15.4, via the survey arXiv 2109.03934 Table 3, primary not read) | Published | `numRowPhysical`; PEs per bank halve at a fixed capacity; our row budget = rows − 16 |
| H4 | SIM-DRAM add energy at 512 rows | 3.1494 × 512/256 = 6.2988 pJ per lane | section 9: Ambit's 1024-row per-command energy is already scaled by the bitline length (256/1024); 512 rows → 512/1024 | Derived | `majority.E_add_pJ_per_lane`; latency (49 ns per AAP) unchanged |
| H5 | MAGIC values at 512 rows | unchanged | per-cell SET/NOR energies and gate delays (section 9, M-rows) do not depend on the array height | Derived | — |
| H6 | MAGIC concurrency | every crossbar of a bank (= pesPerBank of the configuration) | as at the default (4096 = 4096) | Same rule | `magic.concurrentPEsPerBank` |
| H7 | Input buffer | on (D6) / off | D6 | — | `inputBuffer` |

## 12. Ramulator check timings (session C5, P7b, 2026-12-08)

Used only by the cycle-level check (`tools/ramulator/make_config.py`), not by the cost model. The
simulator gets every timing in ns (converted to cycles of tCK = 0.625 ns, 3.2 Gb/s per pin, S16);
OptiPIM's `HBM3_2Gbps` preset (S14) is not used. Values already cited above: tCL, tRCD, tRP, tRAS,
tRC (S12), tWR, tWL, tBURST (W3), tCCD_L (W2), tRRD and tFAW with 8 activates (W6), 256-bit bursts
and 32 columns per 1 KB row (W1, G4), 32 banks per channel (G3), 512-row subarrays (G6).

| # | Parameter | Value | Unit | Source (exact location) | Pub./derived | Use |
|---|---|---|---|---|---|---|
| C5-T1 | tCCD_S | 2 | tCK (1.25 ns at 3.2 Gb/s) | [HBM-PIM] Sec. III-B ("tCCD S (2 tCK) is typically a half of tCCD L (4 tCK)"); [OCONNOR17] Table 2 prints 2 ns for its 1 GHz HBM2 clock, i.e. also 2 tCK | Published | column commands to different bank groups; = one BL4 burst (W1), so a pseudo-channel streams at its full 204.8 bit/ns. Taking O'Connor's 2 ns at our 0.625 ns clock instead would cap a channel at about 205 bit/ns, half of S16 |
| C5-T2 | tWTR_S / tWTR_L | 3 / 8 | ns | [OCONNOR17] Table 2 ("tWTRl=8, tWTRs=3"); same in [CHATTERJEE17] Table II | Published | write-to-read turnaround |
| C5-T3 | tRTP_S / tRTP_L | 3 / 4 | ns | [CHATTERJEE17] Table II ("tRTPl=4, tRTPs=3") | Published | read to precharge |
| C5-T4 | tREFI | 3.9 | µs | [OLGUN24] H. Olgun et al., "Read Disturbance in High Bandwidth Memory: A Detailed Experimental Study on HBM2 DRAM Chips", DSN 2024, Sec. II p.3 ("issue a REF command on average every 3.9μs"), citing JESD235D | Published | refresh interval (only if refresh is on) |
| C5-T5 | tRFC (all-bank refresh) | **NOT FOUND** | — | JESD235C/D Table 68 is not openly readable; secondary sources (DRAMsim3 issue #66: 350 ns for 8 Gb) are not citable | — | **refresh off** in the check (`experiment.json` `ramulator.refresh`) |
| C5-T6 | tFAW window size | 8 activates | — | [OCONNOR17] Table 2 ("activates in tFAW 8"); [CHATTERJEE17] Table II and Sec. V and Asifuzzaman et al. ICCAD'21 Table I use a 4-activate window (tFAW 16 ns) | Published (sources differ) | we keep W6 (8 in 12 ns), as the cost model's source |
| C5-T7 | Row-wide AAP in the simulator | BKRD with a row switch: PRE + ACT + SASEL + BKRD | — | OptiPIM simulator `simdram.cpp` (its SIMDRAM emulation of one MAJ/AAP command) | Code | latency from the timings above, instead of the cost model's 49 ns per AAP (D4) |
| C5-T8 | Energy of one row-wide AAP | 200.0 (= 3.1494 / 129 × 8192) | pJ | section 9: E_add per lane / (8n+1) commands, × 8192 lanes of a 1 KB row (an activate drives the whole row, G7) | Derived | simulated energy = AAP commands × 200 pJ |
| — | Not used by any issued command | nRTW, nRFCSB, nRREFD, nREFISB | — | — | — | set to 0 in the config (the spec requires a value) |
