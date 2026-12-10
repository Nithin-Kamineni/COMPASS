#!/usr/bin/env python3
"""Baseline schedulers for Table A1 (user 2026-12-10): STAR, Greedy, CONE, SIMPLER.

Every baseline produces an execution order of the gates of OUR netlist (the same NOR/NOT gate
graph our MIP and MAPSIM schedule; a NOT is a real operation). The order is scored by the
independent checker `checker.verify_schedule` (output_policy='release'), the same measure as
ours: peak number of live intermediate values, primary inputs not counted.

  SIMPLER  the authors' own code, github.com/RotemBenHur/SIMPLER-MAGIC (commit e480713), cloned
           to ESO/Baselines/SIMPLER and used unmodified: SIMPLER_Top_Data_Structure parses a
           structural NOR/INV Verilog written from our netlist (ABC synthesis skipped, so the
           netlist is ours), RunAlgorithm() runs with a row large enough never to fail (the order
           does not depend on the row size), and the gate order is read from each node's time.
  STAR     Wang et al., TCAD 2021, Algorithm 1 (erasePre scheduling), coverInput = false
           (inputs are never erased, as in our model). Ties: netlist file order.
  CONE     Rashed et al., TODAES 2025 (LOGIC), Algorithm 2 (cone look-ahead): repeatedly pick
           the cone (recursive fan-in of an uncovered node, uncovered gates only) of at most k
           nodes with the smallest effective inclusion cost (EIC), random ties; best of M runs.
           k = 25, M = 100: the paper's setting in its algorithm comparison (Sec. 7.3.5).
           EIC(c) = |c alive after c| - |values freed by c|, where freed counts the values of c and
           the earlier live values whose last readers are in c; reproduces the paper's Fig. 10
           example (cone {c,d,f}: -1; cone {e,g}: -3; single nodes: +1).
  Greedy   the same paper's node look-ahead algorithm (Algorithm 1) at its smallest set size
           k = 1: pick the ready gate with the smallest EIC, random ties, best of M = 100 runs
           (the paper's greedy one-node rule; its preliminary ICCAD'22 version was greedy).
Runs with a running peak at or above the best finished run are stopped early (the paper's
memoised pruning; it cannot change the best of M).

  .venv/bin/python -u tools/y_baselines.py CIRCUIT [CIRCUIT ...] --out Results_rev1/y/baselines/<name>.json
"""
import argparse, json, os, random, sys, time, types
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "code"))
import netlist
from checker import verify_schedule

SIMPLER_DIR = "/blue/rewetz/vkamineni/Projects/ESO/Baselines/SIMPLER"


def log(m):
    print(time.strftime("[%F %T] ") + m, file=sys.stderr, flush=True)


# ---------------------------------------------------------------- shared live-memory model
class Live:
    """Live intermediate values as in the checker: a gate's value is live until its last reader runs."""

    def __init__(self, net):
        self.net = net
        self.G = net.gates
        self.rem = {g: len(net.succs[g]) for g in self.G}
        self.done = set()
        self.live = 0
        self.peak = 0

    def run(self, v):
        self.peak = max(self.peak, self.live + 1)
        self.done.add(v)
        if self.rem[v] > 0:
            self.live += 1
        for p in self.net.preds[v]:
            if p in self.G:
                self.rem[p] -= 1
                if self.rem[p] == 0:
                    self.live -= 1


def eic(net, live, cone):
    """CONE/LOGIC effective inclusion cost of executing the gate set `cone`."""
    G, cs = net.gates, set(cone)
    alive_after = sum(1 for v in cone if any(s not in cs for s in net.succs[v]))
    freed = len(cone) - alive_after
    reads = {}
    for v in cone:
        for p in net.preds[v]:
            if p in G and p not in cs:
                reads[p] = reads.get(p, 0) + 1
    freed += sum(1 for p, n in reads.items() if live.rem[p] == n)
    return alive_after - freed


def topo_within(net, nodes, pos=None):
    """The gates `nodes` in Kahn order (ties: netlist file order); O(|nodes| log |nodes|)."""
    import heapq
    s = set(nodes)
    if pos is None:
        pos = {g: i for i, g in enumerate(net.gates)}
    indeg = {g: sum(1 for p in net.preds[g] if p in s) for g in s}
    ready = [(pos[g], g) for g in s if indeg[g] == 0]
    heapq.heapify(ready)
    out = []
    while ready:
        _, g = heapq.heappop(ready)
        out.append(g)
        for t in net.succs[g]:
            if t in s:
                indeg[t] -= 1
                if indeg[t] == 0:
                    heapq.heappush(ready, (pos[t], t))
    return out


# ---------------------------------------------------------------- CONE / Greedy (LOGIC paper)
def cone_of(net, n, covered, k):
    """Uncovered recursive fan-in of n (gates only), or None if it has more than k nodes."""
    G = net.gates
    seen, stack = {n}, [n]
    if len(seen) > k:
        return None
    while stack:
        v = stack.pop()
        for p in net.preds[v]:
            if p in G and p not in covered and p not in seen:
                seen.add(p)
                if len(seen) > k:
                    return None
                stack.append(p)
    return seen


def cone_run(net, k, rng, bound, pos=None):
    """One run of Algorithm 2 (k = 1: Algorithm 1 with sets of one node). Returns order or None
    (None: the running peak reached `bound`, so this run cannot beat the best finished run).

    cones/cost hold, for every uncovered gate whose uncovered fan-in has <= k nodes, that cone and
    its EIC. After a cone is executed only two things change: (a) cones that contained a newly
    covered gate shrink (and too-large ones may become <= k), (b) the EIC of cones that read an
    operand whose remaining-reader count dropped. Every such root is reached from the uncovered
    successors of the new cone and of its operands by walking forward through gates whose (new)
    cone is <= k: a root's cone is closed under fan-in, so every gate on the path to it has a
    valid cone too, and a gate with a cone > k cannot lie in any valid cone (no need to go past
    it). The update is exact: tests compare it with a full recompute every step (same orders)."""
    G = net.gates
    if pos is None:
        pos = {g: i for i, g in enumerate(G)}
    live = Live(net)
    covered = set()
    cones, cost, bucket = {}, {}, {}

    def put(g, c):
        old = cost.get(g)
        e = eic(net, live, c)
        if old is not None and old != e:
            bucket[old].discard(g)
            if not bucket[old]:
                del bucket[old]
        cones[g] = c
        cost[g] = e
        bucket.setdefault(e, set()).add(g)

    def drop(g):
        old = cost.pop(g, None)
        cones.pop(g, None)
        if old is not None:
            bucket[old].discard(g)
            if not bucket[old]:
                del bucket[old]

    for g in G:
        c = cone_of(net, g, covered, k)
        if c is not None:
            put(g, c)
    order = []
    while len(covered) < len(G):
        m = min(bucket)
        pick = rng.choice(sorted(bucket[m], key=pos.__getitem__))
        seq = topo_within(net, cones[pick], pos)
        for v in seq:
            live.run(v)
            covered.add(v)
            order.append(v)
            drop(v)
        if live.peak >= bound:
            return None
        frontier = set(seq)
        for v in seq:
            frontier.update(p for p in net.preds[v] if p in G)
        todo = [s for v in frontier for s in net.succs[v] if s not in covered]
        seen = set(todo)
        while todo:
            g = todo.pop()
            c = cone_of(net, g, covered, k)
            if c is None:
                drop(g)
                continue
            put(g, c)
            for s in net.succs[g]:
                if s not in seen:
                    seen.add(s)
                    todo.append(s)
    return order


def cone_best(net, k, M, seed, iters=None):
    """Best of M runs (iterations `iters`, default range(M)). Iteration i uses its own RNG seeded
    with (seed, i), so stopping a run early never changes another run, the best of M equals the best
    of M unpruned runs, and a shard of iterations gives the same runs as the whole."""
    pos = {g: i for i, g in enumerate(net.gates)}
    best, bpk, bit, t0, stopped, times = None, 10 ** 9, None, time.time(), 0, []
    for it in (range(M) if iters is None else iters):
        t1 = time.time()
        o = cone_run(net, k, random.Random(f"LOGIC:{seed}:{it}"), bpk, pos)
        times.append(time.time() - t1)
        if o is None:
            stopped += 1
            continue
        r = verify_schedule(net, o)
        if r["ok"] and r["peak"] < bpk:
            best, bpk, bit = o, r["peak"], it
    return best, {"k": k, "M": M, "seed": seed, "best_iteration": bit, "stopped_early": stopped,
                  "iterations": len(times), "max_iteration_seconds": round(max(times), 3) if times else 0,
                  "seconds": round(time.time() - t0, 1)}


# ---------------------------------------------------------------- STAR (Algorithm 1)
def star_order(net):
    G = list(net.gates)
    idx = {g: i for i, g in enumerate(G)}
    preds = {g: [p for p in net.preds[g] if p in net.gates] for g in G}
    topo = netlist.topo_order_of(net.gates, net.preds)
    anc = {}
    for g in topo:                                   # anc[g] = g and its gate ancestors (bitmask)
        m = 1 << idx[g]
        for p in preds[g]:
            m |= anc[p]
        anc[g] = m
    emask = {}                                       # erasePre(v, {}) = successors + their uncomputed ancestors
    for g in G:
        m = 0
        for s in net.succs[g]:
            m |= anc[s]
        emask[g] = m
    CS, cs_set, order, valid = 0, set(), [], set()

    def size(v):
        return (emask[v] & ~CS).bit_count()

    while len(order) < len(G):
        if not valid:
            cand = [g for g in G if g not in cs_set and all(p in cs_set for p in preds[g])]
        else:
            te = min(valid, key=lambda v: (size(v), idx[v]))
            m = emask[te] & ~CS
            cand = [G[i] for i in range(m.bit_length()) if m >> i & 1]
            cand = [g for g in cand if all(p in cs_set for p in preds[g])]
        tc = min(cand, key=lambda v: (size(v), idx[v]))
        order.append(tc); cs_set.add(tc); CS |= 1 << idx[tc]
        valid.add(tc)
        valid = {v for v in valid if size(v) > 0}
    return order


# ---------------------------------------------------------------- SIMPLER (authors' code)
def simpler_order(net, work):
    sys.modules.setdefault("simplejson", types.ModuleType("simplejson"))   # only used for its JSON dump (off)
    if SIMPLER_DIR not in sys.path:
        sys.path.insert(0, SIMPLER_DIR)
    import SIMPLER_Mapping as SM
    sys.setrecursionlimit(100000)
    G = net.gates
    outs = []
    for o in net.outputs:
        if o in G and o not in outs:
            outs.append(o)
    name = {i: f"x{i}" for i in net.inputs}
    for g in G:
        name[g] = f"y{g}" if g in outs else f"w{g}"
    wires = [name[g] for g in G if g not in outs] + ["wdummy"]
    lines = [f"module top ({', '.join([name[i] for i in net.inputs] + [name[o] for o in outs])});",
             "input " + ", ".join(name[i] for i in net.inputs) + ";",
             "output " + ", ".join(name[o] for o in outs) + ";",
             "wire " + ", ".join(wires) + ";"]
    pins = "abcdefgh"
    for k, (g, (op, ops)) in enumerate(G.items()):
        ins = [a for a in ops if not isinstance(a, str)]
        if any(isinstance(a, str) for a in ops):
            raise ValueError(f"{net.name}: constant operand on gate {g}")
        cell = "inv1" if op == "NOT" else f"nor{len(ins)}"
        args = ", ".join(f".{pins[j]}({name[a]})" for j, a in enumerate(ins)) + f", .O({name[g]})"
        lines.append(f"  {cell}  g{k}({args});")
    lines.append("endmodule")
    vpath = os.path.join(work, net.name + "_simpler.v")
    with open(vpath + ".tmp", "w") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(vpath + ".tmp", vpath)
    SM.PRINT_WARNING, SM.PRINT_CODE_GEN, SM.JSON_CODE_GEN = False, False, False
    SM.SORT_ROOTS, SM.END_OF_LINE_OUTPUT = "NO", False
    with open(vpath) as f:
        T = SM.SIMPLER_Top_Data_Structure(len(net.inputs) + len(G) + 2, f, net.name)
    ok = T.RunAlgorithm()
    if not ok:
        raise RuntimeError("SIMPLER failed with an unbounded row")
    back = {v: k for k, v in name.items()}
    timed = sorted((T.NodesList[i].GetNodeTime(), T.varLegendRow[i]) for i in range(T.i, T.lr)
                   if T.varLegendRow[i] != "wdummy")
    order = [back[n] for t, n in timed]
    times = [t for t, n in timed]
    if T.i != len(net.inputs) or len(order) != len(G) or set(order) != set(G) \
            or min(times) <= 0 or len(set(times)) != len(times):
        raise RuntimeError(f"{net.name}: SIMPLER did not parse/time every gate exactly once")
    SM.CellInfo.Set_cur_num_of_used_cells_to_zero(); SM.CellInfo.Set_max_num_of_used_cells_to_zero()
    return order, {"source": "github.com/RotemBenHur/SIMPLER-MAGIC e480713, unmodified", "verilog": vpath}


# ---------------------------------------------------------------- driver
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("circuits", nargs="+")
    ap.add_argument("--out", required=True, help="JSON file, one entry per circuit and scheduler")
    ap.add_argument("--schedulers", default="SIMPLER,STAR,Greedy,CONE")
    ap.add_argument("--k", type=int, default=25); ap.add_argument("--M", type=int, default=100)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--work", default=os.path.join(HERE, "Results_rev1/y/baselines/work"))
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    res = json.load(open(a.out)) if os.path.exists(a.out) else {}
    for c in a.circuits:
        net = netlist.load(c)
        for s in a.schedulers.split(","):
            t0 = time.time()
            log(f"{c} {s} start ({len(net.gates)} gates)")
            if s == "SIMPLER":
                order, info = simpler_order(net, a.work)
            elif s == "STAR":
                order, info = star_order(net), {"coverInput": False}
            elif s == "Greedy":
                order, info = cone_best(net, 1, a.M, a.seed)
            elif s == "CONE":
                order, info = cone_best(net, a.k, a.M, a.seed)
            else:
                raise ValueError(s)
            r = verify_schedule(net, order)
            entry = {"circuit": net.name, "scheduler": s, "peak": r["peak"], "verified": r["ok"],
                     "errors": r["errors"][:3], "gates": len(net.gates), "seconds": round(time.time() - t0, 1),
                     "info": info, "order": order}
            res.setdefault(net.name, {})[s] = entry
            with open(a.out + ".tmp", "w") as f:
                json.dump(res, f)
            os.replace(a.out + ".tmp", a.out)
            log(f"{c} {s} peak {r['peak']} checker {r['ok']} ({entry['seconds']} s)")


if __name__ == "__main__":
    main()
