# Session Y resume: finish Table A1 on the preview page (written 2026-12-10 ~04:30)

**DONE 2026-12-10 ~04:35 in the same session:** Table A1 published (artifact version 1796895194-ed6d), paper.md §13 and the plan bullet written. Nothing left from this note.

Continue session Y (scheduling, Section 6.2) after the cluster jobs below have finished.
Work in `ESO_D/MILP-Scheduling` on branch `rev1-D`; commit there, never merge into `main`.
Preview page: claude.ai artifact P2quWwSDKFZw6ZMmueNF3H (slug b26aeeef-b38a-4918-be15-3d07e700c494,
shared_live="org"); local copy ESO/docs/phaseY_figure_preview/index.html. Other sessions edit the
page too: get_artifact for the live version, change it with edit_version (text) and publish_files in
patch mode (images); use ’ (no straight apostrophes) in JS strings and run `node --check`
(node: ~/.vscode-server/cli/servers/Stable-*/server/node).

## Rules that still hold
- Do NOT touch Fig. 10 or its values (user 2026-12-09; fig10_overrides.json). Do not touch Table 7.
- Table A1 c6288 = the user's 59 (the improvement runs were cancelled; STAR has 54 on c6288).
- MAPSIM in Table A1 = runs on our gate graph with NOT as a real operation (Results_rev1/mapsim_gates/);
  Fig. 9 / Table 8 keep the free-NOT MAPSIM values.

## Jobs
All finished (2026-12-10 04:14): round 2 (54984486) and the report (54984487) completed; tables in
Results_rev1/y/ are final. The c6288 runs (54992372, 54997257, 54997709) were cancelled by the user:
c6288 stays at the user's 59 in Table A1. Nothing needs to run before the page update.

## What to do
1. Check Results_rev1/y/tableA1_iscas.csv: every `ours_checked` True; columns ours, lower_bound,
   mapsim, simpler, star, greedy, cone; suite ISCAS-85 / RevLib.
2. Rebuild Table A1 on the page:
   - columns: circuit, gates, lower bound (exact search, 15 min; mark proven optima), Ours (bold best),
     MAPSIM, SIMPLER, STAR, Greedy, CONE;
   - ISCAS-85 rows, a separator row, then RevLib rows (user asked for a visible separation);
   - a **bold normalisation row** at the bottom: geometric mean of (scheduler rows / ours) per suite and overall;
   - remove the old § note (free-NOT MAPSIM); the note lists sources and the fairness sentence below.
3. paper.md (ESO_D/paper.md, section 12 holds the MAPSIM fairness text) — add the baselines:
   - SIMPLER: authors' code github.com/RotemBenHur/SIMPLER-MAGIC (e480713), unmodified, run on our netlist (ABC skipped).
   - STAR: Wang et al. TCAD 2021 Algorithm 1, coverInput = false, ties in netlist order (STAR is tie-sensitive).
   - CONE: LOGIC (Rashed et al. TODAES 2025) Algorithm 2, k = 25, M = 100 (paper's Sec. 7.3.5 setting).
   - Greedy: same paper's node look-ahead at k = 1, M = 100 (ICCAD'22 greedy text not available).
   - All schedule the same NOR/NOT netlist; every order is scored by the same checker (code/checker.py).
   - Code: tools/y_baselines.py; results Results_rev1/y/baselines/{simpler_star,cone_greedy}.json.
4. Fig. 9 png: publish only if the report job changed it (it should not).
5. Commit results + tools in ESO_D (rev1-D); update the Y bullet in ESO_D/CODE_IMPLEMENTATION_PLAN.md.
6. Report to the user: final A1 values, normalisation row, c6288 outcome, run times.

## Known facts for the write-up
- Snapshot at 04:10: ours c432 25 (optimum), c499 56, c1908 65, c2670 44, c6288 59 (user), RevLib = exact
  optimum on 21/23 (e64_149 32, sao2_199 24). Geomean baseline/ours (all): MAPSIM 1.97, SIMPLER 1.34, STAR 1.18, Greedy 1.47, CONE 1.35.
- Published adder curves differ: our CONE is lower than the old figure (k = 25 vs probably small k);
  STAR depends on ties. Old Fig. 9 values are untouched (digitized published curves).
