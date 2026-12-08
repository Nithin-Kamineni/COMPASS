"""C5-2 hand check + C5-6 smoke for the Ramulator check (session C5).

1. Hand check (C5-2): for 5 ResNet-50 layers (ours, 8 GiB), the simulator's own counts (layout code:
   distinct data per column; emitted commands) against what the mapping implies (cost model counts):
   in/fil/out per column, accumulation steps, and the command totals
     BKRD = sum over steps of (mul_aaps + add_aaps if the step accumulates) x waves summed over banks
     BKWR (steps) = input events x 16 bit-rows x PEs in channel 0;  RD = output events x 16 x PEs in channel 0
2. Smoke (C5-6): one layer, ours + GAMMA, 8 and 2 GiB, every C5-4b variant; numbers printed for the
   hand check of energy and latency.
Writes results_rev1/ramulator/smoke.json.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)

import ramulator_check as rc  # noqa: E402
import ramulator_trace as rt  # noqa: E402
from ramulator_points import Points  # noqa: E402


def log(*a):
    print(time.strftime("[%H:%M:%S]"), *a, file=sys.stderr, flush=True)


def hand_check(P, pts, budget):
    out = []
    for pt in pts:
        spec = P.spec_for(pt)
        exp = rt.expected_counts(spec, pt["genome"])
        s = rc.simulate(pt, spec, budget)
        st, ld, io_ = s["compute"], s["load"], s["io"]
        D = 16
        waves_sum = 0
        pes_ch = int(st["pes_ch"])
        banks, ppr = int(st["banks"]), int(st["pes_per_row"])
        for b in range(banks):
            slots = pes_ch // banks + (1 if b < pes_ch % banks else 0)
            waves_sum += math.ceil(slots / ppr)
        T = exp["steps"]
        acc = exp["n_red"] * exp["passes"]          # accumulating steps (lockstep columns)
        bkrd = (T * 2064 + acc * 129) * waves_sum            # per-bank equivalent
        sampled = st["step_scale"] > 1
        row = dict(layer=pt["layer"], genome=pt["genome"], expected=exp,
                   sim_counts=dict(in_col=st["in_col_max"], fil_col=st["fil_col_max"], out_col=st["out_col_max"],
                                   acc_steps=st["acc_steps"], total_steps=st["total_steps"], n_pe=st["n_pe"],
                                   col_pe=st["col_pe"]),
                   bkrd_expected=bkrd, bkrd_sim_scaled=st["cmds"].get("BKRD", 0) * st["step_scale"] * st.get("compute_bank_mult", 1.0),
                   rd_expected=st["out_events"] * D * pes_ch, rd_sim_scaled=io_["cmds"].get("RD", 0) * io_["io_scale"],
                   bkwr_expected=st["in_events"] * D * pes_ch, bkwr_sim_scaled=io_["cmds"].get("BKWR", 0) * io_["io_scale"],
                   t_parts=dict(load=s["t_load"], io=s["t_io"], compute=s["t_compute"]),
                   ns_per_aap_wave=s["t_compute"] / max(1.0, (T * 2064 + acc * 129) * max(1, int(st['max_waves']))),
                   wr_expected=ld["host_wr_in"], wr_sim_scaled=ld["cmds"].get("WR", 0) * ld["load_scale"],
                   sampled=sampled, sim=dict(latency=s["latency"], energy=s["energy"]), analytical=pt["analytical"])
        ok = (row["sim_counts"]["fil_col"] == exp["fil_col"] and row["sim_counts"]["out_col"] == exp["out_col"] * exp["passes"]
              and row["sim_counts"]["in_col"] <= exp["in_col"] * exp["passes"] and row["sim_counts"]["acc_steps"] == acc
              and row["sim_counts"]["total_steps"] == T)
        row["counts_ok"] = bool(ok)
        log(f"hand {pt['layer']}: counts_ok={ok} BKRD {row['bkrd_sim_scaled']:.4g} vs {bkrd:.4g}  RD "
            f"{row['rd_sim_scaled']:.4g} vs {row['rd_expected']:.4g}  BKWR {row['bkwr_sim_scaled']:.4g} vs "
            f"{row['bkwr_expected']:.4g}  WR {row['wr_sim_scaled']:.4g} vs {row['wr_expected']:.4g}  "
            f"t load/io/compute {s['t_load']:.4g}/{s['t_io']:.4g}/{s['t_compute']:.4g} vs ana t_compute {pt['analytical']['t_compute']:.4g} "
            f"ns per AAP {row['ns_per_aap_wave']:.1f} (model 49)  lat sim/ana {s['latency'] / pt['analytical']['latency']:.3f}  E sim/ana {s['energy'] / pt['analytical']['energy']:.3f}")
        out.append(row)
    return out


def main():
    P = Points()
    rcfg = P.rcfg
    budget = int(rcfg["inst_budget"])
    res = {}
    ours8 = P.model_points("resnet50", "majority", 8, ["ours"])
    seen, pick = set(), []
    for pt in ours8:                      # 5 distinct shapes spread over the network
        if pt["key"] not in seen:
            seen.add(pt["key"])
            pick.append(pt)
    pick = [pick[i] for i in sorted({0, len(pick) // 4, len(pick) // 2, 3 * len(pick) // 4, len(pick) - 1})]
    res["hand_check"] = hand_check(P, pick, budget)
    if "--with-variants" not in sys.argv:
        fn = os.path.join(rc.OUT, "smoke.json")
        os.makedirs(rc.OUT, exist_ok=True)
        json.dump(res, open(fn + ".tmp", "w"), indent=1, default=str)
        os.replace(fn + ".tmp", fn)
        print(fn)
        return
    variants = ["all"] + [f"no_{m}" for m in rcfg["mechanisms"]]
    target = pick[len(pick) // 2]["key"]
    res["smoke"] = []
    for gib in (8, 2):
        for pt in P.model_points("resnet50", "majority", gib, ["ours", "gamma"]):
            if pt["key"] != target:
                continue
            t0 = time.time()
            fn, _ = rc.run_point(pt, P.spec_for(pt), budget, False,
                                 os.path.join(rc.OUT, "smoke_runs"), variants)
            r = json.load(open(fn))
            a, s = r["analytical"], r["sim"]
            row = dict(method=pt["label"], gib=gib, layer=pt["layer"], analytical=dict(latency=a["latency"], energy=a["energy"]),
                       sim={v: dict(latency=x["latency"], energy=x["energy"]) for v, x in
                            [("all", s)] + list(r["sim_variants"].items())}, wall_s=time.time() - t0)
            log(f"smoke {pt['label']} {gib} GiB: ana lat {a['latency']:.4g} E {a['energy']:.4g}; " +
                "; ".join(f"{v}: lat {x['latency']:.4g} E {x['energy']:.4g}" for v, x in row["sim"].items()) +
                f" ({row['wall_s']:.0f}s)")
            res["smoke"].append(row)
    os.makedirs(rc.OUT, exist_ok=True)
    fn = os.path.join(rc.OUT, "smoke.json")
    json.dump(res, open(fn + ".tmp", "w"), indent=1, default=str)
    os.replace(fn + ".tmp", fn)
    print(fn)


if __name__ == "__main__":
    main()
