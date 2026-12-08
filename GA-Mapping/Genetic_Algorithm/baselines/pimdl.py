"""PIM-DL (PACT'21) baseline (P6c-3): Zhou et al., "PIM-DL: Boosting DNN Inference on Digital
Processing In-Memory Architectures via Data Layout Optimizations", PACT 2021
(``Baseline-Papers/PIM-DL-PACT21/GUIDE.md``; bib ``pimdlGA``; OptiPIM's ``PIMDL`` baseline), on our
layers and cost model. No code is published.

PIM-DL as published, in three steps (GUIDE "The search"):
1. Per layer, a set of candidate **layouts** (Sec. III-A/B): output-parallel or input-parallel
   (which channel loop is the outer ``parallel_for``), with fine-tuned degrees of folding
   (``OUT-1..5`` / ``IN-1..5``, Fig. 16; ``Out/In x Max/Mid/Min``, Sec. VI-A1). Folded loops are
   packed side by side in one row and run one after another; the rest run in parallel over rows
   and blocks.
2. Two dynamic programs pick one layout per layer and the blocks it gets (Alg. 1, a multiple-
   choice knapsack over the blocks of a tile; Alg. 2, a chain split over tiles). PIM-DL targets a
   **static** accelerator: all layers' weights stay in memory (Sec. II-B). When the model does not
   fit, the hybrid of Sec. VI-C splits the chain into groups that each use the whole memory,
   with the weights reloaded between groups (cross-tile cost removed).
3. A GA places each layer's blocks on physical block positions of a tile. It only matters for a
   non-uniform in-tile network; on a uniform bus "the block allocation would not impact the
   overall performance" (Sec. IV-C).

On our chip (the mapping of PIM-DL's terms, our choices recorded in ``SETTINGS``):
* PIM-DL's memory row (one SIMD lane, ``parallel_for``) = our column; the bit-lines of one row
  (``for``, packed operands) = the rows of our column (L0). A block = our PE (256 x 256 array).
  Parallel loops = L2 x L1 (PEs x columns), folded loops = L0.
* Candidate families (Fig. 14a names four schemes: original output, output with fold, original
  input, input with split). OUT (output-parallel): the filter taps and the input channels are
  folded into the column (fold priority R, S, C for a convolution; Q, the reduction, for a GEMM),
  the output loops N, K, P, Q run in parallel. OUTF ("Output w/ Fold", Fig. 3d: several outputs
  per row): output positions are folded before the input channels (R, S, Q, P, C; GEMM P, Q). IN (input-parallel): filter taps and output channels
  folded (R, S, K; for a GEMM R, the output features), input channels in parallel. Degree j = 1..5
  folds prime factors in that priority (smallest first) while the column holds at most j/5 of the
  row budget; OUT-1 / IN-1 are the fully parallel layouts (FloatPIM's, NeuralCache's OUT-1).
  The parallel rest fills the 256 columns of a PE first (prime factors in dimension order), then
  PEs. Loop order: the folded (L0) factors are innermost and contiguous (order gene 2 = level-0
  step 1), as the packed operands of a PIM-DL row. Duplicate candidates are merged; candidates
  over the row, column or PE limit are dropped (MemoryCost > nBlk in Alg. 1).
* Alg. 1 with the chip's PEs as the blocks of one tile: our chip has no inter-tile link cost
  (every layer exchanges its data with the host), so one tile; Alg. 2 is used only for the hybrid
  (``plan``). The GA (step 3) is inert: our model has a uniform in-bank network, so it is not run.
* Objective (D23): **energy**. PIM-DL's DP and GA minimize execution time, but its simulator
  computes energy (Sec. VI-B/C), so it has a mechanism to optimize energy. Latency is reported.
"""
from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence, Tuple

from ..ga_optimizer import ProblemSpec, evaluate_full, prime_factors, spec_counts
from .. import cost_model as cm

NAME = "PIM-DL"
OBJECTIVE = "energy"
DEGREES = 5
ORDER_GENE = 2
FOLD = {  # (kernel, family, depthwise) -> fold priority (genome dimension indices)
    ("conv2d", "OUT"): (5, 6, 4),   # R, S, C
    ("conv2d", "OUTF"): (5, 6, 3, 2, 4),   # R, S, output positions Q, P, then C ("Output w/ Fold")
    ("conv2d", "IN"): (5, 6, 1),    # R, S, K
    ("gemm", "OUT"): (3,),          # Q (reduction)
    ("gemm", "OUTF"): (2, 3),       # output rows P, then Q ("Output w/ Fold")
    ("gemm", "IN"): (4,),           # R (output features)
}
SETTINGS = {"families": "OUT (fold R,S,C | GEMM Q), OUTF (fold R,S,Q,P,C | GEMM P,Q), IN (fold R,S,K | GEMM R)",
            "degrees": f"1..{DEGREES}: column holds <= j/{DEGREES} of the row budget",
            "parallel_split": "columns first (256), then PEs; prime factors in dimension order",
            "loop_order_gene": ORDER_GENE, "dp": "Alg. 1 MCKP over the chip's PEs (one tile); hybrid groups (Alg. 2) when the model does not fit",
            "block_placement_ga": "inert (uniform in-bank network)", "objective": OBJECTIVE}


def _genome(spec: ProblemSpec, triples: Sequence[Tuple[int, int, int]]) -> Optional[List[int]]:
    g = []
    for d, t in enumerate(triples):
        j = spec.triple_index[d].get(tuple(t))
        if j is None:
            return None
        g.append(j)
    return g + [ORDER_GENE] * spec.n_order_genes


def candidate(spec: ProblemSpec, family: str, degree: int) -> Optional[List[int]]:
    """The genome of layout ``family``-``degree`` (None when no layout of this kind fits)."""
    n = len(spec.problem)
    l0 = [1] * n
    cap = spec.hw.num_row * degree / DEGREES

    def rows(l0_):
        tr = [(1, b // x, x) for b, x in zip(spec.problem, l0_)]
        return spec_counts(spec, _genome(spec, tr)).rows_needed

    for d in FOLD[(spec.kernel, family)]:
        for p in prime_factors(spec.problem[d]):
            trial = list(l0)
            trial[d] *= p
            if rows(trial) <= cap:
                l0 = trial
            else:
                break
    l1, l2 = [1] * n, [1] * n
    cols = 1
    for d in range(n):
        for p in prime_factors(spec.problem[d] // l0[d]):
            if cols * p <= spec.hw.num_col:
                l1[d] *= p
                cols *= p
            else:
                l2[d] *= p
    g = _genome(spec, list(zip(l2, l1, l0)))
    if g is None:
        return None
    ev = evaluate_full(spec, g)
    return g if ev.feasible else None


def candidates(spec: ProblemSpec) -> List[Tuple[str, List[int]]]:
    """Every distinct feasible candidate layout: [(label, genome)], e.g. ("OUT-3", g)."""
    out, seen = [], set()
    for fam in ("OUT", "OUTF", "IN"):
        for j in range(1, DEGREES + 1):
            g = candidate(spec, fam, j)
            if g is not None and tuple(g) not in seen:
                seen.add(tuple(g))
                out.append((f"{fam}-{j}", g))
    return out


# ------------------------------------------------------------ the dynamic programs (Alg. 1, 2)

def mckp(layers: Sequence[Sequence[Tuple[int, float, float]]], cap: int) -> Optional[Tuple[float, float, List[int]]]:
    """Alg. 1: one candidate per layer, total PEs <= ``cap``, least summed cost (ties: least
    summed latency among equal costs). ``layers[l]`` = [(pe, cost, latency), ...]. Exact in the
    cost: the DP over PEs (f[i][j] of Alg. 1) is kept as the list of states non-dominated in
    (PEs, (cost, latency)). Returns (cost, latency, choice) or None."""
    states: List[Tuple[int, float, float, Tuple[int, ...]]] = [(0, 0.0, 0.0, ())]
    for opts in layers:
        nxt = [(s[0] + pe, s[1] + c, s[2] + t, s[3] + (j,))
               for s in states for j, (pe, c, t) in enumerate(opts) if s[0] + pe <= cap]
        if not nxt:
            return None
        nxt.sort(key=lambda x: (x[0], x[1], x[2]))
        states = []
        for s in nxt:     # keep a state only if it is better than every state with fewer PEs
            if states and (states[-1][1], states[-1][2]) <= (s[1], s[2]):
                continue
            states.append(s)
    best = min(states, key=lambda s: (s[1], s[2]))
    return best[1], best[2], list(best[3])


def load_time(hw: cm.Hardware, host_bits: float, array_bits: float, pes: int) -> float:
    """Sequential weight load of ``pes`` PEs (the same terms as tools/compare_baselines.py): the
    host link over all channels, then the copies written by the banks the PEs occupy."""
    banks = max(1, math.ceil(pes / hw.pes_per_bank))
    return host_bits / (hw.num_channels * hw.ch_bw) + array_bits / (banks * hw.array_write_bw_per_bank)


def plan(layers: Sequence[Sequence[Dict]], hw: cm.Hardware) -> Dict:
    """PIM-DL's choice for a model on chip ``hw``. ``layers[l]`` = candidate points of layer l
    (dicts: pe, energy, latency, e_filt_once, host_bits, array_bits, label). Static if one choice
    per layer fits the chip (Alg. 1; weights resident, their one-time load reported apart, as for
    ours); else the hybrid (Alg. 2 over consecutive groups, each group Alg. 1 on the whole chip,
    the group's weights loaded every inference before it runs). None if a layer fits nowhere."""
    cap = hw.max_pe
    layers = [[p for p in opts if p["pe"] <= cap] for opts in layers]
    if any(not o for o in layers):
        return {"fits": False, "error": "a layer has no candidate on the chip"}

    def group(i, j, reload=False):
        # static: resident weights (one-time load apart); hybrid: each group's weights are loaded
        # every inference, so its layouts are chosen on energy + weight load
        r = mckp([[(p["pe"], p["energy"] + (p["e_filt_once"] if reload else 0.0), p["latency"])
                   for p in layers[l]] for l in range(i, j)], cap)
        if r is None:
            return None
        _c, t, ch = r
        pts = [layers[i + k][c] for k, c in enumerate(ch)]
        return sum(p["energy"] for p in pts), t, ch, pts

    whole = group(0, len(layers))
    if whole is not None:
        e, t, ch, pts = whole
        return {"fits": True, "mode": "static", "groups": [[0, len(layers)]], "energy": e, "latency": t,
                "choice": [p["label"] for p in pts], "pe_used": sum(p["pe"] for p in pts),
                "e_filt_once": sum(p["e_filt_once"] for p in pts)}
    L = len(layers)
    f = [math.inf] * (L + 1)
    arg: List[Optional[Tuple]] = [None] * (L + 1)
    f[0] = 0.0
    for i in range(1, L + 1):
        for j in range(i - 1, -1, -1):
            if f[j] == math.inf:
                continue
            g = group(j, i, reload=True)
            if g is None:
                break          # a longer group starting earlier needs at least as many PEs
            e, t, ch, pts = g
            e_load = sum(p["e_filt_once"] for p in pts)
            cost = f[j] + e + e_load
            if cost < f[i]:
                f[i] = cost
                arg[i] = (j, e, t, ch, pts, e_load)
    groups, i, energy, latency, labels = [], L, 0.0, 0.0, []
    while i > 0:
        j, e, t, ch, pts, e_load = arg[i]
        t_load = load_time(hw, sum(p["host_bits"] for p in pts), sum(p["array_bits"] for p in pts),
                           sum(p["pe"] for p in pts))
        groups.append([j, i])
        energy += e + e_load
        latency += t + t_load
        labels = [p["label"] for p in pts] + labels
        i = j
    return {"fits": False, "mode": "hybrid", "groups": groups[::-1], "energy": energy, "latency": latency,
            "choice": labels}
