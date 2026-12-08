"""The DC5-5 random pool for the C5 Ramulator check (session C5).

Every (method, layer, capacity) of the pilot models becomes a point; points that share the exact
shape, method, capacity and genome are simulated once (rule 10) and list every layer they stand for.
The pool is a seeded random sample, stratified over (model, layer kind, method): strata are visited
in a seeded random order, one point at a time, until pool_size points are drawn. Knobs:
experiment.json "ramulator" (pool_seed, pool_size, models, methods, substrates, capacity_GiB).

  python3 tools/ramulator_pool.py --out results_rev1/ramulator/pool.json [--all]
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)

from ramulator_points import Points  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402


def kind(pt) -> str:
    if pt["kernel"] == "gemm":
        return "fc"
    if pt["depthwise"]:
        return "depthwise"
    R, S = pt["problem"][5], pt["problem"][6]
    return "conv1x1" if R == 1 and S == 1 else "conv_kxk"


def all_points(P: Points, rc: dict):
    seen = {}
    for model in rc["models"]:
        for sub in rc["substrates"]:
            for gib in rc["capacity_GiB"]:
                t0 = time.time()
                pts = P.model_points(model, sub, gib, rc["methods"])
                print(f"[{time.strftime('%H:%M:%S')}] {model} {sub} {gib} GiB: {len(pts)} layer points "
                      f"({time.time() - t0:.0f}s)", file=sys.stderr, flush=True)
                for pt in pts:
                    k = json.dumps([pt["method"], pt["key"], sub, gib, pt["genome"], pt["weight_load"]])
                    if k in seen:
                        seen[k]["layers"].append(dict(model=model, layer=pt["layer"], layer_index=pt["layer_index"]))
                        continue
                    pt["kind"] = kind(pt)
                    pt["layers"] = [dict(model=model, layer=pt["layer"], layer_index=pt["layer_index"])]
                    seen[k] = pt
    return list(seen.values())


def sample(points, size, seed):
    rng = random.Random(seed)
    strata = {}
    for p in points:
        strata.setdefault((p["model"], p["kind"], p["method"]), []).append(p)
    keys = sorted(strata)
    for k in keys:
        rng.shuffle(strata[k])
    order = keys[:]
    rng.shuffle(order)
    out = []
    while len(out) < size and any(strata[k] for k in order):
        for k in order:
            if strata[k] and len(out) < size:
                out.append(strata[k].pop())
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--all", action="store_true", help="every point, not the random pool (after DC5-5 review)")
    a = ap.parse_args(argv)
    P = Points()
    rc = P.rcfg
    pts = all_points(P, rc)
    chosen = pts if a.all else sample(pts, int(rc["pool_size"]), int(rc["pool_seed"]))
    # C5-4b mechanism subset: the first drawn point of each method (one per method), simulated also
    # with each mechanism off and with per-bank commands; the rest run with everything on only
    got = set()
    for p in chosen:
        p["mech_subset"] = p["method"] not in got
        got.add(p["method"])
    rec = dict(git=cfg.git_hash(), ramulator=rc, n_unique_points=len(pts), n_points=len(chosen),
               strata_counts={}, points=chosen)
    for p in chosen:
        k = f"{p['model']}|{p['kind']}|{p['method']}"
        rec["strata_counts"][k] = rec["strata_counts"].get(k, 0) + 1
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    tmp = a.out + ".tmp"
    json.dump(rec, open(tmp, "w"), indent=1)
    os.replace(tmp, a.out)
    print(f"{len(chosen)} of {len(pts)} unique points -> {a.out}")


if __name__ == "__main__":
    main()
