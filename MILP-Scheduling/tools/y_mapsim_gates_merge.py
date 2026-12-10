"""Merge Results_rev1/mapsim_gates/raw.shard*of8.csv into raw.csv (adds kind=single for the table scripts)."""
import csv, glob, os
D = "Results_rev1/mapsim_gates"
rows = []
for f in sorted(glob.glob(f"{D}/raw.shard*of8.csv")):
    rows += list(csv.DictReader(open(f)))
for r in rows:
    r["kind"] = "single"
rows.sort(key=lambda r: (r["substrate"], r["netlist"], r["mode"]))
fields = ["kind"] + [k for k in rows[0] if k != "kind"]
with open(f"{D}/raw.csv.tmp", "w", newline="") as fh:
    w = csv.DictWriter(fh, fields); w.writeheader(); w.writerows(rows)
os.replace(f"{D}/raw.csv.tmp", f"{D}/raw.csv")
bad = [(r["netlist"], r["mode"], r["reason"]) for r in rows if r["valid"] != "1"]
print(len(rows), "rows,", len({r["netlist"] for r in rows}), "netlists; invalid:", bad)
