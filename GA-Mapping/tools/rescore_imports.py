"""P6a-4: re-score the imported baseline mappings (OptiPIM bank level, its ASIC/CoSA mode at bank
level, and its HEUR traces) with the current cost model, through the same pass loop and
allocator as ours, and compare them with ours per model.

From GA-Mapping/ (compute node; BERT allocations need minutes):
    python3 -u tools/rescore_imports.py import            # 1. JSONL per config x substrate (git hash in every row)
    python3 -u tools/rescore_imports.py archives          # 2. archives_<method>/ per unique shape
    python3 -u tools/rescore_imports.py report --procs 16 # 3. results_rev1/baselines_imports.{md,json}

1. ``import_optipim.import_dir`` / ``import_heur`` from OptiPIM's logs and traces (bank level,
   converted by the bank -> subarray rule; rule-2 inter-subarray copies with the current
   dram.json: LISA on SIM-DRAM, the tile-buffer path on MAGIC, D24).
2. One archive file per (unique shape, substrate), the format of ``fit_report.py archive`` plus
   ``imports``: the converted mappings of every layer with that shape (genome, stacked subarrays
   v, row copies per PE by hop). ``fit_report.load_archives`` re-scores them with
   ``import_optipim.rule2_archive`` (current cost model + copies, all pass variants, D20).
3. Per model, substrate and capacity: the baseline's plan (``allocator.plan_model``, sequential
   reload, D14) against ours (``reload_mode`` of experiment.json) on the layers the baseline
   covers; a model is complete when every layer is covered. Per layer: minimum-energy point
   ratio (baseline / ours).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import defaultdict
from multiprocessing import Pool

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.dirname(__file__))

import fit_report as fr  # noqa: E402
from Genetic_Algorithm import allocator as al  # noqa: E402
from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm.baselines import import_optipim as imp  # noqa: E402
from Genetic_Algorithm.baselines import search_common as sc  # noqa: E402
from Genetic_Algorithm.ga_optimizer import load_problem_mlir  # noqa: E402

# OptiPIM's clone is git-ignored: it lives in the main checkout (worktrees have none)
OPTIPIM = os.environ.get("ESO_OPTIPIM") or next(
    (p for p in (os.path.join(ROOT, "..", "Baselines", "OptiPIM"),
                 os.path.join(ROOT, "..", "..", "ESO", "Baselines", "OptiPIM")) if os.path.isdir(p)),
    os.path.join(ROOT, "..", "Baselines", "OptiPIM"))
OPTIPIM = os.path.abspath(OPTIPIM)
# OptiPIM's logs (*.log) are git-ignored: a worktree has none, so fall back to the main checkout's
LOGS = os.environ.get("ESO_OPTIPIM_LOGS") or next(
    (p for p in (os.path.join(ROOT, "Results_rev1", "optipim"),
                 os.path.join(ROOT, "..", "..", "ESO", "GA-Mapping", "Results_rev1", "optipim"))
     if os.path.isdir(os.path.join(p, "bank")) and any(f.endswith(".log") for _r, _d, fs in os.walk(os.path.join(p, "bank")) for f in fs)),
    os.path.join(ROOT, "Results_rev1", "optipim"))
LOGS = os.path.abspath(LOGS)
# method -> (kind, OptiPIM config dir or HEUR variant, JSONL stem)
METHODS = {
    "optipim": ("log", "bank", "Results_rev1/optipim/bank"),
    "asic": ("log", "asic_bank", "Results_rev1/optipim/asic_bank"),
    "heur": ("heur", "heuristic_1", "Results_rev1/optipim_heur/heuristic_1"),
    "heur2": ("heur", "heuristic_2", "Results_rev1/optipim_heur/heuristic_2"),
}
LABEL = {"optipim": "OptiPIM (bank)", "asic": "ASIC/CoSA (bank)", "heur": "HEUR (heuristic_1)",
         "heur2": "HEUR (heuristic_2)"}
OURS = "results_rev1/archives_p3b_ga1024"
log = fr.log


def jsonl(method, sub, out_dir=""):
    """The method's JSONL file; with ``out_dir`` (factorial cells, session C4) the same file name
    in that directory."""
    stem = METHODS[method][2]
    if out_dir:
        return os.path.join(out_dir, f"{os.path.basename(stem)}_{sub}.jsonl")
    return os.path.join(ROOT, f"{stem}_{sub}.jsonl")


def cmd_import(a):
    git = cfg.git_hash()
    sha = cfg._sha(cfg.ARCH)
    exp = fr.experiment(a)
    if a.out_dir:
        os.makedirs(a.out_dir, exist_ok=True)
    for m in a.methods.split(","):
        kind, src, _ = METHODS[m]
        for sub in fr.SUBSTRATES:
            out = jsonl(m, sub, a.out_dir)
            # DC4-3: the baseline reserves the rows of the experiment's scheduler in every subarray
            res_rows = int(exp["reserved_rows"][sub][exp["scheduler"]])
            t0 = time.time()
            if kind == "log":
                imp.import_dir(LOGS, src, cfg.ARCH, out, sub, reserved_rows=res_rows)
            else:
                imp.import_heur(os.path.join(OPTIPIM, "baseline_mappings"), src, cfg.ARCH, out, sub,
                                reserved_rows=res_rows)
            rows = [json.loads(x) for x in open(out)]
            for r in rows:
                r["git"] = git
                r["dram_sha256"] = sha
                r["scheduler"] = exp["scheduler"]
            with open(out + ".tmp", "w") as f:
                f.write("".join(json.dumps(r) + "\n" for r in rows))
            os.replace(out + ".tmp", out)
            ok = sum(r["status"] == "ok" for r in rows)
            log(f"{m} {sub}: {len(rows)} rows, {ok} ok, {time.time() - t0:.0f} s -> {os.path.relpath(out, ROOT)}")


def layer_file(model, name):
    return os.path.join(ROOT, "nn_models", model, "single_layers", "65536banks", name)


def cmd_archives(a):
    exp = fr.experiment(a)
    for m in a.methods.split(","):
        out = os.path.join(ROOT, "results_rev1", f"archives_{m}")
        os.makedirs(out, exist_ok=True)
        for sub in fr.SUBSTRATES:
            sub_cfg = cfg.dram()["substrates"][sub]
            groups = defaultdict(list)
            paths = {}
            for r in map(json.loads, open(jsonl(m, sub))):
                if r["status"] != "ok":
                    continue
                path = layer_file(r["model"], r["layer"])
                key = fr.shape_key(load_problem_mlir(path))
                paths.setdefault(key, path)
                groups[key].append({"genome": r["genome"], "spread": r["vertical_spread"],
                                    "copies": r["intra_row_copies_per_pe"], "model": r["model"],
                                    "layer": r["layer"], "git": r.get("git"),
                                    "rows": int(r["subarray_rows"])})
            n_empty = 0
            for key, ims in sorted(groups.items()):
                spec = fr.layer_spec(paths[key], sub, exp)
                arc = imp.rule2_archive(spec, ims, sub_cfg, cfg.max_T(exp))
                n_empty += not arc
                sc.write_archive(
                    os.path.join(out, sc.archive_name(key, sub)), key=key,
                    layer=os.path.relpath(paths[key], ROOT), sub=sub, archive=arc, evals=0,
                    seconds=0.0, settings={"method": m, "source": METHODS[m][1]},
                    provenance=cfg.provenance(exp, spec.hw), extra={"imports": ims, "method": m})
            log(f"{m} {sub}: {len(groups)} shapes, {n_empty} without a feasible point -> {os.path.relpath(out, ROOT)}")


def _plan(args):
    method, model, sub, gib, pts_b, pts_o, exp = args
    hw0 = fr.layer_spec(fr.model_layers(model)[0], sub, exp).hw
    hw_ = cfg.hw_for_capacity(hw0, gib)
    out = {}
    for who, pts, pip in (("base", pts_b, False), ("ours", pts_o, exp["reload_mode"] == "pipelined")):
        try:
            p = fr.plan_row(pts, hw_, pip, exp)
            out[who] = dict(fits=p.fits, groups=len(p.groups), energy=p.energy, latency=p.latency,
                            e_reload=p.e_reload, pe_used=p.pe_used)
        except ValueError as e:          # a layer has no point within the chip at this capacity
            out[who] = dict(error=str(e))
    return method, model, sub, gib, out


def cmd_report(a):
    exp = fr.experiment(a)
    log("loading our archives")
    ours = fr.load_archives(os.path.join(ROOT, a.ours), exp)
    models = a.models.split(",") if a.models else fr.MODELS
    jobs, per_layer, cover = [], [], {}
    for m in a.methods.split(","):
        log(f"loading archives_{m}")
        base = fr.load_archives(os.path.join(ROOT, "results_rev1", f"archives_{m}"), exp)
        for model in models:
            for sub in fr.SUBSTRATES:
                lb, lo, names = [], [], []
                files = fr.model_layers(model)
                for f in files:
                    k = (fr.shape_key(load_problem_mlir(f)), sub)
                    pb = base.get(k)
                    if pb:
                        lb.append(pb)
                        lo.append(ours[k])
                        names.append(os.path.basename(f))
                        eb, eo = min(p.energy for p in pb), min(p.energy for p in ours[k])
                        per_layer.append(dict(method=m, model=model, sub=sub, layer=os.path.basename(f),
                                              energy_ratio=eb / eo))
                cover[(m, model, sub)] = (len(lb), len(files))
                if lb:
                    for gib in exp["capacity_GiB"]:
                        jobs.append((m, model, sub, gib, lb, lo, exp))
    log(f"{len(jobs)} allocations on {a.procs} processes")
    res = {}
    with Pool(a.procs) as pool:
        for m, model, sub, gib, out in pool.imap_unordered(_plan, jobs):
            res[(m, model, sub, gib)] = out
            log(f"done {m} {model} {sub} {gib:g} GiB")
    write_report(a, exp, res, per_layer, cover, models)


def _fmt(o):
    if "error" in o:
        return "no fit"
    return "resident" if o["fits"] else f"{o['groups']} groups"


def write_report(a, exp, res, per_layer, cover, models):
    import statistics as st
    L = [f"# Imported baselines re-scored with the current cost model (P6a-4)\n",
         f"Git `{cfg.git_hash()[:10]}`, dram.json sha256 `{cfg._sha(cfg.ARCH)[:12]}`. Ours: `{a.ours}`. "
         f"Every mapping: converted bank -> subarray (rule 1), rule-2 inter-subarray copies (SIM-DRAM: LISA; "
         f"MAGIC: tile-buffer path, D24), all pass variants (D20), allocator `{exp['allocator_objective']}` "
         f"(tolerance {exp['energy_tolerance']}), baselines sequential reload (D14), ours "
         f"`{exp['reload_mode']}`. Ratios are baseline / ours on the layers the baseline covers "
         f"(> 1: ours better). Models: {', '.join(models)}.\n"]
    for m in a.methods.split(","):
        L.append(f"\n## {LABEL[m]}\n")
        L.append("| Model | Substrate | Layers covered | " + " | ".join(
            f"{g:g} GiB: E ratio | {g:g} GiB: latency ratio | {g:g} GiB: fit base / ours" for g in exp["capacity_GiB"]) + " |")
        L.append("|---|---|---|" + "---|---|---|" * len(exp["capacity_GiB"]))
        for model in models:
            for sub in fr.SUBSTRATES:
                n, tot = cover[(m, model, sub)]
                cells = []
                for g in exp["capacity_GiB"]:
                    o = res.get((m, model, sub, g))
                    if not o or "error" in o["base"] or "error" in o["ours"]:
                        cells += ["-", "-", f"{_fmt(o['base']) if o else '-'} / {_fmt(o['ours']) if o else '-'}"]
                        continue
                    cells += [f"{o['base']['energy'] / o['ours']['energy']:.2f}",
                              f"{o['base']['latency'] / o['ours']['latency']:.2f}",
                              f"{_fmt(o['base'])} / {_fmt(o['ours'])}"]
                lab = "MAGIC" if sub == "magic" else "SIM-DRAM"
                L.append(f"| {model} | {lab} | {n}/{tot}{'' if n == tot else ' (partial)'} | " + " | ".join(cells) + " |")
        pl = [x["energy_ratio"] for x in per_layer if x["method"] == m]
        if pl:
            worse = [x for x in per_layer if x["method"] == m and x["energy_ratio"] < 1 - 1e-9]
            L.append(f"\nPer layer (minimum-energy point, baseline / ours, {len(pl)} layer x substrate cases): "
                     f"median {st.median(pl):.2f}, min {min(pl):.3f}, max {max(pl):.1f}; "
                     f"cases where the baseline's point has less energy: {len(worse)}.\n")
            for x in worse[:20]:
                L.append(f"- {x['model']} {x['layer']} {x['sub']}: {x['energy_ratio']:.4f}")
    md = "\n".join(L) + "\n"
    out = os.path.join(ROOT, "results_rev1", "baselines_imports.md")
    with open(out + ".tmp", "w") as f:
        f.write(md)
    os.replace(out + ".tmp", out)
    with open(out[:-3] + ".json.tmp", "w") as f:
        json.dump({"git": cfg.git_hash(), "dram_sha256": cfg._sha(cfg.ARCH), "provenance": cfg.provenance(exp),
                   "plans": [dict(method=k[0], model=k[1], substrate=k[2], gib=k[3], **v) for k, v in res.items()],
                   "per_layer": per_layer,
                   "coverage": [dict(method=k[0], model=k[1], substrate=k[2], covered=v[0], layers=v[1])
                                for k, v in cover.items()]}, f, indent=1)
    os.replace(out[:-3] + ".json.tmp", out[:-3] + ".json")
    print(md)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    for name in ("import", "archives", "report"):
        q = sp.add_parser(name)
        q.add_argument("--methods", default=",".join(METHODS))
        q.add_argument("--experiment", default=cfg.EXPERIMENT)
        q.add_argument("--set", action="append")
        q.add_argument("--models", default="")
        q.add_argument("--ours", default=OURS)
        q.add_argument("--procs", type=int, default=os.cpu_count())
        q.add_argument("--out-dir", default="", help="import: write the JSONL files here (factorial cells)")
    a = ap.parse_args()
    {"import": cmd_import, "archives": cmd_archives, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
