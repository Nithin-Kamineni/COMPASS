"""Mutation check for the P3b cost-model tests (rule: the tests must catch a wrong formula).

From GA-Mapping/:   python3 tests/mutants_passes.py
Applies each deliberate bug to Genetic_Algorithm/cost_model.py, runs tests/test_passes.py, and
expects at least one failure. The original file is restored atomically after every mutant (and
its hash is checked at the end). Exit code 0 only if every mutant is caught.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TARGET = os.path.join(ROOT, "Genetic_Algorithm", "cost_model.py")
GA = os.path.join(ROOT, "Genetic_Algorithm", "ga_optimizer.py")
AL = os.path.join(ROOT, "Genetic_Algorithm", "allocator.py")
TESTS = ["tests/test_passes.py", "tests/test_encoding_passes.py", "tests/test_allocator.py"]

MUTANTS = {
    "a: T missing in bits_in": ("bits_in=reps_t * in_col * D", "bits_in=reps * in_col * D"),
    "b: T missing in e_mul": ("e_mul = float(c.n_mult) * pe_passes", "e_mul = float(c.n_mult) * c.n_pe"),
    "c: T applied to bits_filt": ("bits_filt=reps * fil_col * D", "bits_filt=reps_t * fil_col * D"),
    "d: T missing in t_compute": ("waves = math.ceil(c.n_pe / hw.concurrent_pes) * c.passes",
                                  "waves = math.ceil(c.n_pe / hw.concurrent_pes)"),
    "e: level-0 step ignores L3 (L3 outside the layout)": (
        "aP = alpha_level0(cP, l2_layout[P], l1[P])", "aP = alpha_level0(cP, l2[P], l1[P])"),
    "f: GEMM passes on N instead of K": ('if kernel == "gemm":\n        return (1, 2)',
                                         'if kernel == "gemm":\n        return (0, 2)'),
    "g: T applied to unique input bits": ("unique_in_bits=unique_in * D,", "unique_in_bits=unique_in * D * T,"),
    # added after the review (rule 5): the GA and allocator parts
    "h: normalize_passes trades energy for latency": (
        ("if not ev.feasible or ev.fitness > f0 * (1 + 1e-12):\n            continue\n"
         "        k = (ev.fitness, ev.breakdown.latency,",
         "if not ev.feasible:\n            continue\n        k = (ev.breakdown.latency,"), GA),
    "i: pass_variants ignores max_T": (("        if max_T is not None and T > max_T:\n            continue\n", ""), GA),
    "j: fixed T keeps every T": (("            js = [j for j in js if c[j].passes == t_use]", "            js = js"), AL),
    "k: slack filter keeps only each layer's minimum": (
        ("if getattr(p, attr) - mins[l] <= slack + tol]", "if getattr(p, attr) - mins[l] <= tol]"), AL),
}


def write_atomic(path: str, text: str) -> None:
    tmp = path + ".mutant_tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def main() -> int:
    originals = {f: open(f, encoding="utf-8").read() for f in (TARGET, GA, AL)}
    h0 = {f: hashlib.sha256(t.encode()).hexdigest() for f, t in originals.items()}
    results = []
    try:
        for name, spec in MUTANTS.items():
            (old, new), target = (spec, TARGET) if isinstance(spec[0], str) else spec
            original = originals[target]
            if original.count(old) != 1:
                results.append((name, "NOT APPLIED (pattern not found once)"))
                continue
            write_atomic(target, original.replace(old, new))
            r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"] + TESTS,
                               cwd=ROOT, capture_output=True, text=True)
            caught = r.returncode != 0
            first = next((ln for ln in r.stdout.splitlines() if ln.startswith("FAILED")), "")
            results.append((name, f"caught ({first})" if caught else "NOT CAUGHT"))
            write_atomic(target, original)
    finally:
        for f, t in originals.items():
            write_atomic(f, t)
    for f in originals:
        assert hashlib.sha256(open(f, encoding="utf-8").read().encode()).hexdigest() == h0[f]
    for name, res in results:
        print(f"{name}: {res}")
    ok = all(r.startswith("caught") for _n, r in results)
    print(f"{sum(r.startswith('caught') for _n, r in results)}/{len(results)} mutants caught")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
