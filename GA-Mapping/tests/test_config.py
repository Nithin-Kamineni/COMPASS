"""P3b A2-5: one place for the knobs; runners declare no defaults; results record them."""
from __future__ import annotations

import json
import os
import re
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from Genetic_Algorithm import config as cfg  # noqa: E402
from Genetic_Algorithm import cost_model as cm  # noqa: E402

RUNNERS = ["tools/fit_report.py", "bench/ga_bench.py", "Genetic_Algorithm/cli.py", "tools/passes_estimate.py"]


def test_runners_hold_no_hardware_or_knob_literals():
    pat = re.compile(r"(?<![\w.])(240|1024|4096|BUDGET_STEPS|ROW_BUDGET|FRAMEWORK_ROW_BASE|data_width=16)(?![\w.])")
    for r in RUNNERS:
        code = [ln for ln in open(os.path.join(ROOT, r)).read().splitlines()
                if not ln.strip().startswith("#") and not ln.startswith("LEGACY_ROWS = ")]
        hits = [ln for ln in code if pat.search(ln.split("#")[0])]
        assert not hits, (r, hits)


def test_capacity_to_pes_per_bank():
    assert cfg.pes_per_bank_for(8) == 4096 and cfg.pes_per_bank_for(2) == 1024
    assert cfg.pes_per_bank_for(16) == 8192 and cfg.pes_per_bank_for(4) == 2048
    with pytest.raises(ValueError):
        cfg.pes_per_bank_for(3.3)
    hw = cm.load_hardware(cfg.ARCH, "majority")
    h2 = cfg.hw_for_capacity(hw, 2)
    assert h2.max_pe == 8 * 32 * 1024 and h2.concurrent_pes_per_bank == 32
    hm = cfg.hw_for_capacity(cm.load_hardware(cfg.ARCH, "magic"), 2)
    assert hm.concurrent_pes_per_bank == 1024


def test_row_budget_matches_old_cli_table():
    exp = cfg.load_experiment()
    old_magic = {"ESO": 16, "SIMPLEX": 24, "CONE": 58, "STAR": 70, "LOGIC": 58}
    old_maj = {"ESO": 16, "SIMPLEX": 92, "CONE": 26, "STAR": 72, "LOGIC": 192}
    for fw, off in old_magic.items():
        assert cfg.row_budget(exp, "magic", fw) == 256 - off
    for fw, off in old_maj.items():
        assert cfg.row_budget(exp, "majority", fw) == 256 - off
    assert cfg.row_budget(exp, "majority") == 240


def test_overrides_and_provenance_round_trip(tmp_path):
    exp = cfg.load_experiment(overrides={"max_T": 8, "passes": False, "t_mode": None})
    assert exp["max_T"] == 8 and exp["passes"] is False and exp["t_mode"] == "searched"
    with pytest.raises(KeyError):
        cfg.load_experiment(overrides={"nonsense": 1})
    hw = cm.load_hardware(cfg.ARCH, "magic")
    pv = cfg.provenance(exp, hw)
    f = tmp_path / "r.json"
    f.write_text(json.dumps(pv))
    back = json.loads(f.read_text())
    assert back["experiment"] == {k: exp[k] for k in cfg.KNOBS}
    assert back["hw"]["array_write_bw_per_bank"] == hw.array_write_bw_per_bank
    assert len(back["sha256"]["dram.json"]) == 64 and back["git"]
    raw = json.load(open(cfg.EXPERIMENT))
    assert {k: raw[k] for k in cfg.KNOBS} == {k: cfg.load_experiment()[k] for k in cfg.KNOBS}


def test_array_write_rates_from_dram_json():
    assert cm.load_hardware(cfg.ARCH, "majority").array_write_bw_per_bank == pytest.approx(8192 / 176)
    assert cm.load_hardware(cfg.ARCH, "magic").array_write_bw_per_bank == pytest.approx(460.8)
