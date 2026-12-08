"""MIP formulation of the execution-sequence problem (P8b, D-1).

One window of the (hierarchical) MIP. Gates already fixed by earlier windows
are constants; the window schedules the next `sum(steps)` of the remaining
gates U in len(steps) time steps (steps[t-1] gates in step t: 1 = fine step,
m > 1 = a coarse look-ahead step of m gates). A monolithic MIP is one window
with steps = [1] * |gates|.

Paper equation  ->  code (function `build_window`)
  T = {0..|steps|}, x_{i,0} = z_{i,0} = 0 for gates,
  inputs processed at t = 0 (constants)          -> "x(i, 0) = 0" in X(); inputs never get variables
  x_{i,t}, z_{i,t} in {0,1} (R3.1 (2))           -> vtype "B" for x and z
  Eq. (limit), corrected order (R3.1 (1)):
     sum_i x_{i,t} - sum_i x_{i,t-1} = steps[t]  -> con "S{t}": sum_i x_{i,t} = cum[t]
     (the telescoped form; identical feasible set)
  precedence  x_{j,t} <= x_{i,t}, (i,j) in E      -> con "P{i}_{j}_{t}"
  release     z_{i,t} <= x_{j,t}, (i,j) in E      -> con "R{i}_{j}_{t}"
  release only after processed (R3.1 (4))
              z_{i,t} <= x_{i,t}                  -> con "Q{i}_{t}"
  monotone    x_{i,t} <= x_{i,t+1}, z likewise    -> cons "MX{i}_{t}", "MZ{i}_{t}"
  memory      sum_{i in V\\I} (x_{i,t} - z_{i,t-1}) <= M_t, t >= 1
                                                  -> con "C{t}" (inputs excluded; the
                 window adds the |L| gates fixed earlier that are still read in U)
              M_t <= M                            -> con "CM{t}"
  objective   min M                               -> self.obj
Forward constraints stop at t = |steps| (no index out of range, R3.1 (3)).

Output policy (both here and in checker.py): an output gate is copied out at
once; it is held in an intermediate row only while later gates still read it.
A sink output has no successor, so z_{i,t} <= x_{i,t} lets it be released one
step after it is computed (it is counted at its own step).

Strengthening that cuts no feasible schedule (option `asap_alap`):
  x_{i,t} = 0 while fewer than anc(i)+1 gates can have been processed
  (anc = unprocessed gate ancestors of i), and x_{i,t} = 1 once fewer than
  desc(i)+1 gates remain unprocessed (desc = unprocessed gate descendants).
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Model:
    vtype: dict = field(default_factory=dict)         # name -> "B" | "I" | "C"
    lb: dict = field(default_factory=dict)
    ub: dict = field(default_factory=dict)
    cons: list = field(default_factory=list)          # (name, {var: coef}, sense, rhs)
    obj: dict = field(default_factory=dict)

    def var(self, name, vt="B", lb=0, ub=1):
        self.vtype[name] = vt
        self.lb[name] = lb
        self.ub[name] = ub
        return name

    def add(self, name, terms, sense, rhs):
        """terms: list of (coef, var-or-constant). Constants are folded into rhs."""
        lin: dict = {}
        for c, v in terms:
            if isinstance(v, (int, float)):
                rhs -= c * v
            else:
                lin[v] = lin.get(v, 0) + c
        lin = {v: c for v, c in lin.items() if c != 0}
        if not lin:
            ok = {"<=": 0 <= rhs + 1e-9, ">=": 0 >= rhs - 1e-9, "=": abs(rhs) < 1e-9}[sense]
            if not ok:
                raise ValueError(f"constraint {name} infeasible on constants")
            return
        self.cons.append((name, lin, sense, rhs))

    def stats(self) -> dict:
        nb = sum(1 for v in self.vtype.values() if v == "B")
        return {"vars": len(self.vtype), "binaries": nb, "constraints": len(self.cons)}

    # ---- CPLEX LP format -------------------------------------------------
    def write_lp(self, path):
        def expr(lin):
            out, line = [], []
            for v, c in lin.items():
                s = f"+ {v}" if c == 1 else f"- {v}" if c == -1 else (f"+ {c} {v}" if c > 0 else f"- {-c} {v}")
                line.append(s)
                if len(line) == 8:
                    out.append(" ".join(line))
                    line = []
            if line:
                out.append(" ".join(line))
            return "\n   ".join(out)
        tmp = path + ".tmp"
        with open(tmp, "w") as f:
            f.write("\\ execution-sequence window (MILP-Scheduling/code/mipmodel.py)\nMinimize\n obj: ")
            f.write(expr(self.obj) + "\nSubject To\n")
            for name, lin, sense, rhs in self.cons:
                s = {"<=": "<=", ">=": ">=", "=": "="}[sense]
                r = int(rhs) if float(rhs).is_integer() else rhs
                f.write(f" {name}: {expr(lin)} {s} {r}\n")
            f.write("Bounds\n")
            for v, vt in self.vtype.items():
                if vt != "B":
                    ub = "+inf" if self.ub[v] is None else self.ub[v]
                    f.write(f" {self.lb[v]} <= {v} <= {ub}\n")
            f.write("Binaries\n")
            bins = [v for v, vt in self.vtype.items() if vt == "B"]
            for i in range(0, len(bins), 10):
                f.write(" " + " ".join(bins[i:i + 10]) + "\n")
            gens = [v for v, vt in self.vtype.items() if vt == "I"]
            if gens:
                f.write("Generals\n " + " ".join(gens) + "\n")
            f.write("End\n")
        import os
        os.replace(tmp, path)


@dataclass
class Window:
    model: Model
    U: list                  # unprocessed gates, topological order
    L: list                  # fixed gates still read by a gate in U
    steps: list              # gates per time step
    cum: list                # cum[t] = gates processed through step t (cum[0] = 0)
    counted: list            # counted[t-1]: True (M), "secondary" (Mc tie-break) or False
    xconst: dict             # (i, t) -> 0/1 for x fixed by asap_alap
    topo_pos: dict

    def X(self, i, t):
        if t == 0:
            return 0
        k = (i, t)
        if k in self.xconst:
            return self.xconst[k]
        return f"x_{i}_{t}"

    def Z(self, i, t):
        if t == 0:
            return 0
        k = f"z_{i}_{t}"
        return k if k in self.model.vtype else 0

    @property
    def T(self):
        return len(self.steps)


def _closure_counts(net, U):
    """anc[i], desc[i]: numbers of U-gates before/after i in the DAG restricted to U."""
    Us = set(U)
    anc_sets: dict = {}
    for g in U:                                     # U is topological
        s = set()
        for p in net.preds[g]:
            if p in Us:
                s.add(p)
                s |= anc_sets[p]
        anc_sets[g] = s
    desc_sets: dict = {}
    for g in reversed(U):
        s = set()
        for c in net.succs[g]:
            if c in Us:
                s.add(c)
                s |= desc_sets[c]
        desc_sets[g] = s
    return {g: len(anc_sets[g]) for g in U}, {g: len(desc_sets[g]) for g in U}


def build_window(net, done, U, steps, counted=None, asap_alap=True, z_binary=True,
                 memory_lb=0) -> Window:
    """MIP for one window. `done`: gates fixed earlier; U: remaining gates in
    topological order; steps: gates per step (sum(steps) <= len(U))."""
    assert sum(steps) <= len(U)
    counted = counted if counted is not None else [True] * len(steps)
    m = Model()
    Us = set(U)
    gates = net.gates
    L = [g for g in done if g in gates and any(s in Us for s in net.succs[g])]
    T = len(steps)
    cum = [0]
    for s in steps:
        cum.append(cum[-1] + s)
    xconst: dict = {}
    if asap_alap:
        anc, desc = _closure_counts(net, U)
        nU = len(U)
        for i in U:
            for t in range(1, T + 1):
                if cum[t] < anc[i] + 1:
                    xconst[(i, t)] = 0
                elif nU - cum[t] < desc[i] + 1:
                    xconst[(i, t)] = 1
    w = Window(m, list(U), L, list(steps), cum, list(counted), xconst,
               {g: k for k, g in enumerate(U)})
    zt = "B" if z_binary else "C"
    for i in U:
        for t in range(1, T + 1):
            if (i, t) not in xconst:
                m.var(f"x_{i}_{t}", "B")
    # z_{i,t} for t = 1..T-1 (memory at t uses z_{t-1}); a z that its upper bounds
    # force to 0 (some reader or i itself fixed unprocessed at t) is left out (= 0)
    for i in list(U) + L:
        readers = [j for j in net.succs[i] if j in Us]
        for t in range(1, T):
            ubs = ([w.X(i, t)] if i in Us else []) + [w.X(j, t) for j in readers]
            if any(u == 0 for u in ubs):
                continue
            m.var(f"z_{i}_{t}", zt, 0, 1)
    Mv = m.var("M", "I", memory_lb, None)
    m.obj = {Mv: 1}
    for t in range(1, T + 1):
        m.add(f"S{t}", [(1, w.X(i, t)) for i in U], "=", cum[t])
    gate_edges = [(i, j) for j in U for i in net.preds[j] if i in Us]
    for (i, j) in gate_edges:
        for t in range(1, T + 1):
            m.add(f"P{i}_{j}_{t}", [(1, w.X(j, t)), (-1, w.X(i, t))], "<=", 0)
    for i in U:
        for t in range(1, T):
            m.add(f"MX{i}_{t}", [(1, w.X(i, t)), (-1, w.X(i, t + 1))], "<=", 0)
    for i in list(U) + L:
        readers = [j for j in net.succs[i] if j in Us]
        for t in range(1, T):
            z = w.Z(i, t)
            if z == 0:
                continue
            if i in Us:
                m.add(f"Q{i}_{t}", [(1, z), (-1, w.X(i, t))], "<=", 0)
            for j in readers:
                m.add(f"R{i}_{j}_{t}", [(1, z), (-1, w.X(j, t))], "<=", 0)
            if t + 1 < T:
                m.add(f"MZ{i}_{t}", [(1, z), (-1, w.Z(i, t + 1))], "<=", 0)
    nL = len(L)
    Mc = None
    if any(c == "secondary" for c in counted):
        # look-ahead memory as a tie-break: obj = (|U|+|L|+1) * M + Mc, so M (the
        # exact memory of the fine steps) is minimized first
        Mc = m.var("Mc", "I", 0, None)
        m.obj = {Mv: len(U) + nL + 1, Mc: 1}
    for t in range(1, T + 1):
        if not counted[t - 1]:
            continue
        Ct = m.var(f"C_{t}", "C", 0, None)
        # sum_{i in U} x_{i,t} = cum[t] by S{t}; written out in full as in the paper
        terms = [(1, w.X(i, t)) for i in U] + [(-1, w.Z(i, t - 1)) for i in list(U) + L]
        terms.append((-1, Ct))
        m.add(f"C{t}", terms, "<=", -nL)
        m.add(f"CM{t}", [(1, Ct), (-1, Mc if counted[t - 1] == "secondary" else Mv)], "<=", 0)
    return w


def order_from_values(w: Window, val) -> list:
    """Gates of U in the order the solution processes them (step, then topological).
    `val(name)` returns a variable value."""
    def xv(i, t):
        x = w.X(i, t)
        return x if isinstance(x, (int, float)) else val(x)
    step_of = {}
    for i in w.U:
        for t in range(1, w.T + 1):
            if xv(i, t) > 0.5:
                step_of[i] = t
                break
    return sorted(step_of, key=lambda i: (step_of[i], w.topo_pos[i]))


def assignment_from_order(w: Window, net, order) -> dict:
    """Variable values (a MIP start) for the gates of `order` (topological, its
    first sum(steps) gates are scheduled), releases taken as early as allowed."""
    pos = {g: k for k, g in enumerate(order)}
    val: dict = {}
    for name in w.model.vtype:
        val[name] = 0
    Us = set(w.U)
    proc_step = {}
    for g, k in pos.items():
        for t in range(1, w.T + 1):
            if k < w.cum[t]:
                proc_step[g] = t
                break
    for i in w.U:
        for t in range(1, w.T + 1):
            x = w.X(i, t)
            if not isinstance(x, (int, float)):
                val[x] = 1 if i in proc_step and proc_step[i] <= t else 0
    for i in list(w.U) + w.L:
        readers = [j for j in net.succs[i] if j in Us]
        for t in range(1, w.T):
            z = w.Z(i, t)
            if z == 0:
                continue
            okself = (i not in Us) or (i in proc_step and proc_step[i] <= t)
            okread = all(j in proc_step and proc_step[j] <= t for j in readers)
            val[z] = 1 if okself and okread else 0
    peak, peak_c = 0, 0
    nL = len(w.L)
    for t in range(1, w.T + 1):
        if not w.counted[t - 1]:
            continue
        mem = nL + w.cum[t] - sum(val.get(w.Z(i, t - 1), 0) if w.Z(i, t - 1) != 0 else 0
                                  for i in list(w.U) + w.L)
        val[f"C_{t}"] = mem
        if w.counted[t - 1] == "secondary":
            peak_c = max(peak_c, mem)
        else:
            peak = max(peak, mem)
    val["M"] = max(peak, w.model.lb["M"])
    if "Mc" in w.model.vtype:
        val["Mc"] = peak_c
    return val
