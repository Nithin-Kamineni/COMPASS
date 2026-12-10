"""Independent schedule checker (P8b, D-2).

Plain Python, no solver and no import from the MIP code. It replays an execution
sequence on the netlist and recomputes the peak intermediate memory from the
memory definition of the paper (Sec. "Modeling of Scheduling Problem"):

    memory(S_t) = |S_t| - |R_{t-1}|

S_t = gates processed up to and including step t; R_{t-1} = processed gates all
of whose successors are in S_{t-1} (they were released by the end of step t-1).
Equivalently: when gate v is computed, every value still needed later (live)
and v's own result occupy a row, so  memory at v = |live before v| + 1.
A gate's operands stay live during the step in which their last reader is
computed and are freed after it.

Output policy ("release", the MIP's): an output gate is copied out at once, so
it occupies an intermediate row only while it is still read by later gates
(a sink output is counted at its own step only). "keep" holds every output in
an intermediate row until the end (reported for comparison only).
Primary inputs live in their own rows and are never counted.
"""
from __future__ import annotations


def verify_schedule(net, sequence, output_policy: str = "release", claimed_peak=None) -> dict:
    """Replay `sequence` (gate ids; primary inputs, if listed, are skipped).

    Returns {"ok", "peak", "errors", "profile"}; ok is False if a gate is missing,
    repeated, unknown, computed before one of its operands, or if `claimed_peak`
    differs from the recomputed peak.
    """
    if output_policy not in ("release", "keep"):
        raise ValueError(output_policy)
    gates = net.gates
    inputs = set(net.inputs)
    outputs = set(net.outputs)
    errors: list[str] = []
    done: set = set()
    remaining_readers = {n: len(net.succs[n]) for n in net.succs}
    live: set = set()
    profile: list[int] = []
    for pos, v in enumerate(sequence):
        if v in inputs:
            continue
        if v not in gates:
            errors.append(f"step {pos}: {v} is not a gate")
            continue
        if v in done:
            errors.append(f"step {pos}: gate {v} computed twice")
            continue
        for p in net.preds[v]:
            if p in gates and p not in done:
                errors.append(f"step {pos}: gate {v} before its operand {p}")
        mem = len(live) + 1
        profile.append(mem)
        done.add(v)
        if remaining_readers[v] > 0 or (output_policy == "keep" and v in outputs):
            live.add(v)
        for p in net.preds[v]:
            if p in gates:
                remaining_readers[p] -= 1
                if remaining_readers[p] == 0 and not (output_policy == "keep" and p in outputs):
                    live.discard(p)
    missing = [g for g in gates if g not in done]
    if missing:
        errors.append(f"{len(missing)} gates never computed (e.g. {missing[:5]})")
    peak = max(profile) if profile else 0
    if claimed_peak is not None and round(claimed_peak) != peak:
        errors.append(f"claimed peak {claimed_peak} != recomputed {peak}")
    return {"ok": not errors, "peak": peak, "errors": errors, "profile": profile}
