# License notice for this folder

This folder holds modified copies of files from two upstream projects, plus one new file
derived from them. It is **not** covered by the license of the rest of this repository.

| Upstream | License | Copy here |
|---|---|---|
| **OptiPIM** (J. Liu et al., ISCA 2025), commit `9be8f9a`: its PIM extension of Ramulator 2 | GNU GPL v3 (`LICENSE`) | `src/dram/impl/HBM3_PIM.cpp`, `src/dram_controller/impl/pim_dram_controller.cpp`, `src/pim_codegen/layout.h`, `src/pim_codegen/codegen.h`, `src/pim_codegen/CMakeLists.txt` |
| **Ramulator 2.0** (SAFARI Research Group, ETH Zürich and Carnegie Mellon University, 2023) | MIT (`LICENSE.ramulator2-MIT`) | `src/dram_controller/impl/plugin/cmd_counter.cpp`, `src/dram_controller/impl/refresh/all_bank_refresh.cpp` |
| New file, written for this project from OptiPIM's `simdram.cpp` | GNU GPL v3 | `src/pim_codegen/impl/pimweave.cpp` |

- Every change to an upstream file is marked `[C5 PimWeave]` in the source.
- These files are distributed under the licenses above. The OptiPIM-derived files and the new file stay under the GNU GPL v3.
- `../build.sh` copies the upstream simulator and lays these files over it. The rest of the simulator is not copied into this repository.

The Python tools in `GA-Mapping/tools/` that write traces and configs and read the simulator's output are part of this repository and are under its own license. They do not include upstream code.
