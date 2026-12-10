"""Y-O1: MAPSIM single-array scan for c2670, all three modes.

run_mapsim.py rejects every c2670 run because MAPSIM's reader keeps 36 of the 50 outputs
(and 601 of 669 gates), so its linear scan never stops. This script runs the same scan
(smallest rows >= |PI|+1 on one array) but accepts a run whose ONLY rejection is that
interface mismatch, and records the mismatch in the reason column. Writes one CSV row per mode.
  python -u tools/y_mapsim_c2670.py OUT.csv
"""
import csv, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_mapsim as R

BIN = "/blue/rewetz/vkamineni/Projects/ESO/Baselines/MAPSIM/build/src/MAPSIM"
V = "Results_rev1/mip/iscas/verilog/c2670.v"
PI, PO, GATES = 233, 50, 669

def log(m): print(time.strftime("[%F %T] ") + m, file=sys.stderr, flush=True)

out = sys.argv[1]; rows_out = []
for mode in R.MODES:
    t0 = time.time(); best = None
    for rows in range(PI + 1, 4000):
        r = R.run_once(BIN, V, "c2670", mode, rows, 1, GATES, 300, None, PI, PO)
        only_iface = r["reason"].startswith("MAPSIM read ") and ";" not in r["reason"]
        if r["valid"] or only_iface:
            best = {**r, "mode": mode, "netlist": "c2670", "substrate": "magic", "kind": "single",
                    "pi": PI, "po": PO, "our_gates": GATES, "valid": r["valid"],
                    "fail_below": rows - 1, "checked_below": rows - PI - 1}
            break
    log(f"c2670 {mode} single rows={best and best['rows']} reason={best and best['reason']} ({time.time()-t0:.0f}s)")
    if best: rows_out.append(best)
tmp = out + ".tmp"
with open(tmp, "w", newline="") as f:
    w = csv.DictWriter(f, R.FIELDS, extrasaction="ignore"); w.writeheader(); w.writerows(rows_out)
os.replace(tmp, out)
log(f"wrote {len(rows_out)} rows to {out}")
