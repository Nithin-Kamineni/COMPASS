import sys, time, json
sys.path.insert(0, "code")
import netlist, exact, scheduler, checker
for name in sys.argv[1:]:
    net = netlist.load(name)
    d = checker.verify_schedule(net, scheduler.dfs_order(net, set(), list(net.gates)))["peak"]
    t = time.time()
    r = exact.optimum(net, time_limit=900)
    print(json.dumps({"net": name, "gates": len(net.gates), "dfs_start_peak": d,
          "optimum": r.get("optimum"), "lower_bound": r.get("lower_bound"),
          "steps": [(s["B"], s["feasible"], s["states"], round(s["seconds"], 1)) for s in r.get("steps", [])],
          "seconds": round(time.time() - t, 1)}), flush=True)
