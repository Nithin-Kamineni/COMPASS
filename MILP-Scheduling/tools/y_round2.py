"""Table A1 round 2: for every circuit whose best checked run is above its exact lower bound,
write improvement runs seeded from that best run (Results_rev1/mip/runs_y_round2.tsv) and submit them.
  .venv/bin/python -u tools/y_round2.py [--no-submit]
"""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tools"))
os.chdir(HERE)
RUNS = "Results_rev1/mip/runs"
CIRC = ["c499", "c1908", "c2670"] + open("Results_rev1/mip/revlib_list.txt").read().split()
BASE = "--mode lookahead --m 1 --coarse-memory secondary --solver cpsat"
VAR = [("dfs", "--warm dfs --k 100 --frac 0.5 --window-time 600"),
       ("greedy", "--warm greedy --k 100 --frac 0.5 --window-time 600"),
       ("k200s1", "--warm best --k 200 --frac 0.5 --window-time 900 --seed 1"),
       ("k400", "--warm best --k 400 --frac 0.5 --window-time 900"),
       ("k150f025", "--warm best --k 150 --frac 0.25 --window-time 600")]


def log(m):
    print(time.strftime("[%F %T] ") + m, file=sys.stderr, flush=True)


def best_run(c):
    best = None
    for f in os.listdir(RUNS):
        if f.endswith(".json") and (f in (f"YA1_k100_{c}.json", f"YM_{c}.json") or f.startswith((f"YB_{c}_", f"YC_{c}_"))):
            d = json.load(open(os.path.join(RUNS, f)))
            if d.get("done") and d.get("verified") and (best is None or d["peak"] < best[0]):
                best = (d["peak"], f)
    return best


lines = []
for c in CIRC:
    b = best_run(c)
    e = f"Results_rev1/mip/iscas/exact_{c}.json"
    lb = None
    if os.path.exists(e):
        x = json.load(open(e)); lb = x.get("optimum") if x.get("optimum") is not None else x.get("lower_bound")
    if b is None:
        log(f"{c}: no finished run, skipped"); continue
    if lb is not None and b[0] <= lb:
        log(f"{c}: best {b[0]} ({b[1]}) = lower bound {lb}, nothing to improve"); continue
    log(f"{c}: best {b[0]} ({b[1]}), lower bound {lb}: {len(VAR)} seeded runs")
    for n, a in VAR:
        lines.append(f"YC_{c}_{n}\tnew\t--netlist {c} {BASE} {a} --seed-run {RUNS}/{b[1]}")
tsv = "Results_rev1/mip/runs_y_round2.tsv"
with open(tsv + ".tmp", "w") as f:
    f.write("\n".join(lines) + "\n")
os.replace(tsv + ".tmp", tsv)
log(f"{len(lines)} runs in {tsv}")
if "--no-submit" not in sys.argv:
    dep = []
    if lines:
        out = subprocess.run(["sbatch", "--parsable", "--job-name=Y_round2", "--qos=rewetz", "--time=05:00:00",
                              f"--array=1-{len(lines)}", "tools/mip_runs.sbatch", tsv], capture_output=True, text=True)
        log("round 2 array " + out.stdout.strip() + out.stderr.strip())
        dep = [f"--dependency=afterany:{out.stdout.strip().split(';')[0]}"]
    out = subprocess.run(["sbatch", "--parsable", "--qos=rewetz"] + dep + ["tools/y_sched_report.sbatch"],
                         capture_output=True, text=True)
    log("report job " + out.stdout.strip() + out.stderr.strip())
