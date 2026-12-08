#!/usr/bin/env python3
"""Convert our scheduler netlists into the Verilog that MAPSIM reads (P6d-2).

Our netlist text (MILP-Scheduling/data/*):
    Inputs  2 3 4 ...
    Outputs 35 36 ...
    NOR  a b out          MAGIC NOR, any fan-in (NOR3 a b c out, ...)
    NOT  a out
    MAJ3 a b c out        SIM-DRAM majority; an operand may be constant0 / constant1

MAPSIM reads the netlist into a mockturtle XMG (AND/XOR/MAJ nodes with
complemented edges). The Verilog written here uses only the constructs that
reader accepts (mockturtle write_verilog spacing): one binary operator or one
majority "( a & b ) | ( a & c ) | ( b & c )" per assign, ~ on operands.
    NOT a out            -> assign n_out = ~n_a;             (a complemented edge, no node)
    NOR a b out          -> assign n_out = ~n_a & ~n_b;      (AND of complemented inputs)
    NOR a b c out        -> a chain of two-input ANDs (XMG nodes are 2- or 3-input)
    MAJ3 a b c out       -> assign n_out = (n_a & n_b) | (n_a & n_c) | (n_b & n_c);
    MAJ3 a b constant0   -> assign n_out = n_a & n_b;        (MAJ(a,b,0) = AND)
    MAJ3 a b constant1   -> assign n_out = n_a | n_b;        (MAJ(a,b,1) = OR)

The XMG absorbs every NOT into an edge, so MAPSIM schedules fewer operations
than our MIP for the same circuit; the conversion keeps the function exactly
(checked by `check_equivalence`, which simulates both on random inputs).

Usage:
    python to_mapsim_verilog.py NETLIST.txt OUT.v
    python to_mapsim_verilog.py --dir data/MAGIC-NOR OUTDIR    (one .v per netlist)
"""
from __future__ import annotations

import argparse
import os
import random
import re
import sys
from dataclasses import dataclass, field

MASK_BITS = 4096   # random input patterns per equivalence check (bit-parallel)


@dataclass
class Netlist:
    name: str
    inputs: list[str]
    outputs: list[str]
    gates: list[tuple[str, list[str], str]] = field(default_factory=list)  # (op, operands, out)


def parse_netlist(path: str) -> Netlist:
    inputs: list[str] = []
    outputs: list[str] = []
    gates: list[tuple[str, list[str], str]] = []
    with open(path) as f:
        for ln, line in enumerate(f, 1):
            tok = line.split()
            if not tok:
                continue
            op, args = tok[0], tok[1:]
            if op == "Inputs":
                inputs = args
            elif op == "Outputs":
                outputs = args
            elif op == "NOT":
                if len(args) != 2:
                    raise ValueError(f"{path}:{ln}: NOT needs 1 operand: {line.strip()}")
                gates.append(("NOT", args[:1], args[1]))
            elif op.startswith("NOR"):
                if len(args) < 3:
                    raise ValueError(f"{path}:{ln}: NOR needs >= 2 operands: {line.strip()}")
                gates.append(("NOR", args[:-1], args[-1]))
            elif op == "MAJ3":
                if len(args) != 4:
                    raise ValueError(f"{path}:{ln}: MAJ3 needs 3 operands: {line.strip()}")
                gates.append(("MAJ3", args[:-1], args[-1]))
            else:
                raise ValueError(f"{path}:{ln}: unknown gate {op!r}")
    if not inputs or not outputs:
        raise ValueError(f"{path}: missing Inputs or Outputs line")
    return Netlist(os.path.splitext(os.path.basename(path))[0], inputs, outputs, topo_order(gates, inputs, path))


def topo_order(gates, inputs, where=""):
    """Gates in dependency order, keeping file order where it is free (the larger
    adders list some gates before their operands)."""
    import heapq
    producer = {}
    for k, (_, _, out) in enumerate(gates):
        if out in producer or out in inputs:
            raise ValueError(f"{where}: node {out} defined twice")
        producer[out] = k
    users = [[] for _ in gates]
    missing = [0] * len(gates)
    for k, (_, ins, _) in enumerate(gates):
        for i in set(ins):
            if i in producer:
                users[producer[i]].append(k)
                missing[k] += 1
            elif i not in inputs and not i.startswith("constant"):
                raise ValueError(f"{where}: operand {i} of gate {gates[k]} is never defined")
    ready = [k for k in range(len(gates)) if missing[k] == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        k = heapq.heappop(ready)
        order.append(gates[k])
        for u in users[k]:
            missing[u] -= 1
            if missing[u] == 0:
                heapq.heappush(ready, u)
    if len(order) != len(gates):
        raise ValueError(f"{where}: combinational cycle")
    return order


# ---------------------------------------------------------------- reference simulation
def simulate_netlist(nl: Netlist, pi_values: dict[str, int], mask: int) -> list[int]:
    """Bit-parallel simulation of our netlist semantics; returns one int per output."""
    val = dict(pi_values)
    val["constant0"], val["constant1"] = 0, mask
    for op, ins, out in nl.gates:
        x = [val[i] for i in ins]
        if op == "NOT":
            r = ~x[0]
        elif op == "NOR":
            r = 0
            for v in x:
                r |= v
            r = ~r
        else:  # MAJ3
            a, b, c = x
            r = (a & b) | (a & c) | (b & c)
        val[out] = r & mask
    return [val[o] for o in nl.outputs]


# ---------------------------------------------------------------- Verilog writer
def _w(node: str) -> str:
    if node == "constant0":
        return "1'b0"
    if node == "constant1":
        return "1'b1"
    return f"n{node}"


def to_verilog(nl: Netlist) -> str:
    """XMG-style Verilog for MAPSIM: inputs n<id>, outputs po<k>, internal wires n<id>/t<k>."""
    defined = set(nl.inputs)
    wires: list[str] = []
    body: list[str] = []
    tmp = 0
    for op, ins, out in nl.gates:
        for i in ins:
            if i not in defined and not i.startswith("constant"):
                raise ValueError(f"{nl.name}: operand {i} used before it is defined")
        if out in defined:
            raise ValueError(f"{nl.name}: node {out} defined twice")
        if op == "NOT":
            body.append(f"  assign {_w(out)} = ~{_w(ins[0])} ;")
        elif op == "NOR":
            acc = f"~{_w(ins[0])}"
            for k, i in enumerate(ins[1:], 1):
                rhs = f"{acc} & ~{_w(i)}"
                if k == len(ins) - 1:
                    body.append(f"  assign {_w(out)} = {rhs} ;")
                else:
                    t = f"t{tmp}"
                    tmp += 1
                    wires.append(t)
                    body.append(f"  assign {t} = {rhs} ;")
                    acc = t
        else:  # MAJ3
            consts = [i for i in ins if i.startswith("constant")]
            var = [i for i in ins if not i.startswith("constant")]
            if not consts:
                a, b, c = (_w(i) for i in ins)
                body.append(f"  assign {_w(out)} = ( {a} & {b} ) | ( {a} & {c} ) | ( {b} & {c} ) ;")
            elif len(consts) == 1:
                sym = "&" if consts[0] == "constant0" else "|"
                body.append(f"  assign {_w(out)} = {_w(var[0])} {sym} {_w(var[1])} ;")
            else:
                raise ValueError(f"{nl.name}: MAJ3 with two constants on {out}")
        wires.append(_w(out))
        defined.add(out)
    for o in nl.outputs:
        if o not in defined:
            raise ValueError(f"{nl.name}: output {o} is never computed")

    pis = [_w(i) for i in nl.inputs]
    pos = [f"po{k}" for k in range(len(nl.outputs))]
    body += [f"  assign {p} = {_w(o)} ;" for p, o in zip(pos, nl.outputs)]

    def wrap(items: list[str]) -> str:
        lines, cur = [], []
        for it in items:
            cur.append(it)
            if len(cur) == 12:
                lines.append(" , ".join(cur))
                cur = []
        if cur:
            lines.append(" , ".join(cur))
        return " ,\n    ".join(lines)

    out = [f"// converted from {nl.name} by MILP-Scheduling/tools/to_mapsim_verilog.py",
           "module top (", "    " + wrap(pis + pos) + " ) ;",
           "  input " + wrap(pis) + " ;",
           "  output " + wrap(pos) + " ;"]
    if wires:
        out.append("  wire " + wrap(wires) + " ;")
    out += body
    out.append("endmodule")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- independent Verilog evaluator
_TOK = re.compile(r"\s*(1'b[01]|[A-Za-z_][A-Za-z0-9_]*|[~&|^()])")


def _eval_expr(expr: str, val: dict[str, int], mask: int) -> int:
    """Evaluate a Verilog bitwise expression (~ & ^ | with usual precedence, parentheses)."""
    toks, pos = [], 0
    expr = expr.strip()
    while pos < len(expr):
        m = _TOK.match(expr, pos)
        if not m:
            raise ValueError(f"cannot tokenize {expr[pos:]!r}")
        toks.append(m.group(1))
        pos = m.end()
    i = 0

    def peek():
        return toks[i] if i < len(toks) else None

    def take():
        nonlocal i
        i += 1
        return toks[i - 1]

    def unary():
        t = take()
        if t == "~":
            return ~unary() & mask
        if t == "(":
            v = orx()
            if take() != ")":
                raise ValueError("missing )")
            return v
        if t == "1'b0":
            return 0
        if t == "1'b1":
            return mask
        return val[t]

    def andx():
        v = unary()
        while peek() == "&":
            take()
            v &= unary()
        return v

    def xorx():
        v = andx()
        while peek() == "^":
            take()
            v ^= andx()
        return v

    def orx():
        v = xorx()
        while peek() == "|":
            take()
            v |= xorx()
        return v

    v = orx()
    if i != len(toks):
        raise ValueError(f"trailing tokens in {expr!r}")
    return v


def simulate_verilog(text: str, pi_values: dict[str, int], mask: int) -> tuple[list[str], dict[str, int]]:
    """Evaluate the assigns of a converted module (in file order) and return (outputs, values)."""
    text = re.sub(r"//[^\n]*", "", text)
    m = re.search(r"\boutput\b([^;]*);", text)
    outputs = [s.strip() for s in m.group(1).split(",") if s.strip()]
    val = dict(pi_values)
    for lhs, rhs in re.findall(r"\bassign\s+(\w+)\s*=\s*([^;]+);", text):
        val[lhs] = _eval_expr(rhs, val, mask)
    return outputs, val


def check_equivalence(nl: Netlist, verilog: str, bits: int = MASK_BITS, seed: int = 0) -> None:
    rng = random.Random(seed)
    mask = (1 << bits) - 1
    pis = {i: rng.getrandbits(bits) for i in nl.inputs}
    ref = simulate_netlist(nl, pis, mask)
    outs, val = simulate_verilog(verilog, {_w(k): v for k, v in pis.items()}, mask)
    if len(outs) != len(ref):
        raise AssertionError(f"{nl.name}: {len(outs)} outputs in Verilog, {len(ref)} in netlist")
    for k, (o, r) in enumerate(zip(outs, ref)):
        if val[o] != r:
            raise AssertionError(f"{nl.name}: output {k} ({nl.outputs[k]}) differs")


def convert_file(src: str, dst: str, check: bool = True) -> Netlist:
    nl = parse_netlist(src)
    text = to_verilog(nl)
    if check:
        check_equivalence(nl, text)
    tmp = dst + ".tmp"
    with open(tmp, "w") as f:
        f.write(text)
    os.replace(tmp, dst)
    return nl


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("src", help="netlist .txt, or a directory with --dir")
    ap.add_argument("dst", help="output .v, or an output directory with --dir")
    ap.add_argument("--dir", action="store_true", help="convert every .txt in SRC into DST/<name>.v")
    ap.add_argument("--no-check", action="store_true", help="skip the random-simulation equivalence check")
    a = ap.parse_args(argv)
    if a.dir:
        os.makedirs(a.dst, exist_ok=True)
        for fn in sorted(os.listdir(a.src)):
            if fn.endswith(".txt"):
                nl = convert_file(os.path.join(a.src, fn), os.path.join(a.dst, fn[:-4] + ".v"), not a.no_check)
                print(f"{fn}: {len(nl.inputs)} PI, {len(nl.outputs)} PO, {len(nl.gates)} gates -> ok")
    else:
        convert_file(a.src, a.dst, not a.no_check)
    return 0


if __name__ == "__main__":
    sys.exit(main())
