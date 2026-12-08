"""Netlist reader for the scheduler (P8b).

File format (MILP-Scheduling/data/*):
    Inputs  2 3 4 ...
    Outputs 35 36 ...
    NOR  a b out        MAGIC NOR (NOR3 a b c out: three inputs)
    NOT  a out
    MAJ3 a b c out      SIM-DRAM majority; an operand may be constant0 / constant1

Unlike `parsers.py` (kept for the pre-rev1 code), the gate type and the
constant operands are kept, so a schedule can be replayed bit by bit
(`replay.py`). Graph terms used everywhere in P8b:
    gate      a node computed by the schedule (one line of the file)
    input     a primary input; held in its own row, never counted as intermediate
    preds[g]  the distinct node operands of gate g (constants dropped)
    succs[n]  the distinct gates that read node n
    edges     distinct (operand, gate) pairs; `operand_refs` counts repeats too
"""
from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass, field

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")


@dataclass
class Netlist:
    name: str
    path: str
    logic: str                                   # "MAJ" (SIM-DRAM) or "NOR" (MAGIC)
    inputs: list[int]
    outputs: list[int]
    gates: dict[int, tuple[str, tuple]] = field(default_factory=dict)   # out -> (op, operands)
    preds: dict[int, list[int]] = field(default_factory=dict)
    succs: dict[int, list[int]] = field(default_factory=dict)
    operand_refs: int = 0
    sha1: str = ""

    @property
    def gate_ids(self) -> list[int]:
        return list(self.gates)

    @property
    def edges(self) -> list[tuple[int, int]]:
        return [(p, g) for g in self.gates for p in self.preds[g]]

    def gate_edges(self) -> list[tuple[int, int]]:
        """Edges whose both ends are gates (inputs impose no ordering)."""
        return [(p, g) for (p, g) in self.edges if p in self.gates]

    def summary(self) -> dict:
        return {"netlist": self.name, "logic": self.logic, "inputs": len(self.inputs),
                "outputs": len(self.outputs), "gates": len(self.gates),
                "nodes": len(self.inputs) + len(self.gates),
                "edges": len(self.edges), "operand_refs": self.operand_refs,
                "sha1": self.sha1}


def _is_const(tok: str) -> bool:
    return tok.startswith("constant")


def parse(path: str) -> Netlist:
    with open(path, "rb") as f:
        raw = f.read()
    name = os.path.splitext(os.path.basename(path))[0]
    inputs: list[int] = []
    outputs: list[int] = []
    gates: dict[int, tuple[str, tuple]] = {}
    refs = 0
    logic = None
    for ln, line in enumerate(raw.decode().splitlines(), 1):
        tok = line.split()
        if not tok:
            continue
        op, args = tok[0], tok[1:]
        if op == "Inputs":
            inputs = [int(a) for a in args]
            continue
        if op == "Outputs":
            outputs = [int(a) for a in args]
            continue
        if op == "NOT":
            if len(args) != 2:
                raise ValueError(f"{path}:{ln}: NOT needs 1 operand")
        elif op.startswith("NOR"):
            logic = logic or "NOR"
        elif op == "MAJ3":
            logic = logic or "MAJ"
            if len(args) != 4:
                raise ValueError(f"{path}:{ln}: MAJ3 needs 3 operands")
        else:
            raise ValueError(f"{path}:{ln}: unknown gate {op}")
        out = int(args[-1])
        if out in gates or out in inputs:
            raise ValueError(f"{path}:{ln}: node {out} defined twice")
        operands = tuple(a if _is_const(a) else int(a) for a in args[:-1])
        refs += sum(1 for a in operands if not isinstance(a, str))
        gates[out] = (op, operands)
    if logic is None:
        logic = "MAJ" if "MAJ" in name else "NOR"
    inset = set(inputs)
    preds: dict[int, list[int]] = {}
    succs: dict[int, list[int]] = {n: [] for n in list(inputs) + list(gates)}
    for g, (_, operands) in gates.items():
        ps = []
        for a in operands:
            if isinstance(a, str):
                continue
            if a not in gates and a not in inset:
                raise ValueError(f"{path}: gate {g} reads undefined node {a}")
            if a not in ps:
                ps.append(a)
        preds[g] = ps
        for a in ps:
            succs[a].append(g)
    undefined = [o for o in outputs if o not in gates and o not in inset]
    if undefined:          # some ISCAS/RevLib files list outputs no line defines (as the
        outputs = [o for o in outputs if o not in undefined]   # old parser, they are ignored)
    # acyclicity
    order = topo_order_of(gates, preds)
    if len(order) != len(gates):
        raise ValueError(f"{path}: netlist has a cycle")
    return Netlist(name=name, path=os.path.abspath(path), logic=logic, inputs=inputs,
                   outputs=outputs, gates=gates, preds=preds, succs=succs,
                   operand_refs=refs, sha1=hashlib.sha1(raw).hexdigest())


def topo_order_of(gates, preds) -> list[int]:
    """Kahn's order over gates, ties broken by file order."""
    indeg = {g: sum(1 for p in preds[g] if p in gates) for g in gates}
    pos = {g: i for i, g in enumerate(gates)}
    import heapq
    ready = [(pos[g], g) for g, d in indeg.items() if d == 0]
    heapq.heapify(ready)
    succ: dict[int, list[int]] = {g: [] for g in gates}
    for g in gates:
        for p in preds[g]:
            if p in gates:
                succ[p].append(g)
    out = []
    while ready:
        _, g = heapq.heappop(ready)
        out.append(g)
        for s in succ[g]:
            indeg[s] -= 1
            if indeg[s] == 0:
                heapq.heappush(ready, (pos[s], s))
    return out


def find(name: str) -> str:
    """Path of a netlist by short name: 'add16_MAJ-NOT', 'adder_16bit', or a path."""
    if os.path.exists(name):
        return name
    for sub in ("MAJORITY-NOT", "MAGIC-NOR", "MAGIC-NOR_iscas85", "MAGIC-NOR_revlib",
                "MAGIC-NOR_revlib_2"):
        p = os.path.join(DATA_DIR, sub, name if name.endswith(".txt") else name + ".txt")
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name)


def load(name: str) -> Netlist:
    return parse(find(name))


def adder_name(bits: int, logic: str) -> str:
    """Our adder file names: MAJ -> add{b}_MAJ-NOT, NOR -> adder_{b}bit."""
    return f"add{bits}_MAJ-NOT" if logic.upper().startswith("MAJ") else f"adder_{bits}bit"
