"""P6d-2: the MAPSIM converter keeps each netlist's function (random simulation),
and the equivalence check really catches a wrong conversion (mutation tests)."""
from __future__ import annotations

import glob
import os
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import to_mapsim_verilog as tm  # noqa: E402

NETLISTS = sorted(glob.glob(os.path.join(ROOT, "data", "MAGIC-NOR", "*.txt"))
                  + glob.glob(os.path.join(ROOT, "data", "MAJORITY-NOT", "*.txt")))


def test_found_all_netlists():
    assert len(NETLISTS) == 66


@pytest.mark.parametrize("path", NETLISTS, ids=os.path.basename)
def test_converted_netlist_is_equivalent(path):
    nl = tm.parse_netlist(path)
    tm.check_equivalence(nl, tm.to_verilog(nl), bits=1024, seed=1)


def _tiny(tmp_path, body):
    p = tmp_path / "t.txt"
    p.write_text(body)
    return tm.parse_netlist(str(p))


def test_full_adder_truth_table(tmp_path):
    # MAJ-NOT full adder: cout = MAJ(a,b,c); s = MAJ(~cout, c, MAJ(a,b,~c))
    nl = _tiny(tmp_path, "Inputs 1 2 3\nOutputs 4 7\nMAJ3 1 2 3 4\nNOT 4 5\nNOT 3 8\n"
                         "MAJ3 1 2 8 6\nMAJ3 5 3 6 7\n")
    v = tm.to_verilog(nl)
    # exhaustive: 8 patterns, bit k of each input = bit of pattern k
    a, b, c = 0b11110000, 0b11001100, 0b10101010
    outs, val = tm.simulate_verilog(v, {"n1": a, "n2": b, "n3": c}, 0xFF)
    assert val[outs[0]] == (a & b) | (a & c) | (b & c)
    assert val[outs[1]] == a ^ b ^ c


def test_nor3_and_constants(tmp_path):
    nl = _tiny(tmp_path, "Inputs 1 2 3\nOutputs 4 5 6\nNOR3 1 2 3 4\n"
                         "MAJ3 1 2 constant0 5\nMAJ3 1 constant1 3 6\n")
    v = tm.to_verilog(nl)
    assert "assign n5 = n1 & n2 ;" in v and "assign n6 = n1 | n3 ;" in v
    tm.check_equivalence(nl, v)


@pytest.mark.parametrize("old,new", [
    (" & ~", " & "),                      # drop one complement in the first NOR
    (" & ", " | "),                       # AND -> OR in the first gate
])
def test_check_catches_a_broken_conversion(old, new):
    nl = tm.parse_netlist(os.path.join(ROOT, "data", "MAGIC-NOR", "adder_4bit.txt"))
    v = tm.to_verilog(nl)
    i = v.index(old, v.index("assign"))
    with pytest.raises(AssertionError):
        tm.check_equivalence(nl, v[:i] + new + v[i + len(old):])


def test_check_catches_swapped_majority_constant():
    nl = tm.parse_netlist(os.path.join(ROOT, "data", "MAJORITY-NOT", "add4_MAJ-NOT.txt"))
    v = tm.to_verilog(nl)
    i = v.index(" & ", v.index("assign"))
    with pytest.raises(AssertionError):
        tm.check_equivalence(nl, v[:i] + " | " + v[i + 3:])


def test_undefined_operand_is_refused(tmp_path):
    with pytest.raises(ValueError):
        _tiny(tmp_path, "Inputs 1 2\nOutputs 4\nNOR 1 3 4\n")


def test_out_of_order_gates_are_sorted(tmp_path):
    nl = _tiny(tmp_path, "Inputs 1 2\nOutputs 4\nNOR 3 1 4\nNOT 2 3\n")
    assert [g[2] for g in nl.gates] == ["3", "4"]
    tm.check_equivalence(nl, tm.to_verilog(nl))
