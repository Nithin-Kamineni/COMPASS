#!/usr/bin/env python3
"""Fig. 9 data (Y-S1): peak intermediate rows vs adder width 1-32, both logic styles, six schedulers.

Sources (one per scheduler, written into the CSV's `source` column):
  * MIP (ours): Results_rev1/mip/adders_all.csv, full_peak (one MIP over the whole adder, CP-SAT,
    checker-verified); proven = equals the exact optimum and one row fewer fails the replay.
  * MAPSIM: Results_rev1/mapsim/raw.csv, kind=single, valid runs: smallest row count that completes on
    one array minus |PI| (mapsim.md), minimum over MAPSIM's three modes (l-level, po, woia).
  * STAR, Greedy, SIMPLER, CONE: no implementation or raw log of these heuristics exists in the
    repository; the values are the published curves of the submitted paper's adder figure
    (Overleaf/Figures/result4.png, panel (a) = NOR/MAGIC, (b) = MAJ/SIM-DRAM), read back from the
    4795x2053 PNG by colour: marker centres where visible, otherwise the line's height half-way between
    two widths (straight segments), every value an integer (rows). None = above the published
    y-limit of 50 rows (drawn as off-scale). Cross-check: CONE at 16/32 bits equals the paper's Table 1
    (SIM-DRAM 12/14, MAGIC 28/42).
Writes Results_rev1/y/fig9_sched.csv atomically.
"""
import csv, os
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OFF = None
# index 0 = 1 bit ... 31 = 32 bits
PUB = {
    "MAGIC": {
        "STAR": [2 * w + 2 for w in range(1, 25)] + [OFF] * 8,
        "Greedy": [4, 6, 7, 9, 9, 10, 16, 14, 15, 18, 19, 24, 22, 25, 31, 28, 32, 34, 37, 41, 36, 42, 47, 46] + [OFF] * 8,
        "SIMPLER": [4, 8, 9, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11]
                   + [OFF] * 6 + [48, 48, OFF, OFF],
        "CONE": [4, 6, 7, 10, 9, 12, 17, 10, 14, 16, 20, 20, 22, 23, 26, 28, 29, 33, 34, 31, 38, 35, 38, 32,
                 38, 35, 38, 47, 38, 38, 38, 42],
    },
    "SIM-DRAM": {
        "STAR": [3] + [2 * w + 3 for w in range(2, 24)] + [OFF] * 9,
        "Greedy": [4, 13, 19, 25, 31, 42, 47] + [OFF] * 25,
        "SIMPLER": [3, 9, 12, 12, 12, 13, 13, 13, 13, 13, 13, 13, 13] + [45] * 14 + [44] + [OFF] * 4,
        "CONE": [4, 9, 9, 10, 10, 10, 10, 11, 11, 11, 11, 12, 12, 11, 12, 12, 12, 13, 13, 14, 13, 13, 14, 13,
                 14, 13, 14, 14, 14, 14, 13, 14],
    },
}
PUBSRC = "published curve, submitted paper adder figure (Overleaf/Figures/result4.png), digitized"


def main():
    rows = []
    ad = list(csv.DictReader(open(os.path.join(HERE, "Results_rev1/mip/adders_all.csv"))))
    for r in ad:
        proven = r["full_peak"] == r["optimum"] and r["fails_one_row_fewer"] == "True" and r["full_verified"] == "True"
        rows.append(dict(style=r["style"], bits=int(r["bits"]), scheduler="MIP (ours)", rows=int(r["full_peak"]),
                         proven=proven, source=f"Results_rev1/mip/adders_all.csv ({r['netlist']}, full_peak, checker-verified)"))
    best = {}
    for r in csv.DictReader(open(os.path.join(HERE, "Results_rev1/mapsim/raw.csv"))):
        if r["kind"] != "single" or r["valid"] != "1":
            continue
        n = r["netlist"]
        if n.startswith("add") and n.endswith("_MAJ-NOT"):
            st, b = "SIM-DRAM", int(n[3:-8])
        elif n.startswith("adder_") and n.endswith("bit"):
            st, b = "MAGIC", int(n[6:-3])
        else:
            continue
        v = int(r["rows"]) - int(r["pi"])
        if (st, b) not in best or v < best[(st, b)][0]:
            best[(st, b)] = (v, r["mode"])
    for (st, b), (v, mode) in sorted(best.items()):
        rows.append(dict(style=st, bits=b, scheduler="MAPSIM", rows=v, proven=False,
                         source=f"Results_rev1/mapsim/raw.csv (single array, rows - |PI|, best mode {mode})"))
    for st, d in PUB.items():
        for s, vals in d.items():
            assert len(vals) == 32, (st, s, len(vals))
            for b, v in enumerate(vals, 1):
                rows.append(dict(style=st, bits=b, scheduler=s, rows="" if v is None else v, proven=False,
                                 source=PUBSRC + ("" if v is not None else "; above the published 50-row limit")))
    out = os.path.join(HERE, "Results_rev1/y/fig9_sched.csv")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out + ".tmp", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["style", "bits", "scheduler", "rows", "proven", "source"])
        w.writeheader(); w.writerows(rows)
    os.replace(out + ".tmp", out)
    print(out, len(rows))


if __name__ == "__main__":
    main()
