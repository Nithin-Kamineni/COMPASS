"""Analytical vs simulated latency, energy and EDP for the C5 Ramulator check (session C5, C5-7).

Reads results_rev1/ramulator/runs/*.json (tools/ramulator_check.py) and writes
results_rev1/ramulator/check.md, check.json and scatter.csv (figure data: one row per point, the
3-panel log-log scatter latency | energy | EDP, colour = method).

Per metric: R^2 of log10(simulated) on log10(analytical) (1:1 line, not a fitted line), MAPE,
median / p95 |error|, the 10 worst points with the term that differs most. Terms:
  energy : inputs (host transfer + copies into PEs) | weights (D27 load) | outputs | compute (AAPs)
  latency: load phase (unique inputs on the host link + weight load) | steps (copies, compute, outputs)
Model level (only when every layer of a model was simulated): baseline / ours, analytical vs simulated.

  python3 tools/ramulator_report.py [--runs DIR] [--pool results_rev1/ramulator/pool.json]
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
OUT = os.path.join(ROOT, "results_rev1", "ramulator")


def sim_parts(r):
    """Simulated energy and latency split into the analytical model's terms."""
    from ramulator_check import sim_energy_parts
    s = r["sim"]
    return sim_energy_parts(s, r["weight_load"]), {"load": s["t_load"], "copies+outputs": s["t_io"],
                                                   "compute": s["t_compute"]}


def ana_parts(r):
    a = r["analytical"]
    bw = min(8, a["n_pe"]) * 409.6
    # t_io = (unique inputs + outputs [+ act operand]) / bw; the output share is bits_out / bw.
    # Copies of inputs into PE rows take no time in the analytical model (A-2: energy only).
    t_out = a["passes"] * a["n_pe"] * a["col_pe"] * a["out_col"] * 16 / bw
    e = {"inputs": a["e_in"], "weights": a["e_load"], "outputs": a["e_out"], "compute": a["e_mul"] + a["e_red"]}
    t = {"load": a["t_io"] - t_out + a["t_load"], "copies+outputs": t_out + a.get("t_copy", 0.0), "compute": a["t_compute"]}
    return e, t


def stats(pairs):
    la = [math.log10(a) for a, s in pairs]
    ls = [math.log10(s) for a, s in pairs]
    mean = sum(ls) / len(ls)
    ss_tot = sum((y - mean) ** 2 for y in ls) or 1e-30
    ss_res = sum((y - x) ** 2 for x, y in zip(la, ls))
    err = [abs(s - a) / a for a, s in pairs]
    srt = sorted(err)
    p95 = srt[min(len(srt) - 1, int(math.ceil(0.95 * len(srt))) - 1)]
    signed = [(s - a) / a for a, s in pairs]
    return dict(n=len(pairs), r2_log=1 - ss_res / ss_tot, mape=sum(err) / len(err), median=statistics.median(err),
                p95=p95, mean_signed=sum(signed) / len(signed), max=max(err))


def load_runs(d):
    rs = []
    for fn in sorted(glob.glob(os.path.join(d, "*.json"))):
        try:
            rs.append(json.load(open(fn)))
        except Exception:
            pass
    return rs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runs", default=os.path.join(OUT, "runs"))
    ap.add_argument("--pool", default=os.path.join(OUT, "pool.json"))
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args(argv)
    rs = load_runs(a.runs)
    # analytical side re-scored with the current cost model and knobs (the simulation does not
    # depend on them), so a knob change (e.g. weight_load_banks) needs no new simulation
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    from ramulator_points import Points, analytical
    P = Points()
    for r in rs:
        r["analytical"] = analytical(P.spec_for(r), r["genome"], r["weight_load"])
    rows = []
    for r in rs:
        an, sm = r["analytical"], r["sim"]
        ea, ta = ana_parts(r)
        es, ts = sim_parts(r)
        rows.append(dict(method=r["label"], model=r["model"], layer=os.path.basename(r["layer"]), kind=r.get("kind", ""),
                         gib=r["gib"], weight_load=r["weight_load"], n_pe=an["n_pe"], col_pe=an["col_pe"],
                         passes=an["passes"],
                         lat_a=an["latency"], lat_s=sm["latency"], en_a=an["energy"],
                         en_s=sum(es.values()), edp_a=an["latency"] * an["energy"], edp_s=sm["latency"] * sum(es.values()),
                         e_terms_a=ea, e_terms_s=es, t_terms_a=ta, t_terms_s=ts,
                         step_scale=sm["compute"]["step_scale"], load_scale=sm["load"]["load_scale"],
                         sampled=sm["compute"]["step_scale"] > 1.0001 or sm["load"]["load_scale"] > 1.0001
                         or sm["io"]["io_scale"] > 1.0001,
                         counts_sim=dict(in_col=sm["compute"]["in_col_max"], fil_col=sm["compute"]["fil_col_max"],
                                         out_col=sm["compute"]["out_col_max"], acc_steps=sm["compute"]["acc_steps"]),
                         counts_ana=dict(in_col=an["in_col"] * an["passes"], fil_col=an["fil_col"],
                                         out_col=an["out_col"] * an["passes"], acc_steps=an["n_red"] * an["passes"]),
                         layers=len(r.get("layers", [1]))))
    if not rows:
        print("no runs")
        return
    metrics = {"latency": ("lat_a", "lat_s"), "energy": ("en_a", "en_s"), "EDP": ("edp_a", "edp_s")}
    summ = {k: stats([(x[ka], x[ks]) for x in rows]) for k, (ka, ks) in metrics.items()}
    by_method = {}
    for x in rows:
        by_method.setdefault(x["method"], []).append(x)
    L = ["# Ramulator 2 check of the analytical cost model (session C5, P7b)\n"]
    pool = json.load(open(a.pool)) if os.path.exists(a.pool) else {}
    L.append(f"{len(rows)} simulated points (SIM-DRAM; random pool of DC5-5: {pool.get('n_points', '?')} of "
             f"{pool.get('n_unique_points', '?')} unique (method, shape, capacity, mapping) points of ResNet-50 + "
             f"EfficientNet-B0). Analytical = current cost model (ours: weights resident; baselines: + weight load "
             f"before the layer, D27). Error = (simulated - analytical) / analytical.\n")
    L.append("| Metric | n | R² (log10, 1:1 line) | MAPE | median abs. error | p95 abs. error | mean signed error | max abs. error |")
    L.append("|---|---|---|---|---|---|---|---|")
    for k, s in summ.items():
        L.append(f"| {k} | {s['n']} | {s['r2_log']:.4f} | {s['mape'] * 100:.1f}% | {s['median'] * 100:.1f}% | "
                 f"{s['p95'] * 100:.1f}% | {s['mean_signed'] * 100:+.1f}% | {s['max'] * 100:.1f}% |")
    band = json.load(open(os.path.join(ROOT, "data_config", "experiment.json")))["ramulator"]["band"]
    L.append(f"\n**Agreement band (DC5-6):** median |error| <= {band['median'] * 100:g}%, p95 <= {band['p95'] * 100:g}% per metric. " +
             "; ".join(f"{k}: {'inside' if s['median'] <= band['median'] and s['p95'] <= band['p95'] else '**outside**'}"
                       for k, s in summ.items()) + ". Outside: the analytical model gets a cited term for the mechanism "
             "that carries the gap (table below); the simulator settings stay at the published device values.\n")
    # ---- C5-4b: share of the gap per mechanism (all on vs. that one off) ----
    mechs = sorted({v for r in rs for v in (r.get("sim_variants") or {})})
    if mechs:
        L.append("\n## Non-idealities (C5-4b): share of the simulated - analytical gap per mechanism\n")
        L.append("Gap = simulated (all mechanisms on, published values) - analytical, summed over points. A mechanism's share = "
                 "(simulated all on - simulated with that mechanism off) / gap; shares need not add to 100% (mechanisms "
                 "interact, and part of the gap is the device timing itself, e.g. an AAP = PRE + ACT + SASEL + BKRD instead "
                 "of 49 ns). Median per-point effect = median over points of (all on - off) / analytical.\n")
        L.append("| Mechanism | what is switched off | latency: share of gap | latency: median per-point effect | energy: share of gap | energy: median per-point effect |")
        L.append("|---|---|---|---|---|---|")
        sys.path.insert(0, os.path.join(ROOT, "tools", "ramulator"))
        import make_config as mc
        gl = sum(r["sim"]["latency"] - r["analytical"]["latency"] for r in rs)
        from ramulator_check import sim_energy_parts
        E = lambda r, s: sum(sim_energy_parts(s, r["weight_load"]).values())  # noqa: E731
        ge = sum(E(r, r["sim"]) - r["analytical"]["energy"] for r in rs)
        for v in [x for x in mechs if x.startswith("no_")]:
            have = [r for r in rs if v in (r.get("sim_variants") or {})]
            dl = [r["sim"]["latency"] - r["sim_variants"][v]["latency"] for r in have]
            de = [E(r, r["sim"]) - E(r, r["sim_variants"][v]) for r in have]
            ml = statistics.median([d / r["analytical"]["latency"] for d, r in zip(dl, have)])
            me = statistics.median([d / r["analytical"]["energy"] for d, r in zip(de, have)])
            m = v[len("no_"):]
            L.append(f"| {m} | {mc.MECHANISMS.get(m, '')} | {sum(dl) / gl * 100 if gl else float('nan'):+.1f}% | {ml * 100:+.2f}% | "
                     f"{sum(de) / ge * 100 if ge else float('nan'):+.1f}% | {me * 100:+.2f}% |")
        if "per_bank" in mechs:
            have = [r for r in rs if "per_bank" in (r.get("sim_variants") or {})]
            ml = statistics.median([(r["sim_variants"]["per_bank"]["latency"] - r["sim"]["latency"]) / r["sim"]["latency"]
                                    for r in have])
            L.append(f"| (design alternative) per-bank AAP commands | instead of HBM-PIM all-bank mode (default): every bank "
                     f"gets its own PRE/ACT/SASEL/BKRD on the channel's one command bus | - | {ml * 100:+.1f}% latency vs. all-bank "
                     f"(median, {len(have)} points) | - | +0.00% |")
        for v in [x for x in mechs if x.startswith("map_")]:
            have = [r for r in rs if v in (r.get("sim_variants") or {})]
            ml = statistics.median([(r["sim_variants"][v]["latency"] - r["sim"]["latency"]) / r["sim"]["latency"] for r in have])
            mx = max((r["sim_variants"][v]["latency"] - r["sim"]["latency"]) / r["sim"]["latency"] for r in have)
            L.append(f"| (address mapping) {v[len('map_'):]} instead of the default | {mc.HOST_MAPS.get(v[len('map_'):], '')} | - | "
                     f"{ml * 100:+.1f}% latency median, {mx * 100:+.1f}% max ({len(have)} points) | - | +0.00% |")
        L.append("| refresh | off by default (knob `ramulator.refresh` in experiment.json; tREFI 3.9 us cited, tRFC "
                 "350 ns only from a secondary source, dram.sources.md C5-T5) | - | - | - | - |")
    L.append("\n## Per method\n")
    L.append("| Method | n | latency median err. | latency mean signed | energy median err. | energy mean signed | EDP median err. |")
    L.append("|---|---|---|---|---|---|---|")
    for mth, xs in sorted(by_method.items()):
        sl = stats([(x["lat_a"], x["lat_s"]) for x in xs])
        se = stats([(x["en_a"], x["en_s"]) for x in xs])
        sd = stats([(x["edp_a"], x["edp_s"]) for x in xs])
        L.append(f"| {mth} | {len(xs)} | {sl['median'] * 100:.1f}% | {sl['mean_signed'] * 100:+.1f}% | "
                 f"{se['median'] * 100:.1f}% | {se['mean_signed'] * 100:+.1f}% | {sd['median'] * 100:.1f}% |")
    for k, (ka, ks) in metrics.items():
        L.append(f"\n## 10 worst points: {k}\n")
        L.append("| Method | Model | Layer | GiB | PEs | cols/PE | T | analytical | simulated | error | term that differs most |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|")
        worst = sorted(rows, key=lambda x: -abs(x[ks] - x[ka]) / x[ka])[:10]
        for x in worst:
            if k == "latency":
                ta, ts = x["t_terms_a"], x["t_terms_s"]
            else:
                ta, ts = x["e_terms_a"], x["e_terms_s"]
            if k == "EDP":
                ta = {**x["t_terms_a"], **x["e_terms_a"]}
                ts = {**x["t_terms_s"], **x["e_terms_s"]}
            term = max(ta, key=lambda t: abs(ts.get(t, 0) - ta[t]))
            L.append(f"| {x['method']} | {x['model']} | {x['layer']} | {x['gib']} | {x['n_pe']} | {x['col_pe']} | "
                     f"{x['passes']} | {x[ka]:.4g} | {x[ks]:.4g} | {(x[ks] - x[ka]) / x[ka] * 100:+.1f}% | {term}: "
                     f"{ta[term]:.3g} -> {ts.get(term, 0):.3g} |")
    L.append("\n## Term totals (sum over points)\n")
    L.append("| Term | analytical | simulated | sim / analytical |")
    L.append("|---|---|---|---|")
    for grp in ("e_terms", "t_terms"):
        for t in rows[0][grp + "_a"]:
            sa = sum(x[grp + "_a"][t] for x in rows)
            ss = sum(x[grp + "_s"][t] for x in rows)
            L.append(f"| {'energy' if grp == 'e_terms' else 'latency'}: {t} | {sa:.4g} | {ss:.4g} | "
                     f"{(ss / sa if sa else float('nan')):.3f} |")
    L.append("\n## Data the simulator's layout code counts vs the cost model (per column)\n")
    agree = {c: sum(1 for x in rows if x["counts_sim"][c] == x["counts_ana"][c]) for c in ("in_col", "fil_col", "out_col")}
    L.append(", ".join(f"{c}: {v}/{len(rows)} equal" for c, v in agree.items()) +
             f". Points sampled (steps or load): {sum(1 for x in rows if x['sampled'])}/{len(rows)}.\n")
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, "check.md.tmp"), "w").write("\n".join(L) + "\n")
    os.replace(os.path.join(a.out, "check.md.tmp"), os.path.join(a.out, "check.md"))
    json.dump(dict(summary=summ, rows=rows), open(os.path.join(a.out, "check.json.tmp"), "w"), indent=1)
    os.replace(os.path.join(a.out, "check.json.tmp"), os.path.join(a.out, "check.json"))
    with open(os.path.join(a.out, "scatter.csv.tmp"), "w") as f:
        f.write("method,model,layer,gib,latency_analytical_ns,latency_simulated_ns,energy_analytical_pJ,"
                "energy_simulated_pJ,edp_analytical,edp_simulated\n")
        for x in rows:
            f.write(f"{x['method']},{x['model']},{x['layer']},{x['gib']},{x['lat_a']},{x['lat_s']},{x['en_a']},"
                    f"{x['en_s']},{x['edp_a']},{x['edp_s']}\n")
    os.replace(os.path.join(a.out, "scatter.csv.tmp"), os.path.join(a.out, "scatter.csv"))
    print("\n".join(L))


if __name__ == "__main__":
    main()
