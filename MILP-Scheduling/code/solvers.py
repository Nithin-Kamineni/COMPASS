"""Solvers for a `mipmodel.Model` (P8b, DD-2, DD-4).

CPLEX  the interactive CPLEX binary (22.1.2 at /blue/rewetz/vkamineni/cplex_local),
       driven over a pipe so that
         * every log line is printed with a time stamp as it arrives (progress),
         * the solve runs in chunks: after each chunk the incumbent is written,
           handed to `on_incumbent` (which checkpoints it), and the same CPLEX
           session continues; a stopped job restarts from the saved incumbent
           as a MIP start instead of from nothing.
       M is integer, so `absmipgap 0.999` stops exactly when the incumbent is
       proven optimal (best bound > incumbent - 1); the gap reported is CPLEX's.
CP-SAT OR-Tools CP-SAT on the same model (all coefficients are integers), the
       second solver and cross-check of DD-2; its progress lines are time stamped
       too and every improving solution is passed to `on_incumbent`.

Both return {"status", "obj", "bound", "seconds", "values"} where status is
"optimal", "feasible" (limit hit with a solution), "infeasible" or "none".
"""
from __future__ import annotations

import math
import os
import queue
import re
import subprocess
import threading
import time

CPLEX_BIN = os.environ.get("CPLEX_BIN",
                           "/blue/rewetz/vkamineni/cplex_local/cplex/bin/x86-64_linux/cplex")


def stamp() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def default_log(msg: str):
    print(f"[{stamp()}] {msg}", flush=True)


def write_mst(path: str, values: dict):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        f.write('<?xml version = "1.0" encoding="UTF-8" standalone="yes"?>\n'
                '<CPLEXSolutions version="1.2">\n <CPLEXSolution version="1.2">\n'
                '  <header problemName="window" solutionName="start" solutionIndex="0"/>\n'
                '  <variables>\n')
        for name, v in values.items():
            f.write(f'   <variable name="{name}" value="{v:g}"/>\n')
        f.write("  </variables>\n </CPLEXSolution>\n</CPLEXSolutions>\n")
    os.replace(tmp, path)


_VAR_RE = re.compile(r'<variable name="([^"]+)" index="\d+" value="([^"]+)"')


def read_sol(path: str) -> dict:
    vals = {}
    with open(path) as f:
        for line in f:
            m = _VAR_RE.search(line)
            if m:
                vals[m.group(1)] = float(m.group(2))
    return vals


def solve_cplex(model, workdir: str, time_limit: float, threads: int = 1, start: dict | None = None,
                chunk: float = 900.0, log=default_log, on_incumbent=None,
                settings: list[str] | None = None, tag: str = "cplex") -> dict:
    os.makedirs(workdir, exist_ok=True)
    lp = os.path.join(workdir, "window.lp")
    model.write_lp(lp)
    for old in os.listdir(workdir):       # a stale inc_k.sol would make CPLEX ask
        if old.startswith("inc_") and old.endswith(".sol"):   # to overwrite (and hang)
            os.remove(os.path.join(workdir, old))
    mst = os.path.join(workdir, "start.mst")
    if start:
        write_mst(mst, start)
    elif os.path.exists(mst):
        os.remove(mst)
    proc = subprocess.Popen(["stdbuf", "-oL", CPLEX_BIN], cwd=workdir, stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    q: queue.Queue = queue.Queue()

    def reader():
        for line in proc.stdout:
            q.put(line.rstrip("\n"))
        q.put(None)

    threading.Thread(target=reader, daemon=True).start()
    counter = [0]
    t_start = time.time()
    last = {"line": time.time(), "info": "starting"}
    stop_hb = threading.Event()

    def heartbeat():
        # CPLEX can be silent for a long time (root cuts); show it is alive
        while not stop_hb.wait(60):
            if time.time() - last["line"] >= 300:
                log(f"{tag}| (heartbeat) solving, {time.time() - t_start:.0f}s elapsed; "
                    f"last: {last['info']}")
                last["line"] = time.time()

    threading.Thread(target=heartbeat, daemon=True).start()

    def send(cmds: list[str]) -> list[str]:
        counter[0] += 1
        token = f"@@DONE{counter[0]}"
        proc.stdin.write("\n".join(cmds + [f"xecute echo {token}"]) + "\n")
        proc.stdin.flush()
        lines = []
        while True:
            line = q.get()
            if line is None:
                raise RuntimeError("CPLEX exited unexpectedly")
            while line.startswith("CPLEX> "):
                line = line[7:]
            if line.strip() == token:
                return lines
            lines.append(line)
            if line.strip():
                log(f"{tag}| {line}")
                last["line"] = time.time()
                if re.match(r"\s*[*]?\s*\d+[+]?\s+\d+", line):
                    last["info"] = line.strip()

    t0 = time.time()
    result = {"status": "none", "obj": None, "bound": None, "seconds": 0.0, "values": None}
    try:
        setup = [f"set threads {threads}", "set mip tolerances absmipgap 0.999",
                 "set mip strategy file 3", f"set workdir {workdir}",
                 "set output clonelog 0"] + (settings or []) + ["read window.lp"]
        if start:
            setup.append("read start.mst")
        send(setup)
        k = 0
        while True:
            left = time_limit - (time.time() - t0)
            if left <= 1:
                break
            k += 1
            sol = f"inc_{k}.sol"
            out = send([f"set timelimit {min(chunk, left):.0f}", "mipopt", f"write {sol}"])
            text = "\n".join(out)
            status_line = next((l for l in out if l.startswith("MIP - ")), "")
            m = re.search(r"Objective =\s*([-0-9.eE+]+)", status_line)
            obj = float(m.group(1)) if m else None
            mb = re.search(r"Current MIP best bound =\s*([-0-9.eE+]+)", text)
            if "optimal" in status_line.lower():
                status = "optimal"
            elif "infeasible" in status_line.lower() and obj is None:
                status = "infeasible"
            elif obj is not None:
                status = "feasible"
            else:
                status = "none"
            bound = float(mb.group(1)) if mb else (obj if status == "optimal" else None)
            if status != "none" or result["obj"] is None:
                result.update(status=status, obj=obj, bound=bound)
            path = os.path.join(workdir, sol)
            if obj is not None and os.path.exists(path):
                vals = read_sol(path)
                result["values"] = vals
                if on_incumbent:
                    on_incumbent(vals, obj, bound, time.time() - t0)
                for old in range(1, k):
                    try:
                        os.remove(os.path.join(workdir, f"inc_{old}.sol"))
                    except FileNotFoundError:
                        pass
            log(f"{tag}| chunk {k}: status={status} obj={obj} bound={bound} "
                f"elapsed={time.time() - t0:.0f}s")
            if status in ("optimal", "infeasible"):
                break
            if "time limit" not in status_line.lower():
                break
        if proc.poll() is None:
            proc.stdin.write("quit\n")
            proc.stdin.flush()
            try:
                proc.wait(timeout=60)
            except subprocess.TimeoutExpired:
                pass
    finally:
        stop_hb.set()
        if proc.poll() is None:
            proc.kill()
        proc.wait()
    result["seconds"] = time.time() - t0
    return result


def solve_cpsat(model, time_limit: float, threads: int = 1, start: dict | None = None,
                log=default_log, on_incumbent=None, tag: str = "cpsat", seed: int = 0) -> dict:
    from ortools.sat.python import cp_model
    cm = cp_model.CpModel()
    big = 10 ** 6
    V = {}
    for name, vt in model.vtype.items():
        if vt == "B":
            V[name] = cm.NewBoolVar(name)
        else:
            lb = int(model.lb[name])
            ub = big if model.ub[name] is None else int(model.ub[name])
            V[name] = cm.NewIntVar(lb, ub, name)
    for name, lin, sense, rhs in model.cons:
        e = sum(int(c) * V[v] for v, c in lin.items())
        r = int(round(rhs))
        if sense == "<=":
            cm.Add(e <= r)
        elif sense == ">=":
            cm.Add(e >= r)
        else:
            cm.Add(e == r)
    cm.Minimize(sum(int(c) * V[v] for v, c in model.obj.items()))
    if start:
        for name, v in start.items():
            if name in V:
                cm.AddHint(V[name], int(round(v)))
    solver = cp_model.CpSolver()
    p = solver.parameters
    p.max_time_in_seconds = float(time_limit)
    p.num_workers = max(1, int(threads))
    p.random_seed = seed
    p.log_search_progress = True
    p.log_to_stdout = False
    solver.log_callback = lambda s: [log(f"{tag}| {l}") for l in s.splitlines() if l.strip()]
    t0 = time.time()

    class CB(cp_model.CpSolverSolutionCallback):
        def __init__(self):
            super().__init__()

        def on_solution_callback(self):
            if on_incumbent:
                vals = {n: self.Value(v) for n, v in V.items()}
                on_incumbent(vals, self.ObjectiveValue(), self.BestObjectiveBound(), time.time() - t0)

    st = solver.Solve(cm, CB())
    status = {cp_model.OPTIMAL: "optimal", cp_model.FEASIBLE: "feasible",
              cp_model.INFEASIBLE: "infeasible"}.get(st, "none")
    vals = {n: solver.Value(v) for n, v in V.items()} if status in ("optimal", "feasible") else None
    return {"status": status, "obj": solver.ObjectiveValue() if vals else None,
            "bound": solver.BestObjectiveBound(), "seconds": time.time() - t0, "values": vals}


def int_bound(bound) -> int | None:
    """Integer lower bound on M implied by a solver bound."""
    if bound is None:
        return None
    return int(math.ceil(bound - 1e-6))
