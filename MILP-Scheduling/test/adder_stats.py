#!/usr/bin/env python3
"""
adder_stats.py

Section 1 — Formula-based RCA (Ripple Carry Adder) node/edge stats for 1–32 bit adders.
Section 2 — Parse majority-gate adder netlists and report node/edge counts.

Netlist format per line:
    <line_num>  <gate_type>  [input_nodes...]  <output_node>
Special gate_types: 'Inputs', 'Outputs'
Gate types: 'MAJ3', 'NOT'
Constants: 'constant0', 'constant1' (treated as regular nodes)
"""

import os
import re
import sys
import pprint


# ── Section 1: RCA formula-based stats ───────────────────────────────────────

def rca_graph_stats(n):
    """
    n-bit Ripple Carry Adder circuit DAG.
    Each full adder: 5 gates (XOR1, AND1, XOR2, AND2, OR).
    Primary inputs: 2n + 1  (n A-bits, n B-bits, 1 Cin)
    Nodes: (2n+1) + 5n = 7n + 1
    Edges: 10 per full adder  = 10n
    """
    nodes = 7 * n + 1
    edges = 10 * n
    return nodes, edges


def build_rca_dict():
    return {n: {'nodes': 7*n + 1, 'edges': 10*n} for n in range(1, 33)}


# ── Section 2: Majority-gate netlist parser ───────────────────────────────────

def parse_netlist(filepath):
    """
    Parse a MAJ-NOT netlist file and return (num_nodes, num_edges).
    Nodes  = all unique node identifiers (primary inputs + gate outputs + constants).
    Edges  = one directed edge per (input_node → gate_output) connection.
    """
    nodes = set()
    edges = []

    with open(filepath) as f:
        for line in f:
            parts = line.split()
            if len(parts) < 3:
                continue

            gate_type = parts[1]

            if gate_type == 'Inputs':
                for node in parts[2:]:
                    nodes.add(node)

            elif gate_type == 'Outputs':
                pass  # output nodes are already captured as gate outputs below

            else:
                gate_inputs = parts[2:-1]   # everything between gate_type and output
                gate_output = parts[-1]

                nodes.add(gate_output)
                for inp in gate_inputs:
                    nodes.add(inp)
                    edges.append((inp, gate_output))

    return len(nodes), len(edges)


def parse_netlist_dir(directory):
    """
    Parse all add*.txt netlist files in directory, sorted by bit-width.
    Returns dict: { filename: {'nodes': N, 'edges': E} }
    """
    def bit_width(fname):
        m = re.search(r'add(\d+)', fname)
        return int(m.group(1)) if m else 0

    files = sorted(
        (f for f in os.listdir(directory) if re.match(r'add\d+.*\.txt$', f)),
        key=bit_width
    )

    result = {f'add{i}_MAJ-NOT.txt': {'nodes': 0, 'edges': 0} for i in range(1, 33)}
    for fname in files:
        num_nodes, num_edges = parse_netlist(os.path.join(directory, fname))
        result[fname] = {'nodes': num_nodes, 'edges': num_edges}

    return result


# ── Main ──────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    print("=" * 60)
    print("RCA stats (1-bit to 32-bit)")
    print("  nodes = 7n + 1  |  edges = 10n")
    print("=" * 60)
    pprint.pprint(build_rca_dict())

    data_dir = sys.argv[1] if len(sys.argv) > 1 else \
        '/blue/rewetz/vkamineni/Projects/ESO/MILP-Scheduling/data/MAJORITY-NOT'

    print()
    print("=" * 60)
    print(f"Majority-gate adder netlists")
    print(f"  Directory: {data_dir}")
    print("=" * 60)

    if os.path.isdir(data_dir):
        pprint.pprint(parse_netlist_dir(data_dir), sort_dicts=False)
    else:
        print(f"[Error] Directory not found: {data_dir}")
        sys.exit(1)
