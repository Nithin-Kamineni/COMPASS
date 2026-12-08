# Papers to fetch by hand (not on arXiv; IEEE/ACM are blocked from HiPerGator)

**Status 2026-12-07: done.** The PACT'21 PDF was uploaded and `PIM-DL-PACT21/GUIDE.md` is written. Its genetic algorithm only places layers onto memory blocks (3000 generations); per-layer layouts come from two dynamic programs (§IV). OptiPIM's per-operator "PIMDL" GA is OptiPIM's own adaptation.

| Folder | Paper | Why it is needed | Where to get it |
|---|---|---|---|
| `PIM-DL-PACT21/` | Zhou, Chen, Imani, Gupta, Zhang, Rosing. *PIM-DL: Boosting DNN Inference on Digital Processing In-Memory Architectures via Data Layout Optimizations.* PACT 2021 (bib key `pimdlGA`) | OptiPIM's "PIMDL" baseline (its ref [65], §6.4.2: a genetic algorithm, capped at 1 h per operator) is **this** paper, not the ASPLOS'24 PIM-DL in `PIM-DL/` (Li et al., an exhaustive search with no GA). Session C's PIM-DL baseline needs this paper's GA settings (genes, population, generations, operators, objective) | IEEE Xplore (PACT 2021 proceedings), via the UF library proxy |

Drop the PDF into the folder as `PIM-DL-PACT21/PIM-DL-PACT21.pdf`, then in a Claude session in `ESO/` type:

    Make the GUIDE.md for Baseline-Papers/PIM-DL-PACT21 in the same format as OptiPIM/GUIDE.md (paper_text.txt, Figures/ with captions), with a "Facts the baselines need" section giving its GA exactly (genome, operators, rates, population, generations, stopping rule, objective, hardware) and a "Not stated" list.

Related citation problem (for session D): `main.tex` L751 describes the ASPLOS'24 PIM-DL's Algorithm 1 but cites `\cite{pimdl}`, and in `references.bib` the key `pimdl` is ARES. See `PIM-DL/GUIDE.md` and `ARES/GUIDE.md`.
