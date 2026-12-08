# Prompt for session A2 — weight-stationary passes (option B)

Paste everything below the line into a new Claude Code session started in
`/blue/rewetz/vkamineni/Projects/ESO`.

---

Run session A2 of CODE_IMPLEMENTATION_PLAN.md: Phase P3b, weight-stationary passes (option B, decision D20).

Your first deliverable is a plan, not code. Write a detailed task plan into the Phase P3b section of
`CODE_IMPLEMENTATION_PLAN.md` (in this main checkout), then stop and ask me to approve it. Code only
after I approve.

Read first:
1. `CODE_IMPLEMENTATION_PLAN.md`: the "Rules every session follows" (1–9), decisions D2, D4, D4b,
   D5, D12, D14, D19 and D20, Phases P3 and P3b, and the re-score warning at the top.
2. `docs/weight_passes_plan.html`: the design page (open it as text). Sections 1–3 (the levels,
   current vs proposed process, equations), 4 (estimates), 6 (implementation outline), 9 (compute
   energy) and 10 (knobs).
3. `paper.md`: the reasoning the paper will use (§2–§7). The implementation must make these
   statements true, and the unit tests must prove them.
4. The code on branch `rev1` (session A's work is merged): `GA-Mapping/Genetic_Algorithm/cost_model.py`,
   `ga_optimizer.py`, `allocator.py`, `cli.py`; `GA-Mapping/tools/fit_report.py`,
   `GA-Mapping/tools/passes_estimate.py`; `GA-Mapping/bench/ga_bench.py`; tests in `GA-Mapping/tests/`;
   `GA-Mapping/data_config/dram.json` and `dram.sources.md`.

What option B is: N, P, Q (K, P for GEMM problems `[N, K=1, P, Q, R]`) get a fourth factor, L3, the
outermost level, which counts passes. T = N3·P3·Q3. A group of crossbars keeps its weights and
processes T groups of outputs one after another, overwriting only its input and output rows. Per
layer: crossbars and weight copies drop by T, compute time grows by T (per pass the SIM-DRAM wave
rule still applies), and the input and output bits and the energy stay the same. T = 1 is today's
model exactly. The GA searches T together with the other factors. The allocator chooses one mapping
per layer for the whole model (exact knapsack): first minimum energy within the chip capacity, then
minimum latency at that energy. Layer groups with pipelined reload remain the fallback when even
the most-passed mappings do not fit.

The plan must cover, with files, functions, tests and acceptance numbers:
- Cost model: the L3 factor and the count/energy/latency changes. Tests: T = 1 reproduces today's
  numbers bit for bit on all 457 layers; moving a factor from L2 to L3 keeps energy and divides
  crossbars and copies by it; property tests on real layers, plus deliberate-breakage (mutation)
  checks that the tests catch a wrong formula.
- Genome encoding (4-factor tuples for the pass dimensions), the repair operator, the seeded
  initialisation, and the effect on the F8 shape cache. Re-run `bench/ga_bench.py` in the larger
  space and compare with the current table.
- Archive and allocator: non-dominated points in (energy, crossbars, latency); the two-stage
  knapsack; tests against brute force.
- Knobs (plan page §10): memory capacity in GiB (8 and 2 now, any value later), passes on/off
  (off = option A), maximum T, fixed vs searched T, allocator objective, reserved rows per
  scheduler, and the existing hardware and energy fields. One place holds them, results record them,
  no runner hard-codes a default.
- The in-bank copy-write time for weight swaps on the fallback path, with a cited write rate in
  `dram.sources.md`.
- Runs on HiPerGator (`rewetz-b`, sbatch/srun, nothing heavy on the login node): one real smoke job
  first, then the archives and the fit report at 8 and 2 GiB. Replace the estimates in `paper.md` §7
  and in the plan page tables with measured numbers, and state where they differ.
- The hand-off to session C: how each baseline's own temporal loops map into L3, and that every
  method uses the same allocator (fairness rule).
- An independent code review of the diff before marking P3b ✅ (rule 5).

Constraints: worktree `../ESO_A2`, branch `rev1-A2` from `rev1`; commit after every ticked task;
merge into `rev1` only with all tests passing. Do not change any declared hardware or energy value;
if something looks wrong, record it and ask me. Write files atomically. Heavy reading goes to
subagents.
