#!/usr/bin/env python3
"""Copy a netlist file, dropping outputs that no line defines (and that are not inputs).
Our parser (code/netlist.py) already ignores them; MAPSIM's converter rejects them, so MAPSIM
gets the same circuit our scheduler sees (c2670 lists such outputs). Usage: SRC DST"""
import os, sys
src, dst = sys.argv[1:3]
lines = open(src).read().splitlines()
defined = set()
for ln in lines:
    p = ln.split()
    if p and p[0] == "Inputs":
        defined |= set(p[1:])
    elif p and p[0] != "Outputs":
        defined.add(p[-1])
out, dropped = [], []
for ln in lines:
    p = ln.split()
    if p and p[0] == "Outputs":
        keep = [o for o in p[1:] if o in defined]
        dropped = [o for o in p[1:] if o not in defined]
        ln = "Outputs  " + "  ".join(keep) + "  "
    out.append(ln)
with open(dst + ".tmp", "w") as f:
    f.write("\n".join(out) + "\n")
os.replace(dst + ".tmp", dst)
print(f"{os.path.basename(src)}: dropped {len(dropped)} undefined outputs {dropped[:8]}", file=sys.stderr)
