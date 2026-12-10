import time, sys, json, netlist, exact
from checker import verify_schedule
for b in [4,8,16,32]:
  for lg in ["MAJ","NOR"]:
    n=netlist.load(netlist.adder_name(b,lg)); s=n.summary()
    r=exact.optimum(n, time_limit=1800)
    v = verify_schedule(n, r["sequence"])["peak"] if r["sequence"] else None
    print(time.strftime("%H:%M:%S"), b,lg,s["gates"],s["nodes"],s["edges"],s["operand_refs"], "opt",r["optimum"],"lb",r["lower_bound"],"verified",v, r["steps"], round(r["seconds"],2), flush=True)
