"""Run OptiPIM (ISCA'25, GPL-3.0) on our layers and hardware.

OptiPIM is used as a separate tool: we call its ``pim-opt`` binary and keep only
its stdout. None of its code is copied into this package.

Two configurations (see Baseline-Papers/OptiPIM/GUIDE.md, "Bank to subarray"):

* ``bank``      as evaluated in the OptiPIM paper: one PIM unit (PU) = one bank,
                OptiPIM's own bank geometry (data/dram.json of their repo:
                8192 rows x 8192 columns), PU count = banks on our chip.
                The mapping is converted to subarrays by ``import_optipim``.
* ``subarray``  OptiPIM's subarray-level SIMDRAM instantiation (their Fig. 4c,
                right): one PU = one of our 256-column subarrays/mats, with our
                row budget. Its loop form is then the same as our genome.

Flags are OptiPIM's published defaults (test.sh), except ``--storage-method 2``
(inputs, filters and outputs all stored in the column), which is SIMDRAM's
storage rule in the paper and our row constraint.

Usage (one shard of the layer list; see submit_optipim.sh):
    python -m Genetic_Algorithm.baselines.optipim_run --level subarray \
        --models resnet50 --shard 0/1 --out Results_rev1/optipim
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Tuple

GA_ROOT = Path(__file__).resolve().parents[2]          # .../GA-Mapping
OPTIPIM_DIR = Path(os.environ.get(
    "OPTIPIM_DIR", "/blue/rewetz/vkamineni/Projects/ESO/Baselines/OptiPIM"))

MODELS = ["alexnet", "vgg16", "resnet50", "resnet152", "unet",
          "mobilenet_v2", "efficientnet_b0", "bert"]

# PIM-unit geometry per configuration. "bank" is OptiPIM's own published bank
# geometry; "subarray" is our subarray (rows/cols from our dram.json).
BANK_GEOMETRY = {"numRow": 8192, "numCol": 8192}

_NUM_BANKS = re.compile(r"num_banks\s*=\s*\d+\s*:\s*i32")


def layer_files(model: str, variant: str = "65536banks") -> List[Path]:
    d = GA_ROOT / "nn_models" / model / "single_layers" / variant
    return sorted(p for p in d.glob("*.mlir"))


def all_layers(models: List[str]) -> List[Tuple[str, Path]]:
    return [(m, f) for m in models for f in layer_files(m)]


def make_arch(level: str, our_arch: Dict) -> Dict:
    """OptiPIM arch JSON: our data width, latencies and bandwidth; PU geometry per level."""
    keys = ["dataWidth", "PEBandWidth", "SysBandWidth", "mulLat", "addLat",
            "rowAct", "interColTransLat", "interPETransLat"]
    arch = {k: our_arch[k] for k in keys if k in our_arch}
    if level == "bank":
        arch.update(BANK_GEOMETRY)
    elif level == "subarray":
        arch["numRow"] = int(our_arch["numRow"])
        arch["numCol"] = int(our_arch["numCol"])
    else:
        raise ValueError(level)
    return arch


def set_num_pus(mlir_text: str, num_pus: int) -> str:
    out, n = _NUM_BANKS.subn(f"num_banks = {num_pus} : i32", mlir_text)
    if n != 1:
        raise ValueError(f"expected exactly one num_banks attribute, found {n}")
    return out


# OptiPIM's own ASIC baseline (paper Sec. 6.4.3): COSA's ILP without the
# layout costs = its COSA counting method + COSA objective switches.
MODE_FLAGS = {
    "optipim": ["--number-counting-method", "0", "--obj-method", "0"],
    "asic":    ["--number-counting-method", "1", "--obj-method", "1"],
}


def run_one(mlir: Path, num_pus: int, arch_path: Path, knobs_path: Path,
            workdir: Path, timeout_s: int, mode: str = "optipim") -> Tuple[str, float, int]:
    """Run pim-opt on one layer; returns (stdout+stderr, seconds, returncode)."""
    workdir.mkdir(parents=True, exist_ok=True)
    layer_in = workdir / mlir.name
    layer_in.write_text(set_num_pus(mlir.read_text(), num_pus))
    (workdir / "Result").mkdir(exist_ok=True)
    # Gurobi reads gurobi.env from the working directory: match its thread count
    # to the CPUs Slurm gave us (OptiPIM's own TimeLimit 400 s is left unchanged).
    threads = os.environ.get("SLURM_CPUS_PER_TASK")
    if threads:
        (workdir / "gurobi.env").write_text(f"Threads {threads}\n")
    cmd = [str(OPTIPIM_DIR / "build" / "bin" / "pim-opt"), "--data-layout-pass",
           "--trace-output-path", str(workdir / "Result" / "trace.txt"),
           "--trans-coeff-method", "4", "--target-device-type", "0",
           *MODE_FLAGS[mode], "--storage-method", "2",
           "--config-arch-path", str(arch_path),
           "--config-knobs-path", str(knobs_path), str(layer_in)]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True,
                           timeout=timeout_s)
        text, rc = p.stdout + "\n[STDERR]\n" + p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        out = e.stdout or b""
        text = out.decode(errors="replace") if isinstance(out, bytes) else out
        text += "\n[TIMEOUT]\n"
        rc = -9
    return "COMMAND: " + " ".join(cmd) + "\n" + text, time.time() - t0, rc


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--level", choices=["bank", "subarray"], required=True)
    ap.add_argument("--mode", choices=sorted(MODE_FLAGS), default="optipim",
                    help="optipim = OptiPIM's ILP; asic = its COSA-style ASIC baseline")
    ap.add_argument("--models", nargs="+", default=MODELS)
    ap.add_argument("--arch", default=str(GA_ROOT / "data_config" / "dram.json"),
                    help="our dram.json (data width, latencies, subarray geometry)")
    ap.add_argument("--num-pus", type=int, required=True,
                    help="PIM units available to one layer: banks on the chip "
                         "(bank level) or subarrays on the chip (subarray level)")
    ap.add_argument("--shard", default="0/1", help="i/n: run every n-th layer from i")
    ap.add_argument("--out", default=str(GA_ROOT / "Results_rev1" / "optipim"))
    ap.add_argument("--timeout", type=int, default=900,
                    help="wall-clock cap per layer; OptiPIM's own Gurobi limit is 400 s")
    ap.add_argument("--limit", type=int, default=0, help="only the first N layers (smoke)")
    args = ap.parse_args(argv)

    i, n = (int(x) for x in args.shard.split("/"))
    layers = all_layers(args.models)
    if args.limit:
        layers = layers[: args.limit]
    mine = layers[i::n]

    out = Path(args.out) / (args.level if args.mode == "optipim" else f"{args.mode}_{args.level}")
    out.mkdir(parents=True, exist_ok=True)
    arch = make_arch(args.level, json.loads(Path(args.arch).read_text()))
    arch_path = out / "optipim_arch.json"
    knobs_path = OPTIPIM_DIR / "data" / "knobs.json"   # OptiPIM's published weights (all 1.0)
    # Same content for every shard; write via a temp file + rename (no torn reads).
    with tempfile.NamedTemporaryFile("w", dir=out, delete=False, suffix=".tmp") as tf:
        json.dump(arch, tf, indent=2)
    os.replace(tf.name, arch_path)

    for model, mlir in mine:
        log = out / model / (mlir.stem + ".log")
        digest = hashlib.sha1(mlir.read_bytes() + json.dumps(arch, sort_keys=True).encode()).hexdigest()
        if log.exists():
            old = log.read_text()
            same = (f"NUM_PUS: {args.num_pus}\n" in old and f"MODE: {args.mode}\n" in old
                    and f"INPUT_SHA1: {digest}\n" in old
                    and "[DONE]" in old and "RC: -9\n" not in old)
            if same:
                continue                   # resume: same settings, finished, not timed out
        try:
            with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
                text, secs, rc = run_one(mlir, args.num_pus, arch_path, knobs_path,
                                         Path(td), args.timeout, args.mode)
        except Exception as e:             # recorded per layer, never ends the shard
            text, secs, rc = f"[RUNNER ERROR] {type(e).__name__}: {e}\n", 0.0, -1
        log.parent.mkdir(parents=True, exist_ok=True)
        tmp = log.with_suffix(".log.tmp")
        tmp.write_text(f"MODEL: {model}\nLAYER: {mlir.name}\nLEVEL: {args.level}\n"
                       f"NUM_PUS: {args.num_pus}\nMODE: {args.mode}\nINPUT_SHA1: {digest}\nRC: {rc}\nSECONDS: {secs:.2f}\n"
                       + text + "\n[DONE]\n")
        os.replace(tmp, log)
        print(f"{model} {mlir.name} rc={rc} {secs:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
