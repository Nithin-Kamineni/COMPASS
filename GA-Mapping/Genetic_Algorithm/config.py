"""One place for the experiment knobs (P3b, plan page section 10).

``data_config/experiment.json`` holds every knob an ablation changes; ``data_config/dram.json``
holds the hardware and energy values. Runners call ``load_experiment`` (optionally with
overrides from their command line) and never declare their own defaults. ``provenance`` gives
the block every result file records.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import subprocess
from dataclasses import asdict, replace
from typing import Any, Dict, Optional

from . import cost_model as cm

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EXPERIMENT = os.path.join(ROOT, "data_config", "experiment.json")
ARCH = os.path.join(ROOT, "data_config", "dram.json")

KNOBS = ("capacity_GiB", "passes", "max_T", "t_mode", "allocator_objective", "energy_tolerance",
         "latency_limit_ns",
         "scheduler", "reserved_rows", "budget_steps", "reload_mode",
         "weight_load_banks", "input_copy_time")   # C5 knobs: read by cost_model.load_hardware; listed so provenance records them
OBJECTIVES = ("energy_then_latency", "latency_then_energy", "edp", "energy_under_latency")


def load_experiment(path: Optional[str] = None, overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Resolved knobs: the file's values with ``overrides`` (None values are ignored) applied."""
    path = path or EXPERIMENT
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)
    missing = [k for k in KNOBS if k not in raw]
    if missing:
        raise KeyError(f"{path}: missing knobs {missing}")
    exp = {k: copy.deepcopy(raw[k]) for k in KNOBS}
    for k, v in (overrides or {}).items():
        if k not in KNOBS:
            raise KeyError(f"unknown knob {k!r}")
        if v is not None:
            exp[k] = v
    if isinstance(exp["capacity_GiB"], (int, float)):
        exp["capacity_GiB"] = [exp["capacity_GiB"]]
    if exp["t_mode"] not in ("searched", "fixed"):
        raise ValueError(f"t_mode {exp['t_mode']!r}")
    if exp["allocator_objective"] not in OBJECTIVES:
        raise ValueError(f"allocator_objective {exp['allocator_objective']!r}")
    if exp["allocator_objective"] == "energy_under_latency" and exp["latency_limit_ns"] is None:
        raise ValueError("energy_under_latency needs latency_limit_ns")
    if not 0 <= float(exp["energy_tolerance"]) < 1:
        raise ValueError("energy_tolerance must be in [0, 1)")
    if exp["max_T"] is not None and int(exp["max_T"]) < 1:
        raise ValueError("max_T must be >= 1 or null")
    if exp["reload_mode"] not in ("pipelined", "sequential"):
        raise ValueError(f"reload_mode {exp['reload_mode']!r}")
    exp["_path"] = os.path.abspath(path)
    return exp


def max_T(exp: Dict[str, Any]) -> Optional[int]:
    return None if exp["max_T"] is None else int(exp["max_T"])


def dram(arch_path: Optional[str] = None) -> Dict[str, Any]:
    with open(arch_path or ARCH, "r", encoding="utf-8") as f:
        return json.load(f)


def row_budget(exp: Dict[str, Any], substrate: str, scheduler: Optional[str] = None,
               arch_path: Optional[str] = None) -> int:
    """Usable rows per PE = numRowPhysical (dram.json) - rows the scheduler reserves."""
    sub = "majority" if substrate.lower() in ("majority", "maj", "simdram", "sim-dram") else substrate.lower()
    return int(dram(arch_path)["numRowPhysical"]) - int(exp["reserved_rows"][sub][scheduler or exp["scheduler"]])


def pes_per_bank_for(gib: float, arch_path: Optional[str] = None) -> int:
    d = dram(arch_path)
    g = d["geometry"]
    bits = float(gib) * (1 << 33)
    per = g["numChannels"] * g["banksPerChannel"] * d["numRowPhysical"] * g["numCol"]
    n = bits / per
    if n != int(n) or n < 1:
        raise ValueError(f"{gib} GiB is not a whole number of {d['numRowPhysical']}x{g['numCol']} PEs per bank")
    return int(n)


def hw_for_capacity(hw: cm.Hardware, gib: float, arch_path: Optional[str] = None) -> cm.Hardware:
    """The same chip with ``gib`` GiB: fewer (or more) PEs per bank; the concurrency per bank
    cannot exceed the PEs a bank has (as for the 2 GiB variant in D2)."""
    ppb = pes_per_bank_for(gib, arch_path)
    d = dram(arch_path)
    declared = int(d["substrates"][hw.substrate]["concurrentPEsPerBank"])
    return replace(hw, pes_per_bank=ppb, concurrent_pes_per_bank=min(declared, ppb))


def _sha(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def git_hash() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True).stdout.strip()
    except OSError:
        return ""


def provenance(exp: Dict[str, Any], hw: Optional[cm.Hardware] = None,
               arch_path: Optional[str] = None) -> Dict[str, Any]:
    """What every result file records: resolved knobs, resolved hardware, file hashes, git."""
    arch_path = arch_path or ARCH
    return {
        "experiment": {k: exp[k] for k in KNOBS},
        "hw": asdict(hw) if hw is not None else None,
        "sha256": {"experiment.json": _sha(exp["_path"]), "dram.json": _sha(arch_path)},
        "git": git_hash(),
    }
