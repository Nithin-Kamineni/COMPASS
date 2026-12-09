"""Ramulator config for our chip (session C5, task C5-1, decision DC5-2).

Every value comes from data_config/dram.json (geometry, I/O, compute) or from a cited timing in
data_config/dram.sources.md (section 1 S12, section 10 W1-W6, section 12 for the C5 additions).
OptiPIM's HBM3_2Gbps preset (S14: tRC 19 < tRAS + tRP) is not used; no timing preset is used at all.

One channel is simulated (channel 0); the PimWeave code generator places the layer's PEs over
`chip_channels` channels and simulates channel 0, which every other channel mirrors (lockstep, D19).

    python3 tools/ramulator/make_config.py --gib 8 --out cfg8.yaml   # also writes cfg8.yaml.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DRAM_JSON = os.path.join(ROOT, "data_config", "dram.json")
EXP_JSON = os.path.join(ROOT, "data_config", "experiment.json")

# Cited timings (ns unless a unit is given). Key -> (value, source in dram.sources.md)
TIMING_NS = {
    "tCL":   (16.0, "S12 [OCONNOR17] Table 2"),
    "tRCDRD": (16.0, "S12/W3 [OCONNOR17] Table 2 (tRCD)"),
    "tRCDWR": (16.0, "S12/W3 [OCONNOR17] Table 2 (tRCD)"),
    "tRP":   (16.0, "S12/W3 [OCONNOR17] Table 2"),
    "tRAS":  (29.0, "S12 [OCONNOR17] Table 2"),
    "tRC":   (45.0, "S12 [OCONNOR17] Table 2"),
    "tWR":   (16.0, "W3 [OCONNOR17] Table 2"),
    "tCCDL": (4.0, "W2 [OCONNOR17] Table 2 / Sec. 2.3"),
    "tRRDS": (2.0, "W6 [OCONNOR17] Table 2 (tRRD)"),
    "tRRDL": (2.0, "W6 [OCONNOR17] Table 2 (one tRRD for both)"),
    "tWTRS": (3.0, "C5-T2 [OCONNOR17] Table 2 (tWTRs)"),
    "tWTRL": (8.0, "C5-T2 [OCONNOR17] Table 2 (tWTRl)"),
    "tRTPS": (3.0, "C5-T3 [CHATTERJEE17] Table II (tRTPs)"),
    "tRTPL": (4.0, "C5-T3 [CHATTERJEE17] Table II (tRTPl)"),
    "tFAW":  (12.0, "W6 [OCONNOR17] Table 2"),
    "tREFI": (3900.0, "C5-T4 [OLGUN24] Sec. II (JESD235D)"),
}
TIMING_CYCLES = {
    "nCCDS": (2, "C5-T1 [HBM-PIM] Sec. III-B: tCCD_S = 2 tCK (= one BL4 burst; [OCONNOR17] Table 2's 2 ns is 2 tCK of its 1 GHz HBM2 clock)"),
    "nBL":  (2, "W1 [MICRON-HBM2E] p.4: a BL4 burst lasts two clock cycles"),
    "nCWL": (2, "W3 [OCONNOR17] Table 2: tWL = 2 clks"),
}
FAW_WINDOW = (8, "W6 [OCONNOR17] Table 2: 8 activates in tFAW")
# Required by the spec's parameter list but never used by a command we issue (recorded, not cited):
UNUSED = {"nRTW": 0, "nRFCSB": 0, "nRREFD": 0, "nREFISB": 0}
RATE_MTPS = (3200, "S16 [MICRON-HBM2E] Table 1: 3.2 Gb/s per pin -> tCK 0.625 ns")
ROW_PER_SUBARRAY = (512, "G6 [OCONNOR17] Sec. 2.2: 512-row subarrays")
COLS, DQ = 32, 256          # W1: 32 column WRITEs of 256 bits per 1 KB row (G4)
PCH, BG, BA = 2, 4, 4       # G3: 32 banks per channel = 2 pseudo-channels x 16 banks (4 groups x 4)
ADD_AAPS_FORMULA = "8n+1 (SIMDRAM Table 5, D1); n = dataWidth"


# C5-4b non-idealities. "on" = the device's published values (the check's default); each can be
# switched off alone for the per-mechanism gap table. Refresh is not among them: tRFC is not citable
# (section 12 C5-T5), so it stays off everywhere.
MECHANISMS = {
    "backpressure": "finite controller queue: Ramulator's 32-entry request buffer (off: 1024, never full)",
    "bus": "channel-bus turnaround and column spacing: RD<->WR turnaround, tWTR, tCCD_S/L (off: 0 / one burst)",
    "activation": "activation limits tRRD, tFAW (off: 0)",
    "address_map": "host data placed by Ramulator's address mapping (knob ramulator.host_map) (off: every burst a row hit, banks in turn)",
}
# Not a non-ideality switch but a design alternative, reported once (C5-4b sensitivity): with
# compute_mode "per_bank" every bank gets its own AAP commands, serialised by the channel's single
# command bus; the default "all_bank" (HBM-PIM all-bank mode) issues each AAP once per channel.
COMPUTE_MODE = ("all_bank", "[HBM-PIM] Lee et al. ISCA'21 Sec. III-B: all-bank mode, one command to all banks")
QUEUE_ON, QUEUE_OFF = 32, 1024


HOST_MAPS = {"RoBaRaCoCh": "Ramulator 2 mapper RoBaRaCoCh: consecutive bursts in different banks (interleaving)",
             "ChRaBaRoCo": "Ramulator 2 mapper ChRaBaRoCo (its default): a bank's rows fill one after another"}


def build(gib: int, refresh: bool, inst_budget: int, counter_path: str, off=(), trfc_ns=None,
          compute_mode: str = COMPUTE_MODE[0], host_map=None) -> dict:
    d = json.load(open(DRAM_JSON))
    geo, io = d["geometry"], d["io"]
    maj = d["substrates"]["majority"]
    n = int(d["dataWidth"])
    nch, bpc, ncol, nrow = geo["numChannels"], geo["banksPerChannel"], geo["numCol"], d["numRowPhysical"]
    assert PCH * BG * BA == bpc, "bank organisation must match dram.json banksPerChannel"
    assert COLS * DQ == 8192 and DQ == ncol, "one 256-bit column = one 256-column PE (D19)"
    assert COLS == maj["concurrentPEsPerBank"], "PEs per row = SIM-DRAM concurrency per bank (A-3)"
    bits = gib * 2 ** 33
    ppb = bits // (nch * bpc * nrow * ncol)
    rows_per_bank = ppb * nrow // COLS          # 1 KB rows per bank
    sub = rows_per_bank // ROW_PER_SUBARRAY[0]
    density_mb = PCH * BG * BA * sub * ROW_PER_SUBARRAY[0] * COLS * DQ >> 20
    assert density_mb * nch == gib * 8192, "channel density x channels = capacity"
    add_aaps = 8 * n + 1
    assert abs(add_aaps * 49.0 - maj["L_add_ns"]) < 1e-6, "L_add = (8n+1) AAPs x 49 ns (dram.json)"
    mul_aaps = int(d["mulAsAdds"]) * add_aaps
    tck_ns = 2000.0 / RATE_MTPS[0]
    timing = {"rate": RATE_MTPS[0], "faw_window": FAW_WINDOW[0], "bank_ccd": True}
    timing.update({k: v for k, (v, _) in TIMING_NS.items()})
    timing.update({k: v for k, (v, _) in TIMING_CYCLES.items()})
    timing.update(UNUSED)
    if host_map is None:
        host_map = json.load(open(EXP_JSON))["ramulator"]["host_map"]
    assert host_map in HOST_MAPS, host_map
    off = set(off)
    assert off <= set(MECHANISMS), off
    burst_ns = TIMING_CYCLES["nBL"][0] * tck_ns
    if "bus" in off:
        timing.update(bus_turnaround=False, tWTRS=0.0, tWTRL=0.0, tCCDL=burst_ns)
    if "activation" in off:
        timing.update(tRRDS=0.0, tRRDL=0.0, tFAW=0.0)
    if refresh:
        if trfc_ns is None:
            trfc_ns = float(json.load(open(EXP_JSON))["ramulator"]["refresh_tRFC_ns"])
        timing["tRFC"] = float(trfc_ns)     # explicit, not HBM3_PIM's density table (160 ns at 2 Gb/channel)
    # tRFC has no citable value (JESD235 Table 68 not readable): refresh runs only if asked
    cfg = {
        "Frontend": {"impl": "PimTrace", "clock_ratio": 8, "path": "UNSET",
                     "PimCodeGen": {"impl": "PimWeave", "phase": "steps", "weight_load": False,
                                    "chip_channels": nch, "lanes_per_pe": ncol,
                                    "mul_aaps": mul_aaps, "add_aaps": add_aaps,
                                    "inst_budget": inst_budget,
                                    "host_map": "interleave" if "address_map" in off else host_map,
                                    "compute_mode": compute_mode}},
        "MemorySystem": {
            "impl": "PimDRAM", "clock_ratio": 3,
            "DRAM": {"impl": "HBM3_PIM",
                     "org": {"channel": 1, "pseudochannel": PCH, "bankgroup": BG, "bank": BA,
                             "subarray": sub, "row": ROW_PER_SUBARRAY[0], "column": COLS, "dq": DQ,
                             "density": density_mb, "pe_bits": n, "pe_per_bankgroup": 2, "reg_per_pe": 1},
                     "timing": timing},
            "Controller": {"impl": "PIM", "bank_fifo": True,
                           "priority_buffer_size": QUEUE_OFF if "backpressure" in off else QUEUE_ON,
                           "Scheduler": {"impl": "FRFCFS"},
                           "RefreshManager": {"impl": "AllBank", "no_rank_refresh": bool(refresh)},
                           "plugins": [{"ControllerPlugin": {
                               "impl": "CommandCounter", "path": counter_path, "per_channel": True,
                               "commands_to_count": ["ACT", "PRE", "PREA", "SASEL", "RD", "WR", "BKRD",
                                                     "BKWR", "REFab"]}}]},
            "AddrMapper": {"impl": "ChRaBaRoCo"},
        },
    }
    meta = {
        "capacity_GiB": gib, "pes_per_bank": ppb, "rows_per_bank": rows_per_bank, "subarrays_per_bank": sub,
        "channels_chip": nch, "channels_simulated": 1, "banks_per_channel": bpc, "tCK_ns": tck_ns,
        "refresh": bool(refresh), "tRFC_ns": (float(trfc_ns) if refresh else None), "mechanisms_off": sorted(off), "compute_mode": compute_mode, "host_map": host_map, "add_aaps": add_aaps, "add_aaps_formula": ADD_AAPS_FORMULA,
        "mul_aaps": mul_aaps, "mul_aaps_formula": f"mulAsAdds ({d['mulAsAdds']}) x add_aaps",
        "E_aap_row_pJ": maj["E_add_pJ_per_lane"] / add_aaps * COLS * DQ,
        "E_aap_row_formula": "E_add_pJ_per_lane / add_aaps x 8192 lanes (a row command drives the whole 1 KB row, G7)",
        "E_data_pJ_per_bit": io["E_data_pJ_per_bit"], "E_local_pJ_per_bit": io["E_local_pJ_per_bit"],
        "burst_bits": DQ,
        "sources": {**{k: s for k, (_, s) in TIMING_NS.items()}, **{k: s for k, (_, s) in TIMING_CYCLES.items()},
                    "faw_window": FAW_WINDOW[1], "rate": RATE_MTPS[1], "row": ROW_PER_SUBARRAY[1],
                    "column/dq": "W1/G4", "banks": "G3", "unused": "nRTW, nRFCSB, nRREFD, nREFISB: no command we "
                    "issue uses them (no RD->WR turnaround constraint reads nRTW; no per-bank refresh)",
                    "tRFC": "NOT FOUND (JESD235 Table 68); refresh off unless --refresh"},
        "dram_json_sha256": hashlib.sha256(open(DRAM_JSON, "rb").read()).hexdigest(),
    }
    return {"config": cfg, "meta": meta}


def to_yaml(obj, ind=0) -> str:
    sp = "  " * ind
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                out.append(f"{sp}{k}:")
                out.append(to_yaml(v, ind + 1))
            else:
                out.append(f"{sp}{k}: {_scalar(v)}")
    elif isinstance(obj, list):
        for v in obj:
            if isinstance(v, dict):
                first = True
                body = to_yaml(v, ind + 1).splitlines()
                for line in body:
                    out.append((f"{sp}- " + line.lstrip()) if first else ("  " + line))
                    first = False
            else:
                out.append(f"{sp}- {_scalar(v)}")
    return "\n".join(out)


def _scalar(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list):
        return "[" + ", ".join(str(x) for x in v) + "]"
    return str(v)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gib", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--inst-budget", type=int, default=None)
    a = ap.parse_args(argv)
    exp = json.load(open(EXP_JSON)).get("ramulator", {})
    budget = a.inst_budget if a.inst_budget is not None else int(exp["inst_budget"])
    b = build(a.gib, a.refresh or bool(exp.get("refresh", False)), budget, a.out + ".cmds")
    tmp = a.out + ".tmp"
    with open(tmp, "w") as f:
        f.write(to_yaml(b["config"]) + "\n")
    os.replace(tmp, a.out)
    with open(a.out + ".json.tmp", "w") as f:
        json.dump(b["meta"], f, indent=1)
    os.replace(a.out + ".json.tmp", a.out + ".json")
    print(a.out)


if __name__ == "__main__":
    main()
