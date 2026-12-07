"""Merge the per-layer result files written by ``cli.py --results-dir`` into one JSON per
<substrate>/<mapper>__<scheduler> directory (same layout as the legacy
Main_GA_Analytical_Performance.json: {"model_names": [...], <model>: [layer entries]}).

    python3 tools/merge_results.py <results-dir>
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from Genetic_Algorithm.mlir_parser import layer_sort_key  # noqa: E402


def merge(root: str) -> None:
    for d in sorted(glob.glob(os.path.join(root, "*", "*__*"))):
        out = {"model_names": [], "seeds": {}}
        for model_dir in sorted(glob.glob(os.path.join(d, "*"))):
            if not os.path.isdir(model_dir):
                continue
            m = os.path.basename(model_dir)
            out["model_names"].append(m)
            ents = [json.load(open(f)) for f in glob.glob(os.path.join(model_dir, "*.json"))]
            # execution order, one list per seed
            ents.sort(key=lambda e: (e.get("seed", 0), layer_sort_key(e["mlir_path"])))
            out[m] = [e for e in ents if e.get("seed", 0) == min(x.get("seed", 0) for x in ents)]
            out["seeds"][m] = {str(sd): [e for e in ents if e.get("seed", 0) == sd]
                               for sd in sorted({e.get("seed", 0) for e in ents})}
        fn = os.path.join(d, "merged.json")
        with open(fn + ".tmp", "w") as f:
            json.dump(out, f, indent=1)
        os.replace(fn + ".tmp", fn)
        print(fn, sum(len(v) for m in out["model_names"] for v in out["seeds"][m].values()))


if __name__ == "__main__":
    merge(sys.argv[1])
