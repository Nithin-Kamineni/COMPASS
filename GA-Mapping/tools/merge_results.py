"""Merge the per-layer result files written by ``cli.py --results-dir`` into one JSON per
<substrate>/<mapper>__<scheduler> directory (same layout as the legacy
Main_GA_Analytical_Performance.json: {"model_names": [...], <model>: [layer entries]}).

    python3 tools/merge_results.py <results-dir>
"""
import glob
import json
import os
import sys


def merge(root: str) -> None:
    for d in sorted(glob.glob(os.path.join(root, "*", "*__*"))):
        out = {"model_names": []}
        for model_dir in sorted(glob.glob(os.path.join(d, "*"))):
            if not os.path.isdir(model_dir):
                continue
            m = os.path.basename(model_dir)
            out["model_names"].append(m)
            out[m] = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(model_dir, "*.json")))]
        fn = os.path.join(d, "merged.json")
        with open(fn + ".tmp", "w") as f:
            json.dump(out, f, indent=1)
        os.replace(fn + ".tmp", fn)
        print(fn, sum(len(out[m]) for m in out["model_names"]))


if __name__ == "__main__":
    merge(sys.argv[1])
