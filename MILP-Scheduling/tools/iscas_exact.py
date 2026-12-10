#!/usr/bin/env python3
"""Y-O1 (Table A1): exact search on one ISCAS-85 NOR netlist, same method as session D's
scratch_d/hard_exact.py (c432 optimum 25, c6288 bound 9): depth-first peak + exact.optimum with a
time limit; 'lower_bound' is proven (every B below it shown infeasible), 'optimum' set when it finishes.
Writes OUT.json atomically; timestamped progress on stderr.

Usage: python -u tools/iscas_exact.py c499 --time-limit 900 --out Results_rev1/mip/iscas/exact_c499.json
"""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
import netlist, exact, scheduler, checker  # noqa: E402


def log(m):
    print(f"[{time.strftime('%F %T')}] {m}", file=sys.stderr, flush=True)


ap = argparse.ArgumentParser()
ap.add_argument("name"); ap.add_argument("--time-limit", type=float, default=900); ap.add_argument("--out", required=True)
a = ap.parse_args()
net = netlist.load(a.name)
log(f"{a.name}: {net.summary()}")
dfs = scheduler.dfs_order(net, set(), list(net.gates))
v = checker.verify_schedule(net, dfs)
log(f"{a.name}: depth-first peak {v['peak']} (checker ok={v['ok']}); exact search, limit {a.time_limit:.0f}s")
t = time.time()
r = exact.optimum(net, time_limit=a.time_limit)
ent = {"net": a.name, "netlist": net.summary(), "dfs_peak": v["peak"], "dfs_ok": v["ok"],
       "optimum": r.get("optimum"), "lower_bound": r.get("lower_bound"),
       "steps": [(s["B"], s["feasible"], s["states"], round(s["seconds"], 1)) for s in r.get("steps", [])],
       "seconds": round(time.time() - t, 1), "time_limit": a.time_limit}
if r.get("sequence"):
    w = checker.verify_schedule(net, r["sequence"])
    ent["witness_checker_peak"], ent["witness_ok"] = w["peak"], w["ok"]
log(f"{a.name}: optimum={ent['optimum']} lower bound={ent['lower_bound']} in {ent['seconds']}s")
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
with open(a.out + ".tmp", "w") as f:
    json.dump(ent, f, indent=1)
os.replace(a.out + ".tmp", a.out)
