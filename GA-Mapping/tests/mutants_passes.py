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
}


def write_atomic(path: str, text: str) -> None:
    tmp = path + ".mutant_tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def main() -> int:
    original = open(TARGET, encoding="utf-8").read()
    h0 = hashlib.sha256(original.encode()).hexdigest()
    results = []
    try:
        for name, (old, new) in MUTANTS.items():
            if original.count(old) != 1:
                results.append((name, "NOT APPLIED (pattern not found once)"))
                continue
            write_atomic(TARGET, original.replace(old, new))
            r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider",
                                "tests/test_passes.py"], cwd=ROOT, capture_output=True, text=True)
            caught = r.returncode != 0
            first = next((ln for ln in r.stdout.splitlines() if ln.startswith("FAILED")), "")
            results.append((name, f"caught ({first})" if caught else "NOT CAUGHT"))
            write_atomic(TARGET, original)
    finally:
        write_atomic(TARGET, original)
    assert hashlib.sha256(open(TARGET, encoding="utf-8").read().encode()).hexdigest() == h0
    for name, res in results:
        print(f"{name}: {res}")
    ok = all(r.startswith("caught") for _n, r in results)
    print(f"{sum(r.startswith('caught') for _n, r in results)}/{len(results)} mutants caught")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
