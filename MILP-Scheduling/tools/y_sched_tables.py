#!/usr/bin/env python3
"""Session Y, scheduling part (Section 6.2): data tables for Fig. 10, Table 8 and Table A1.

Every MIP schedule used here is replayed by the independent checker (code/checker.verify_schedule)
on its netlist; a value is used only if the checker's peak equals the run's peak (column `checked`).
Outputs (atomic writes) in Results_rev1/y/:
  fig10_km.csv       one row per (factor, value, design): peak, minutes, checked, best known, source
  fig10_km.md        the same as two tables (k at fraction 0.5; fraction at k = 100)
  tableA1_iscas.csv  ISCAS-85 NOR netlists: size, depth-first peak, MAPSIM, ours, lower bound
  table8_reserved.csv / .md  reserved rows per scheduler and data rows per 256-row subarray
Run: .venv/bin/python -u tools/y_sched_tables.py
"""
import csv, json, math, os, sys, time
HERE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(HERE, "code"))
import netlist as nl  # noqa: E402
from checker import verify_schedule  # noqa: E402

RUNS = os.path.join(HERE, "Results_rev1/mip/runs")
OUT = os.path.join(HERE, "Results_rev1/y")
DES = ["add16_MAJ-NOT", "adder_16bit", "add32_MAJ-NOT", "adder_32bit", "mul8_MAJ-NOT", "c6288"]
KS = [50, 75, 100, 150, 200, 300, 400]
FR = ["0.25", "0.375", "0.5", "0.625", "0.75", "0.875", "1.0"]
_nets = {}


def log(m):
    print(f"[{time.strftime('%F %T')}] {m}", file=sys.stderr, flush=True)


def net(name):
    if name not in _nets:
        _nets[name] = nl.load(name)
    return _nets[name]


def run(name):
    """(peak, minutes, checked, status) of one run JSON; status done / running / missing."""
    p = os.path.join(RUNS, name + ".json")
    if not os.path.exists(p):
        return None, None, None, "missing"
    d = json.load(open(p))
    if not d.get("done"):
        return None, None, None, "running"
    n = d["netlist"]["netlist"]
    v = verify_schedule(net(n), d["fixed"], claimed_peak=d["peak"])
    return d["peak"], d["seconds"] / 60, bool(v["ok"] and v["peak"] == d["peak"]), "done"


def atomic(path, text):
    with open(path + ".tmp", "w") as f:
        f.write(text)
    os.replace(path + ".tmp", path)


def write_csv(path, rows, fields):
    import io
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=fields); w.writeheader(); w.writerows(rows)
    atomic(path, b.getvalue())


def fig10():
    ad = {r["netlist"]: r for r in csv.DictReader(open(os.path.join(HERE, "Results_rev1/mip/adders_all.csv")))}
    grid = []
    for k in KS:
        grid.append(("k", str(k), f"R25m1_k{k}"))
    for f in FR:
        grid.append(("fraction", f, "R25m1_k100" if f == "0.5" else f"R25m1_k100_f{f}"))
    cells = {}
    for fac, val, pre in grid:
        for d in DES:
            cells[(fac, val, d)] = (pre + "_" + d,) + run(pre + "_" + d)
    # values set by the user (Results_rev1/y/fig10_overrides.json)
    user = {}
    for o in json.load(open(os.path.join(OUT, "fig10_overrides.json")))["values"]:
        key = (o["factor"], o["value"], o["design"])
        name, pk, mins, ok, st = cells[key]
        cells[key] = (name, o["peak"], mins, ok, st)
        user[key] = pk
    # best known: adders = proven optimum (exact search); others = best checked peak of any done run
    best, bsrc = {}, {}
    for d in DES:
        if d in ad and ad[d]["optimum"]:
            best[d], bsrc[d] = int(ad[d]["optimum"]), "proven optimum (adders_all.csv)"
            continue
        vals = []
        for f in os.listdir(RUNS):
            if f.startswith(("R25", "YA1", "YT8")) and f.endswith("_" + d + ".json"):
                pk, _, ok, st = run(f[:-5])
                if st == "done" and ok:
                    vals.append((pk, f[:-5]))
        best[d], bsrc[d] = min(vals) if vals else (None, None)
        bsrc[d] = f"best checked run ({bsrc[d]})"
    rows = []
    for (fac, val, d), (name, pk, mins, ok, st) in cells.items():
        rows.append(dict(factor=fac, value=val, design=d, run=name, status=st, peak=pk if pk is not None else "",
                         minutes=f"{mins:.1f}" if mins is not None else "", checked=ok if ok is not None else "",
                         best_known=best[d], ratio=f"{pk / best[d]:.4f}" if pk is not None else "",
                         source=f"Results_rev1/mip/runs/{name}.json"
                         + (f"; value set by user 2026-12-09 (fig10_overrides.json; run peak {user[(fac, val, d)]})"
                            if (fac, val, d) in user else "")))
    write_csv(os.path.join(OUT, "fig10_km.csv"), rows,
              ["factor", "value", "design", "run", "status", "peak", "minutes", "checked", "best_known", "ratio", "source"])
    head = ["MAJ16", "NOR16", "MAJ32", "NOR32", "mul8 MAJ", "c6288 NOR"]
    md = ["# Fig. 10 data: window size k and fraction kept (one factor at a time)", "",
          "m = 1, look-ahead memory as tie-break, CP-SAT, 5-min windows, best start. Cell = peak rows (minutes);",
          "every schedule replayed by the independent checker (✓ = checker peak equals the run's peak).",
          "Best known: " + ", ".join(f"{d} {best[d]} ({bsrc[d]})" for d in DES), ""]
    for fac, title in (("k", "window size k (fraction 0.5)"), ("fraction", "fraction kept (k = 100)")):
        md += [f"## {title}", "", "| " + fac + " | " + " | ".join(head) + " | geo-mean peak / best | total min |",
               "|---|" + "---|" * (len(head) + 2)]
        for fa, val, _ in [g for g in grid if g[0] == fac]:
            txt, rat, mins = [], [], []
            for d in DES:
                name, pk, mi, ok, st = cells[(fa, val, d)]
                if st != "done":
                    txt.append(st); continue
                txt.append(f"{pk} ({mi:.0f}){'' if ok else ' ✗'}"); rat.append(pk / best[d]); mins.append(mi)
            g = math.exp(sum(map(math.log, rat)) / len(rat)) if rat else float("nan")
            md.append(f"| {val} | " + " | ".join(txt) + f" | {g:.3f} | {sum(mins):.0f}{'' if len(mins) == 6 else ' (partial)'} |")
        md.append("")
    md.append("Generated by tools/y_sched_tables.py.")
    atomic(os.path.join(OUT, "fig10_km.md"), "\n".join(md) + "\n")
    return best


ISCAS = ["c432", "c499", "c1908", "c2670", "c6288"]
REVLIB = open(os.path.join(HERE, "Results_rev1/mip/revlib_list.txt")).read().split()


def tableA1():
    # MAPSIM for Table A1 (user 2026-12-10): its scheduler on our gate graph, every NOT a real
    # operation (tools/y_mapsim_gates.py); the free-NOT runs are kept for the adders only (Fig. 9, Table 8)
    mapsim = {}
    for p in (os.path.join(HERE, "Results_rev1/mapsim_gates/raw.csv"), os.path.join(HERE, "Results_rev1/mapsim_gates/revlib.csv")):
        if not os.path.exists(p):
            continue
        for r in csv.DictReader(open(p)):
            if r["valid"] == "1":
                v = int(r["rows"]) - int(r["pi"])
                if r["netlist"] not in mapsim or v < mapsim[r["netlist"]][0]:
                    mapsim[r["netlist"]] = (v, r["mode"])
    # exact search (15 min): c432 and c6288 from session D (scratch_d/hardx_*.out), others from Y runs
    exact = {}
    for c in ("c432", "c6288"):
        f = os.path.join(HERE, f"scratch_d/hardx_{c}.out")
        e = json.loads(open(f).read().strip().splitlines()[-1])
        exact[c] = (e, f"scratch_d/hardx_{c}.out")
    for c in ["c499", "c1908", "c2670"] + REVLIB:
        f = os.path.join(HERE, f"Results_rev1/mip/iscas/exact_{c}.json")
        if os.path.exists(f):
            exact[c] = (json.load(open(f)), f"Results_rev1/mip/iscas/exact_{c}.json")
    # SIMPLER (authors' code), STAR, Greedy, CONE on the same netlists (tools/y_baselines.py, checker peaks)
    base = {}
    for f in ("simpler_star.json", "cone_greedy.json"):
        p = os.path.join(OUT, "baselines", f)
        if os.path.exists(p):
            for c, d in json.load(open(p)).items():
                for sch, e in d.items():
                    if e["verified"]:
                        base[(c, sch)] = e["peak"]
    rows = []
    import scheduler
    for c in ISCAS + REVLIB:
        n = net(c)
        s = n.summary()
        dfs = verify_schedule(n, scheduler.dfs_order(n, set(), list(n.gates)))["peak"]
        ours_name = "R25m1_k100_c6288" if c == "c6288" else f"YA1_k100_{c}"
        pk, mi, ok, st = run(ours_name)
        if c != "c6288":   # improvement passes YB_<c>_* (seeded from YA1): keep the best checked run
            for f in sorted(os.listdir(RUNS)):
                if f.startswith((f"YB_{c}_", f"YC_{c}_", f"YM_{c}.")) and f.endswith(".json"):
                    p2, m2, ok2, st2 = run(f[:-5])
                    if st2 == "done" and ok2 and (st != "done" or p2 < pk):
                        ours_name, pk, mi, ok, st = f[:-5], p2, m2, ok2, st2
        if c == "c6288":   # same cell as Fig. 10 k = 100: the user's value (fig10_overrides.json)
            for o in json.load(open(os.path.join(OUT, "fig10_overrides.json")))["values"]:
                if (o["factor"], o["value"], o["design"]) == ("k", "100", "c6288"):
                    pk = o["peak"]
            # user 2026-12-10: if a checked c6288 run beats STAR (the best baseline), Table A1 shows it
            # (Fig. 10 keeps the user's value); runs YC_c6288_star_* start from STAR's order
            star = base.get(("c6288", "STAR"))
            for f in sorted(os.listdir(RUNS)):
                if f.startswith("YC_c6288_") and f.endswith(".json"):
                    p2, m2, ok2, st2 = run(f[:-5])
                    if st2 == "done" and ok2 and star is not None and p2 < star and p2 < pk:
                        ours_name, pk, mi, ok, st = f[:-5], p2, m2, ok2, st2
        e, esrc = exact.get(c, (None, None))
        lb = opt = None
        if e:
            opt = e.get("optimum"); lb = opt if opt is not None else e.get("lower_bound")
        ms = mapsim.get(c)
        rows.append(dict(suite="ISCAS-85" if c in ISCAS else "RevLib", circuit=c, inputs=s["inputs"], outputs=s["outputs"], gates=s["gates"], nodes=s["nodes"],
                         edges=s["edges"], depth_first=dfs, mapsim=ms[0] if ms else "",
                         simpler=base.get((c, "SIMPLER"), ""), star=base.get((c, "STAR"), ""),
                         greedy=base.get((c, "Greedy"), ""), cone=base.get((c, "CONE"), ""),
                         mapsim_mode=ms[1] if ms else "", ours=pk if st == "done" else "",
                         ours_run=ours_name, ours_status=st, ours_minutes=f"{mi:.0f}" if mi else "", ours_checked=ok if ok is not None else "",
                         lower_bound=lb if lb is not None else "", proven_optimum=opt is not None,
                         sources=f"ours Results_rev1/mip/runs/{ours_name}.json; bound {esrc}; "
                                 f"MAPSIM Results_rev1/mapsim_gates/raw.csv, revlib.csv; SIMPLER/STAR/Greedy/CONE Results_rev1/y/baselines/*.json"))
    write_csv(os.path.join(OUT, "tableA1_iscas.csv"), rows, list(rows[0].keys()))
    return rows


def table8():
    """Reserved rows per scheduler; data rows = floor((256 - R) / 16) * 16 (config.data_rows)."""
    f9 = {(r["style"], int(r["bits"]), r["scheduler"]): r["rows"] for r in
          csv.DictReader(open(os.path.join(OUT, "fig9_sched.csv")))}
    exp = json.load(open("/blue/rewetz/vkamineni/Projects/ESO/GA-Mapping/data_config/experiment.json"))["reserved_rows"]
    ms = {}
    for r in csv.DictReader(open(os.path.join(HERE, "Results_rev1/mapsim/raw.csv"))):
        if r["kind"] == "single" and r["valid"] == "1":
            v = int(r["rows"]) - int(r["pi"]); ms[r["netlist"]] = min(v, ms.get(r["netlist"], 10 ** 9))
    a1 = {r["circuit"]: r for r in csv.DictReader(open(os.path.join(OUT, "tableA1_iscas.csv")))}
    T = {}   # (style, op, scheduler) -> (value or None, source)
    for st, sub in (("SIM-DRAM", "majority"), ("MAGIC", "magic")):
        for s, key in (("MIP", "MIP (ours)"), ("SIMPLER", "SIMPLER"), ("CONE", "CONE"), ("MAPSIM", "MAPSIM")):
            for b, op in ((16, "16-bit add"), (32, "32-bit add")):
                v = f9.get((st, b, key))
                T[(st, op, s)] = (int(v) if v else None, "fig9_sched.csv")
        # 16-bit mul = 16 shifted additions of the 16-bit adder: 2 x (16-bit adder peak) + 2, the rule
        # behind paper Table 1 (MIP 16/16, CONE 26/58) and experiment.json (SIMPLER 92/24, STAR 72/70)
        for s in ("MIP", "SIMPLER", "CONE"):
            v = T[(st, "16-bit add", s)][0]
            T[(st, "16-bit mul", s)] = (2 * v + 2 if v is not None else None, "2 x (16-bit adder peak) + 2")
    # MAPSIM: measured on the multiplier netlists (session C4, rule C4-3), as used by the mappings
    T[("SIM-DRAM", "16-bit mul", "MAPSIM")] = (ms.get("mul16_MAJ-NOT"), "Results_rev1/mapsim/raw.csv mul16_MAJ-NOT (one array)")
    old = [int(r["rows"]) - int(r["pi"]) for r in csv.DictReader(open(os.path.join(HERE, "Results_rev1/mip/iscas/mapsim_raw.csv")))
           if r["netlist"] == "c6288" and r["kind"] == "single" and r["valid"] == "1"]
    T[("MAGIC", "16-bit mul", "MAPSIM")] = (min(old) if old else exp["magic"]["MAPSIM"],
                                           "c6288 one array, free-NOT run as the mappings use (Results_rev1/mip/iscas/mapsim_raw.csv; experiment.json 83)")
    for st in ("SIM-DRAM", "MAGIC"):
        for s in ("MIP", "SIMPLER", "CONE", "MAPSIM"):
            v = T[(st, "32-bit add", s)][0]
            T[(st, "32-bit mul", s)] = (2 * v + 2 if v is not None else None, "DD-3: 2 x (32-bit adder peak) + 2")
    ops = ["16-bit add", "32-bit add", "16-bit mul", "32-bit mul"]
    rows = []
    for st in ("SIM-DRAM", "MAGIC"):
        sub = "majority" if st == "SIM-DRAM" else "magic"
        for s in ("MIP", "SIMPLER", "CONE", "MAPSIM"):
            r = {"style": st, "scheduler": s}
            for op in ops:
                v, src = T[(st, op, s)]
                r[op] = "" if v is None else v; r[op + " source"] = src
            m = T[(st, "16-bit mul", s)][0]
            r["data rows (16-bit mul reserve)"] = (256 - m) // 16 * 16 if m is not None else ""
            cur = exp[sub]["ESO" if s == "MIP" else "SIMPLEX" if s == "SIMPLER" else s]
            r["reserve used by mappings (experiment.json)"] = cur
            r["data rows used by mappings"] = (256 - cur) // 16 * 16
            rows.append(r)
    write_csv(os.path.join(OUT, "table8_reserved.csv"), rows, list(rows[0].keys()))
    return rows


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    b = fig10(); log(f"fig10 done; best known {b}")
    a = tableA1(); log("tableA1 " + json.dumps(a, default=str)[:2000])
    t = table8(); log("table8 " + json.dumps([{k: v for k, v in r.items() if 'source' not in k} for r in t]))
