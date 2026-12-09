#!/usr/bin/env python3
"""All-adder results (1..32 bit, SIM-DRAM MAJ/NOT and MAGIC NOR/NOT).

Reads Results_rev1/mip/certificates/certificates_<net>.json (exact optimum,
row-command replay) and runs/F_final_<net>.json (look-ahead + secondary,
CP-SAT, 30 min windows), runs/F_full_<net>.json (one MIP, CP-SAT, 1 h).
Writes Results_rev1/mip/adders_all.{md,csv}.
"""
import csv, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "..", "Results_rev1", "mip")


def ld(p):
    try:
        return json.load(open(p))
    except (OSError, json.JSONDecodeError):
        return {}


def run(n, tag):
    d = ld(os.path.join(R, "runs", f"{tag}_{n}.json"))
    ws = d.get("windows") or []
    return dict(peak=d.get("peak"), ok=d.get("verified"), s=d.get("seconds"),
                windows=len(ws), bound=ws[-1].get("bound") if ws else None)


def main():
    rows = []
    for style, name in (("SIM-DRAM", "add{}_MAJ-NOT"), ("MAGIC", "adder_{}bit")):
        for b in range(1, 33):
            n = name.format(b)
            c = ld(os.path.join(R, "certificates", f"certificates_{n}.json")).get(n, {})
            ex = c.get("exact") or {}
            rp = (c.get("replay") or [{}])[0]
            fi, fu = run(n, "F_final"), run(n, "F_full")
            rows.append(dict(
                style=style, bits=b, netlist=n, gates=c.get("netlist", {}).get("gates"),
                optimum=ex.get("optimum"), lower_bound=c.get("best_lower_bound"),
                exact_s=round(ex.get("seconds") or 0, 2),
                replay_ok=rp.get("replay_ok"), fails_one_row_fewer=rp.get("fails_with_one_row_fewer"),
                final_peak=fi["peak"], final_verified=fi["ok"], final_s=fi["s"], final_windows=fi["windows"],
                full_peak=fu["peak"], full_verified=fu["ok"], full_s=fu["s"], full_bound=fu["bound"]))
    with open(os.path.join(R, "adders_all.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    L = ["# All adders: peak intermediate memory (rows)", "",
         "optimum = exact down-set search (proved: one row fewer is infeasible; "
         "row-command replay on 4096 lanes passes at the optimum and fails with one row fewer).",
         "windowed = look-ahead (k=100, 50 % fixed, m=5, secondary objective), CP-SAT, 30 min/window.",
         "one MIP = whole netlist, CP-SAT, 1 h; 'bound' is the solver's lower bound at stop.", ""]
    for style in ("SIM-DRAM", "MAGIC"):
        L += [f"## {style}", "",
              "| bits | gates | optimum | windowed | time (s) | one MIP | time (s) | MIP bound |",
              "|---|---|---|---|---|---|---|---|"]
        for r in rows:
            if r["style"] != style:
                continue
            fmt = lambda x: "–" if x is None else (f"{x:.0f}" if isinstance(x, float) else str(x))
            L.append(f"| {r['bits']} | {r['gates']} | {r['optimum']} | {r['final_peak']} | {fmt(r['final_s'])} "
                     f"| {r['full_peak']} | {fmt(r['full_s'])} | {fmt(r['full_bound'])} |")
        L.append("")
    tmp = os.path.join(R, "adders_all.md.tmp")
    open(tmp, "w").write("\n".join(L))
    os.replace(tmp, os.path.join(R, "adders_all.md"))
    print("\n".join(L))


if __name__ == "__main__":
    main()
