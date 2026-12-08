"""Exact peak-memory search without a MIP solver (P8b, D-3a, D-3b).

Decision question: is there an execution sequence whose peak intermediate memory
(checker.py's definition) is at most B?  A depth-first search over the sets of
processed gates (down-sets of the DAG) answers it exactly:

  * state  = the set S of processed gates; the live values, and so the memory of
             the next step (|live(S)| + 1), depend on S only, not on the order
             that produced S. A state proven to have no completion within B is
             remembered and never expanded again.
  * moves  = any ready gate v (all gate operands in S) with |live(S)| + 1 <= B.
  * free move (dominance rule, `free_moves=True`): if computing a ready gate v
             does not increase the live count (v's result is live afterwards
             only if it is read later; operands whose last reader is v are freed),
             v is computed at once without branching. Proof: take any feasible
             completion and move v to its front. Before v's old position every
             freed operand of v was live (v still had to read it), so each live
             set of the moved sequence is the old one with those operands
             swapped for v: no larger. v's own step costs |live(S)| + 1 <= B.

The search is complete: "infeasible" proves the optimum is > B (a lower bound),
"feasible" returns a witness sequence (an upper bound). Searching B = LB0,
LB0+1, ... returns the optimum with its certificate. LB0 = 1 + the largest
number of gate operands of any gate (all must be live when it is computed).

Lower bound for a large netlist (D-3b): the optimum of any sub-netlist closed
under predecessors (e.g. the cone of the low-order outputs of an adder) is a
lower bound for the full netlist, since restricting a sequence of the full
netlist to the cone never increases a live set. `cone_lower_bound` uses that.
"""
from __future__ import annotations

import itertools
import sys
import time

from netlist import Netlist, topo_order_of


class _Graph:
    def __init__(self, net: Netlist, output_policy: str = "release", gates=None):
        gates = list(gates) if gates is not None else topo_order_of(net.gates, net.preds)
        self.ids = gates
        self.index = {g: i for i, g in enumerate(gates)}
        gs = set(gates)
        n = len(gates)
        self.n = n
        self.full = (1 << n) - 1
        self.pred_mask = [0] * n
        self.preds = [[] for _ in range(n)]
        self.nsucc = [0] * n
        outputs = set(net.outputs)
        for g in gates:
            i = self.index[g]
            for p in net.preds[g]:
                if p in gs:
                    j = self.index[p]
                    self.pred_mask[i] |= 1 << j
                    self.preds[i].append(j)
                    self.nsucc[j] += 1
        # a value is kept after it is computed if some gate (in this sub-netlist)
        # reads it, or, under "keep", if it is a primary output
        self.stays = [self.nsucc[i] > 0 or (output_policy == "keep" and gates[i] in outputs)
                      for i in range(n)]
        self.keep_forever = [output_policy == "keep" and gates[i] in outputs for i in range(n)]


def decide(net: Netlist, B: int, output_policy: str = "release", free_moves: bool = True,
           gates=None, time_limit: float | None = None, state_limit: int | None = None,
           lazy_inputs: bool = True) -> dict:
    """Is there a sequence with peak <= B?  Returns
    {"feasible": True/False/None, "sequence", "states", "seconds"}; None = limit hit."""
    G = _Graph(net, output_policy, gates)
    n = G.n
    t0 = time.time()
    dead: set[int] = set()
    remaining = list(G.nsucc)
    seq: list[int] = []
    stats = {"states": 0}
    sys.setrecursionlimit(max(10000, 4 * n + 100))

    class _Limit(Exception):
        pass

    def apply(v, live):
        """Compute v; return (new live count, freed operand list)."""
        freed = []
        for p in G.preds[v]:
            remaining[p] -= 1
            if remaining[p] == 0 and not G.keep_forever[p]:
                freed.append(p)
        return live + (1 if G.stays[v] else 0) - len(freed), freed

    def undo(v):
        for p in G.preds[v]:
            remaining[p] += 1

    def delta(v):
        d = 1 if G.stays[v] else 0
        for p in G.preds[v]:
            if remaining[p] == 1 and not G.keep_forever[p]:
                d -= 1
        return d

    # lazy gates (option `lazy`): gates that read only primary inputs. Computing
    # one frees nothing, so it can be postponed to just before its first reader
    # without enlarging any live set (it is not live in between, and frees no
    # operand later); the search therefore computes them only as a block right
    # before the gate that first needs them.
    lazy = [lazy_inputs and not G.preds[v] and G.nsucc[v] > 0 for v in range(n)]
    lazy_mask = sum(1 << v for v in range(n) if lazy[v])
    need_mask = [G.pred_mask[v] & ~lazy_mask for v in range(n)]

    def take(v, mask, live):
        """Compute v's missing lazy operands, then v. Returns (mask, live, steps)
        or None if a step exceeds B (state restored)."""
        block = [p for p in G.preds[v] if lazy[p] and not (mask >> p) & 1] + [v]
        done = []
        for u in block:
            if live + 1 > B:
                for w in reversed(done):
                    undo(w)
                    seq.pop()
                return None
            live, _ = apply(u, live)
            seq.append(u)
            mask |= 1 << u
            done.append(u)
        return mask, live, done

    def drop(done):
        for w in reversed(done):
            undo(w)
            seq.pop()

    def block_delta(v, mask):
        d = delta(v)
        for p in G.preds[v]:
            if lazy[p] and not (mask >> p) & 1:
                d += 1                      # computed in the block; v frees it again below if v is its only reader
        return d

    def dfs(mask, live):
        if mask == G.full:
            return True
        if mask in dead:
            return False
        stats["states"] += 1
        if stats["states"] % 4096 == 0:
            if time_limit is not None and time.time() - t0 > time_limit:
                raise _Limit
            if state_limit is not None and stats["states"] > state_limit:
                raise _Limit
        if live + 1 > B:
            dead.add(mask)
            return False
        ready = [v for v in range(n) if not lazy[v] and not (mask >> v) & 1
                 and (need_mask[v] & mask) == need_mask[v]]
        if free_moves:
            for v in ready:
                if (G.pred_mask[v] & mask) == G.pred_mask[v] and delta(v) <= 0:
                    t = take(v, mask, live)
                    if t is None:
                        break
                    if dfs(t[0], t[1]):
                        return True
                    drop(t[2])
                    dead.add(mask)
                    return False
        # branch: prefer gates that free the most
        ready.sort(key=lambda v: block_delta(v, mask))
        for v in ready:
            t = take(v, mask, live)
            if t is None:
                continue
            if dfs(t[0], t[1]):
                return True
            drop(t[2])
        dead.add(mask)
        return False

    try:
        ok = dfs(0, 0)
    except _Limit:
        return {"feasible": None, "sequence": None, "states": stats["states"],
                "seconds": time.time() - t0}
    return {"feasible": ok, "sequence": [G.ids[v] for v in seq] if ok else None,
            "states": stats["states"], "seconds": time.time() - t0}


def trivial_lower_bound(net: Netlist, gates=None) -> int:
    gs = set(gates) if gates is not None else set(net.gates)
    return 1 + max((sum(1 for p in net.preds[g] if p in gs) for g in gs), default=0)


def optimum(net: Netlist, output_policy: str = "release", free_moves: bool = True, gates=None,
            time_limit: float | None = None, start_bound: int | None = None,
            lazy_inputs: bool = True) -> dict:
    """Smallest B with a feasible sequence, with the proof of B-1 infeasible.

    Returns {"optimum", "lower_bound", "sequence", "steps": [per-B results]}.
    If the time limit runs out, "optimum" is None and "lower_bound" is the best proven."""
    t0 = time.time()
    lb = trivial_lower_bound(net, gates)
    B = max(lb, start_bound) if start_bound is not None else lb   # B > lb proves nothing below B
    steps = []
    while True:
        left = None if time_limit is None else max(0.0, time_limit - (time.time() - t0))
        r = decide(net, B, output_policy, free_moves, gates, time_limit=left, lazy_inputs=lazy_inputs)
        steps.append({"B": B, "feasible": r["feasible"], "states": r["states"],
                      "seconds": round(r["seconds"], 3)})
        if r["feasible"] is None:
            return {"optimum": None, "lower_bound": lb, "sequence": None, "steps": steps,
                    "seconds": time.time() - t0}
        if r["feasible"]:
            return {"optimum": B, "lower_bound": B, "sequence": r["sequence"], "steps": steps,
                    "seconds": time.time() - t0}
        lb = B + 1
        B += 1


def cone(net: Netlist, roots) -> list[int]:
    """Gates in the predecessor cone of `roots` (gate ids), in topological order."""
    seen = set()
    stack = [r for r in roots if r in net.gates]
    while stack:
        g = stack.pop()
        if g in seen:
            continue
        seen.add(g)
        stack.extend(p for p in net.preds[g] if p in net.gates)
    return [g for g in topo_order_of(net.gates, net.preds) if g in seen]


def cone_lower_bound(net: Netlist, roots, time_limit: float | None = None) -> dict:
    """Exact optimum of the predecessor cone of `roots`: a lower bound for `net`."""
    gates = cone(net, roots)
    r = optimum(net, gates=gates, time_limit=time_limit)
    r["cone_gates"] = len(gates)
    return r


def brute_force(net: Netlist, output_policy: str = "release") -> int:
    """Min peak over ALL topological orders (tiny netlists only; for tests)."""
    from checker import verify_schedule
    gates = list(net.gates)
    best = [None, 0]
    order: list[int] = []
    done: set = set()

    def rec():
        if len(order) == len(gates):
            pk = verify_schedule(net, order, output_policy)["peak"]
            best[0] = pk if best[0] is None else min(best[0], pk)
            best[1] += 1
            return
        for g in gates:
            if g not in done and all(p in done for p in net.preds[g] if p in net.gates):
                done.add(g)
                order.append(g)
                rec()
                order.pop()
                done.discard(g)

    rec()
    return best[0]
