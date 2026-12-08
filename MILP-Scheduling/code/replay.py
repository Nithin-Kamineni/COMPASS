"""Functional replay of a schedule as row commands (P8b, D-3c).

Turns an execution sequence into the row-command program a subarray would run,
with exactly R intermediate rows, executes it bit by bit on random operands
(one operand pair per column), and compares the output rows with integer
addition. A pass shows that the schedule computes the adder correctly inside
R rows; an allocation failure shows R rows are not enough.

Rows of one subarray:
  input rows    one per primary input (the operands; never freed)
  R inter rows  the intermediate rows the scheduler minimizes
  output rows   one per primary output (results are copied out when computed)
  SIM-DRAM only, reserved compute rows as in Ambit/SIMDRAM (not data rows):
                T0, T1, T2 (triple-row activation), DCC0 / DCC0n (dual-contact
                cell: a value written to DCC0 is read negated from DCC0n),
                C0 / C1 (constant rows, all zeros / all ones)

Commands:
  SIM-DRAM  AAP src dst     row copy (activate-activate-precharge, RowClone)
            AP T0 T1 T2     triple-row activation: all three rows := MAJ
            MAJ3 g(a,b,c) = AAP a T0; AAP b T1; AAP c T2; AP; AAP T0 row(g)
            NOT  g(a)     = AAP a DCC0; AAP DCC0n row(g)
  MAGIC     INIT r          set row r to 1 (MAGIC output initialisation)
            NOR a.. r       r := r AND NOT(a OR ..)  (MAGIC NOR / NOT in place)
  both      COPY src dst    copy a computed output into its output row

Allocation follows the memory model of checker.py exactly: a gate's result takes
a free intermediate row while its operands are still held; an operand row is
freed after its last reader is computed; a gate nobody reads (a sink output) is
freed right after it is copied out.
"""
from __future__ import annotations

import random

from netlist import Netlist, topo_order_of

LANES = 4096


class AllocationError(RuntimeError):
    pass


def adder_roles(net: Netlist, bits: int):
    """Input/output bit roles of our adder netlists (checked by `simulate` in tests):
    MAJ: inputs a0..a{b-1}, b0..b{b-1};  NOR: cin, a0.., b0..;  outputs s0..s{b-1}, cout."""
    ins = [("a", i) for i in range(bits)] + [("b", i) for i in range(bits)]
    if len(net.inputs) == 2 * bits + 1:
        ins = [("c", 0)] + ins
    if len(net.inputs) != len(ins) or len(net.outputs) != bits + 1:
        raise ValueError(f"{net.name} is not a {bits}-bit adder of the expected shape")
    return ins, list(net.outputs)


def _random_operands(net: Netlist, bits: int, seed: int, lanes: int):
    rnd = random.Random(seed)
    A = [rnd.getrandbits(bits) for _ in range(lanes)]
    Bv = [rnd.getrandbits(bits) for _ in range(lanes)]
    C = [rnd.getrandbits(1) for _ in range(lanes)]
    roles, _ = adder_roles(net, bits)
    rows = {}
    for node, (k, i) in zip(net.inputs, roles):
        src = {"a": A, "b": Bv, "c": C}[k]
        x = 0
        for l in range(lanes):
            if (src[l] >> i) & 1 if k != "c" else src[l]:
                x |= 1 << l
        rows[node] = x
    expect = [A[l] + Bv[l] + (C[l] if len(net.inputs) == 2 * bits + 1 else 0) for l in range(lanes)]
    return rows, expect


def _gate(op, vals, mask):
    if op == "MAJ3":
        a, b, c = vals
        return (a & b) | (a & c) | (b & c)
    if op == "NOT":
        return ~vals[0] & mask
    o = 0
    for x in vals:
        o |= x
    return ~o & mask


def simulate(net: Netlist, input_rows: dict, lanes: int = LANES) -> dict:
    """Direct gate-level evaluation (reference for the replay)."""
    mask = (1 << lanes) - 1
    v = dict(input_rows)
    for g in topo_order_of(net.gates, net.preds):
        op, ops = net.gates[g]
        vals = [(0 if o == "constant0" else mask) if isinstance(o, str) else v[o] for o in ops]
        v[g] = _gate(op, vals, mask)
    return v


def program(net: Netlist, sequence, R: int) -> list[tuple]:
    """Row-command program for `sequence` with R intermediate rows.
    Raises AllocationError if R rows are not enough."""
    gates = net.gates
    seq = [g for g in sequence if g in gates]
    readers = {n: len(net.succs[n]) for n in net.succs}
    free = [f"I{r}" for r in reversed(range(R))]
    row = {i: f"IN{i}" for i in net.inputs}
    outs = set(net.outputs)
    cmds: list[tuple] = []
    for v in seq:
        op, ops = gates[v]
        if not free:
            raise AllocationError(f"no free intermediate row for gate {v} (R={R})")
        r = free.pop()
        src = [("C0" if o == "constant0" else "C1") if isinstance(o, str) else row[o] for o in ops]
        if net.logic == "MAJ":
            if op == "MAJ3":
                cmds += [("AAP", src[0], "T0"), ("AAP", src[1], "T1"), ("AAP", src[2], "T2"),
                         ("AP", "T0", "T1", "T2"), ("AAP", "T0", r)]
            elif op == "NOT":
                cmds += [("AAP", src[0], "DCC0"), ("AAP", "DCC0n", r)]
            else:
                raise ValueError(op)
        else:
            if op == "NOT" or op.startswith("NOR"):
                if any(s in ("C0", "C1") for s in src):
                    raise ValueError("constants in MAGIC netlist")
                cmds += [("INIT", r), ("NOR", *src, r)]
            else:
                raise ValueError(op)
        row[v] = r
        if v in outs:
            cmds.append(("COPY", r, f"OUT{v}"))
        for p in net.preds[v]:
            if p in gates:
                readers[p] -= 1
                if readers[p] == 0:
                    free.append(row[p])
        if readers[v] == 0:
            free.append(r)
    return cmds


def execute(net: Netlist, cmds, input_rows: dict, lanes: int = LANES) -> dict:
    mask = (1 << lanes) - 1
    rows = {f"IN{i}": x for i, x in input_rows.items()}
    rows["C0"], rows["C1"] = 0, mask
    for c in cmds:
        k = c[0]
        if k == "AAP":
            _, s, d = c
            if d == "DCC0":
                rows["DCC0"] = rows[s]
                rows["DCC0n"] = ~rows[s] & mask
            else:
                rows[d] = rows[s]
        elif k == "AP":
            m = _gate("MAJ3", [rows["T0"], rows["T1"], rows["T2"]], mask)
            rows["T0"] = rows["T1"] = rows["T2"] = m
        elif k == "INIT":
            rows[c[1]] = mask
        elif k == "NOR":
            *srcs, d = c[1:]
            o = 0
            for s in srcs:
                o |= rows[s]
            rows[d] = rows[d] & ~o & mask
        elif k == "COPY":
            rows[c[2]] = rows[c[1]]
        else:
            raise ValueError(k)
    return rows


def replay_adder(net: Netlist, sequence, R: int, bits: int, seed: int = 0, lanes: int = LANES) -> dict:
    """Program + execute + compare with A + B (+ cin). Returns a result dict."""
    try:
        cmds = program(net, sequence, R)
    except AllocationError as e:
        return {"ok": False, "R": R, "error": str(e)}
    ins, expect = _random_operands(net, bits, seed, lanes)
    rows = execute(net, cmds, ins, lanes)
    ref = simulate(net, ins, lanes)
    _, outs = adder_roles(net, bits)
    bad_ref = sum(1 for o in outs if rows.get(f"OUT{o}") != ref[o])
    wrong = 0
    for l in range(lanes):
        got = sum(((rows[f"OUT{o}"] >> l) & 1) << j for j, o in enumerate(outs))
        if got != expect[l]:
            wrong += 1
    counts: dict = {}
    for c in cmds:
        counts[c[0]] = counts.get(c[0], 0) + 1
    return {"ok": wrong == 0 and bad_ref == 0, "R": R, "lanes": lanes, "seed": seed,
            "wrong_lanes": wrong, "outputs_differing_from_netlist": bad_ref,
            "commands": len(cmds), "command_counts": counts}
