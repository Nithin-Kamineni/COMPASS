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
from typing import Dict, List, Optional, Tuple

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


_DW = re.compile(
    r"linalg\.depthwise_conv_2d_nchw_chw \{(?P<attrs>[^}]*)\} ins\(%\w+, %\w+ : "
    r"tensor<(?P<n>\d+)x(?P<c>\d+)x(?P<h>\d+)x(?P<w>\d+)xf32>, tensor<(?P<k>\d+)x(?P<r>\d+)x(?P<s>\d+)xf32>\) "
    r"outs\(%\w+ : tensor<(?P<on>\d+)x(?P<ok>\d+)x(?P<p>\d+)x(?P<q>\d+)xf32>\)")


def depthwise_surrogate(mlir_text: str) -> Optional[str]:
    """OptiPIM reads conv_2d_nchw_fchw, matmul and batch_matmul only. A depthwise convolution
    (C channels, filter C x R x S) has the loop nest of a convolution with K = C output channels
    and ONE input channel: problem [N, C, P, Q, 1, R, S], the same bounds as our depthwise layer
    and the same MACs and weights. Only the input differs (each output channel reads its own input
    channel instead of a shared one), so OptiPIM's input count is approximate; our cost model
    scores the mapping with the true depthwise inputs. Returns the surrogate module, or None
    when the layer is not depthwise. (Session C, 2026-12-08, so OptiPIM/ASIC cover MobileNet-V2
    and EfficientNet-B0.)"""
    m = _DW.search(mlir_text)
    if m is None:
        return None
    g = {k: int(v) for k, v in m.groupdict().items() if k != "attrs"}
    attrs = m.group("attrs")
    inp = f"tensor<{g['n']}x1x{g['h']}x{g['w']}xf32>"
    fil = f"tensor<{g['k']}x1x{g['r']}x{g['s']}xf32>"
    out = f"tensor<{g['on']}x{g['ok']}x{g['p']}x{g['q']}xf32>"
    return (
        'module attributes {torch.debug_module_name = "Conv2d"} {\n'
        f"  func.func @forward(%arg0: {inp}) -> {out} {{\n"
        f"    %cst = arith.constant dense<1.000000e+00> : {fil}\n"
        "    %cst_0 = arith.constant 0.000000e+00 : f32\n"
        f"    %0 = tensor.empty() : {out}\n"
        f"    %1 = linalg.fill ins(%cst_0 : f32) outs(%0 : {out}) -> {out}\n"
        f"    %2 = linalg.conv_2d_nchw_fchw {{{attrs}, global_layer_idx = 0 : i32, layer_group = 0 : i32, "
        f"type_layer_idx = 0 : i32}} ins(%arg0, %cst : {inp}, {fil}) outs(%1 : {out}) -> {out}\n"
        f"    return %2 : {out}\n"
        "  }\n}\n")


# OptiPIM's own ASIC baseline (paper Sec. 6.4.3): COSA's ILP without the
# layout costs = its COSA counting method + COSA objective switches.
MODE_FLAGS = {
    "optipim": ["--number-counting-method", "0", "--obj-method", "0"],
    "asic":    ["--number-counting-method", "1", "--obj-method", "1"],
}


# Fallback ladder (session C, 2026-12-08, --fallback): OptiPIM's ILP linearizes a non-linear
# problem and gives up ("Skipping this run", IIS written) when its constraints get tight, and
# which settings it solves is erratic (ASIC, AlexNet conv0: storage 1 solves at 256 PUs but not at
# 1024; storage 0 at 4096 but not at 256). For a layer with no solution the runner tries these
# (storage method, PU multiplier) settings in order and keeps the first one solved. Our cost model
# scores whatever mapping comes back (bank -> subarray conversion, our capacity check), so the
# settings only change what OptiPIM searches, not how it is scored. Recorded in the log.
FALLBACK = [(2, 1), (1, 1), (0, 1), (2, 4), (1, 4), (0, 4), (2, 16), (1, 16), (0, 16)]


def run_one(mlir: Path, num_pus: int, arch_path: Path, knobs_path: Path,
            workdir: Path, timeout_s: int, mode: str = "optipim",
            storage: int = 2) -> Tuple[str, float, int]:
    """Run pim-opt on one layer; returns (stdout+stderr, seconds, returncode)."""
    workdir.mkdir(parents=True, exist_ok=True)
    layer_in = workdir / mlir.name
    text = mlir.read_text()
    layer_in.write_text(set_num_pus(depthwise_surrogate(text) or text, num_pus))
    (workdir / "Result").mkdir(exist_ok=True)
    # Gurobi reads gurobi.env from the working directory: match its thread count
    # to the CPUs Slurm gave us (OptiPIM's own TimeLimit 400 s is left unchanged).
    threads = os.environ.get("SLURM_CPUS_PER_TASK")
    if threads:
        (workdir / "gurobi.env").write_text(f"Threads {threads}\n")
    cmd = [str(OPTIPIM_DIR / "build" / "bin" / "pim-opt"), "--data-layout-pass",
           "--trace-output-path", str(workdir / "Result" / "trace.txt"),
           "--trans-coeff-method", "4", "--target-device-type", "0",
           *MODE_FLAGS[mode], "--storage-method", str(storage),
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
    ap.add_argument("--fallback", action="store_true",
                    help="layers without a solution: try the FALLBACK ladder (storage, PUs)")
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
        surrogate = depthwise_surrogate(mlir.read_text()) is not None
        digest = hashlib.sha1(mlir.read_bytes() + json.dumps(arch, sort_keys=True).encode()
                              + (b"depthwise-surrogate-v1" if surrogate else b"")).hexdigest()
        if log.exists():
            old = log.read_text()
            same = (f"MODE: {args.mode}\n" in old and f"INPUT_SHA1: {digest}\n" in old
                    and "[DONE]" in old and "RC: -9\n" not in old
                    and (f"NUM_PUS: {args.num_pus}\n" in old or "\nFALLBACK:" in old))
            solved = "[OPTIMIZED OPERATOR RESULTS]" in old
            if same and (solved or not args.fallback):
                continue                   # resume: same settings, finished, not timed out
        ladder = FALLBACK if args.fallback else [(2, 1)]
        tried = []
        pus = args.num_pus
        for storage, mult in ladder:
            pus = args.num_pus * mult
            try:
                with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as td:
                    text, secs, rc = run_one(mlir, pus, arch_path, knobs_path,
                                             Path(td), args.timeout, args.mode, storage)
            except Exception as e:         # recorded per layer, never ends the shard
                text, secs, rc = f"[RUNNER ERROR] {type(e).__name__}: {e}\n", 0.0, -1
            tried.append(f"storage={storage} pus={pus} solved={'[OPTIMIZED OPERATOR RESULTS]' in text}")
            if "[OPTIMIZED OPERATOR RESULTS]" in text:
                break
        log.parent.mkdir(parents=True, exist_ok=True)
        tmp = log.with_suffix(".log.tmp")
        tmp.write_text(f"MODEL: {model}\nLAYER: {mlir.name}\nLEVEL: {args.level}\n"
                       + (f"FALLBACK: {'; '.join(tried)}\n" if args.fallback and len(tried) > 1 else "")
                       + f"NUM_PUS: {pus}\nMODE: {args.mode}\nINPUT_SHA1: {digest}\nRC: {rc}\nSECONDS: {secs:.2f}\n"
                       + ("SURROGATE: depthwise as conv_2d_nchw_fchw with one input channel\n" if surrogate else "")
                       + text + "\n[DONE]\n")
        os.replace(tmp, log)
        print(f"{model} {mlir.name} rc={rc} {secs:.1f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
