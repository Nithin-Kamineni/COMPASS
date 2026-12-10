"""MAPSIM with every NOT as a real operation (user 2026-12-09).

MAPSIM normally reads the circuit into a mockturtle XMG, which turns every NOT into a free
complemented edge, so it schedules fewer operations than our NOR/NOT or MAJ/NOT netlist.
Here the patched MAPSIM (Baselines/MAPSIM/build_y, env MAPSIM_NETLIST) runs its own scheduler
on our gate graph: one node per gate of our netlist, NOT included, same inputs and outputs.
The XMG is still read, only for MAPSIM's input partitioning (it uses the inputs alone).
Same measure as run_mapsim.py: smallest rows on one array that completes, minus |PI|.
A run counts only if MAPSIM scheduled exactly our gate count and output count.
  python -u tools/y_mapsim_gates.py --out OUT.csv [--jobs N] [--shard i/n] NETLIST.txt ...
"""
import argparse, csv, multiprocessing as mp, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_mapsim as R
import to_mapsim_verilog as tm

BIN = "/blue/rewetz/vkamineni/Projects/ESO/Baselines/MAPSIM/build_y/src/MAPSIM"
FIELDS = ["netlist", "substrate", "mode", "rows", "inter_rows", "valid", "reason", "pi", "po", "our_gates",
          "mapsim_gates", "compute_instr", "cycles", "peak_rows", "peak_inter_rows", "runtime_s", "fail_below"]


def log(m):
    print(time.strftime("[%F %T] ") + m, file=sys.stderr, flush=True)


def gate_file(nl, path):
    """N <pis> <gates>; one G line per gate (topological); O line (P<k>, G<k>, C0/C1)."""
    pi = {n: k for k, n in enumerate(nl.inputs)}
    gi = {}
    lines = [f"N {len(nl.inputs)} {len(nl.gates)}"]
    for k, (op, ins, out) in enumerate(nl.gates):
        toks = []
        for i in ins:
            toks.append("C0" if i == "constant0" else "C1" if i == "constant1" else
                        f"P{pi[i]}" if i in pi else f"G{gi[i]}")
        gi[out] = k
        lines.append("G " + " ".join(toks))
    lines.append("O " + " ".join(f"G{gi[o]}" if o in gi else f"P{pi[o]}" for o in nl.outputs))
    with open(path + ".tmp", "w") as f:
        f.write("\n".join(lines) + "\n")
    os.replace(path + ".tmp", path)
    return len({o for o in nl.outputs if o in gi})


def job(args):
    path, work, timeout = args
    sub = os.path.basename(os.path.dirname(path))
    nl = tm.parse_netlist(path)
    bench = nl.name.replace("-", "_")
    driven = {g[2] for g in nl.gates} | set(nl.inputs)
    if any(o not in driven for o in nl.outputs):
        # An output no gate drives (dc2_143 16, e64_149 72) needs no row; MAPSIM gets the driven outputs only.
        log(f"{nl.name}: dropping undriven outputs {[o for o in nl.outputs if o not in driven]}")
        lines = open(path).read().splitlines()
        lines = [("Outputs  " + "  ".join(o for o in nl.outputs if o in driven)) if l.startswith("Outputs") else l
                 for l in lines]
        path = os.path.join(work, os.path.basename(path))
        with open(path + ".tmp", "w") as f:
            f.write("\n".join(lines) + "\n")
        os.replace(path + ".tmp", path)
        nl = tm.parse_netlist(path)
    vfile = os.path.join(work, bench + ".v")
    tm.convert_file(path, vfile, check=True)
    gfile = os.path.abspath(os.path.join(work, bench + ".gates"))
    n_po = gate_file(nl, gfile)
    os.environ["MAPSIM_NETLIST"] = gfile
    out = []
    for mode in R.MODES:
        t0 = time.time()
        best, last = None, None
        for rows in range(len(nl.inputs) + 1, 8192):
            r = R.run_once(BIN, vfile, bench, mode, rows, 1, len(nl.gates), timeout, None, len(nl.inputs), n_po)
            if r["valid"] and int(r["mapsim_gates"]) == len(nl.gates):
                best = r
                break
            last = r
        row = {"netlist": nl.name, "substrate": R.SUBSTRATE[sub], "mode": mode, "pi": len(nl.inputs), "po": n_po,
               "our_gates": len(nl.gates)}
        if best:
            row.update({k: best.get(k, "") for k in FIELDS if k in best}, valid=1, reason="",
                       inter_rows=best["rows"] - len(nl.inputs), fail_below=best["rows"] - 1)
        else:
            row.update(valid=0, reason=(last or {}).get("reason", "no run"))
        out.append(row)
        log(f"{nl.name} {mode} rows={best and best['rows']} inter={row.get('inter_rows')} ({time.time()-t0:.0f}s)")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("netlists", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", default="Results_rev1/mapsim_gates/work")
    ap.add_argument("--jobs", type=int, default=int(os.environ.get("SLURM_CPUS_PER_TASK", "1")))
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--timeout", type=float, default=1800)
    a = ap.parse_args()
    i, n = map(int, a.shard.split("/"))
    paths = a.netlists[i::n]
    os.makedirs(a.work, exist_ok=True)
    log(f"shard {a.shard}: {len(paths)} netlists, {a.jobs} workers, binary {BIN}")
    with mp.Pool(a.jobs) as pool:
        rows = [r for res in pool.imap_unordered(job, [(p, a.work, a.timeout) for p in paths]) for r in res]
    rows.sort(key=lambda r: (r["substrate"], r["netlist"], r["mode"]))
    with open(a.out + ".tmp", "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    os.replace(a.out + ".tmp", a.out)
    log(f"wrote {len(rows)} rows to {a.out}")


if __name__ == "__main__":
    main()
