"""Many cheap schedules (randomised greedy and randomised depth-first orders), scored by the
independent checker; the best is saved as a seed for MIP improvement runs (--seed-run).
  .venv/bin/python -u tools/y_multistart.py CIRCUIT --minutes 20 --out Results_rev1/mip/runs/YM_<c>.json
"""
import argparse, json, os, random, sys, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "code"))
import netlist
import scheduler
from checker import verify_schedule


def log(m):
    print(time.strftime("[%F %T] ") + m, file=sys.stderr, flush=True)


def rand_greedy(net, rng, noise):
    """Ready gate that adds the fewest live values; ties and near-ties broken at random."""
    gates = net.gates
    done = set()
    remaining = {n: len(net.succs[n]) for n in net.succs}
    left = set(gates)
    ready = {g for g in gates if all(p not in gates for p in net.preds[g])}
    out = []
    while left:
        def delta(v):
            d = 1 if remaining[v] > 0 else 0
            return d - sum(1 for p in set(net.preds[v]) if p in gates and remaining[p] == 1)
        v = min(ready, key=lambda g: delta(g) + noise * rng.random())
        ready.discard(v); left.discard(v); done.add(v); out.append(v)
        for p in net.preds[v]:
            remaining[p] -= 1
        for s in net.succs[v]:
            if s in left and all(p not in gates or p in done for p in net.preds[s]):
                ready.add(s)
    return out


def rand_dfs(net, rng, cone, swap):
    """Post-order depth-first: outputs in random order; operands larger cone first, swapped with probability swap."""
    gates = net.gates
    seen, out = set(), []
    outs = [o for o in net.outputs if o in gates]
    rng.shuffle(outs)
    rest = [g for g in gates if not net.succs[g] and g not in outs]
    for root in outs + rest:
        stack = [(root, False)]
        while stack:
            g, exp = stack.pop()
            if g in seen:
                continue
            if exp:
                seen.add(g); out.append(g); continue
            stack.append((g, True))
            ops = sorted({p for p in net.preds[g] if p in gates and p not in seen}, key=lambda p: -cone[p])
            if len(ops) > 1 and rng.random() < swap:
                rng.shuffle(ops)
            for p in reversed(ops):
                stack.append((p, False))
    return out


ap = argparse.ArgumentParser()
ap.add_argument("circuit"); ap.add_argument("--minutes", type=float, default=20); ap.add_argument("--out", required=True)
ap.add_argument("--seed", type=int, default=0)
a = ap.parse_args()
net = netlist.load(a.circuit)
rng = random.Random(a.seed)
cone = {}
for g in scheduler.topo_order_of(net.gates, net.preds):
    s = {g}
    for p in net.preds[g]:
        if p in net.gates:
            s |= cone[p][1]
    cone[g] = (len(s), s) if len(net.gates) <= 800 else (1 + sum(cone[p][0] for p in net.preds[g] if p in net.gates), set())
cone = {g: v[0] for g, v in cone.items()}
best, tried, t0 = None, 0, time.time()
cands = [("greedy", scheduler.greedy_order(net, [], list(scheduler.topo_order_of(net.gates, net.preds)))),
         ("dfs", scheduler.dfs_order(net, [], list(net.gates)))]
while True:
    for kind, order in cands:
        r = verify_schedule(net, order)
        tried += 1
        if r["ok"] if "ok" in r else True:
            if best is None or r["peak"] < best[0]:
                best = (r["peak"], kind, order)
                log(f"{a.circuit}: new best {r['peak']} ({kind}) after {tried} orders")
    if time.time() - t0 > a.minutes * 60:
        break
    cands = [("greedy", rand_greedy(net, rng, rng.choice([0.5, 1.0, 1.5, 2.5]))),
             ("dfs", rand_dfs(net, rng, cone, rng.choice([0.1, 0.3, 0.5])))]
chk = verify_schedule(net, best[2], claimed_peak=best[0])
res = {"netlist": net.summary(), "config": {"mode": "multistart", "minutes": a.minutes, "seed": a.seed},
       "fixed": best[2], "peak": best[0], "kind": best[1], "orders": tried, "done": True,
       "verified": bool(chk.get("ok", True)), "seconds": round(time.time() - t0, 1), "windows": []}
with open(a.out + ".tmp", "w") as f:
    json.dump(res, f)
os.replace(a.out + ".tmp", a.out)
log(f"{a.circuit}: best {best[0]} ({best[1]}) of {tried} orders, checker {res['verified']}")
