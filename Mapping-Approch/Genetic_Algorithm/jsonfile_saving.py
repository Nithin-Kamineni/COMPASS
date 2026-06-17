from __future__ import annotations

import json
import os
import tempfile
from typing import Any, Dict


def upsert_ga_result_json(json_path: str, model_name: str, layer_entry: Dict[str, Any]) -> None:
    """
    Importable version of the JSON upsert helper.

    Note: A duplicate of this function is also present in `jsonfile-saving.py` (hyphenated)
    to match the requested filename, but Python cannot import hyphenated modules.
    """
    if not isinstance(model_name, str) or not model_name.strip():
        raise ValueError("model_name must be a non-empty string")
    if "layersname" not in layer_entry:
        raise ValueError('layer_entry must contain key "layersname"')

    os.makedirs(os.path.dirname(os.path.abspath(json_path)), exist_ok=True)

    data: Dict[str, Any] = {"model_names": []}
    if os.path.isfile(json_path):
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                data = loaded  # type: ignore[assignment]
        except Exception:
            data = {"model_names": []}

    if "model_names" not in data or not isinstance(data.get("model_names"), list):
        data["model_names"] = []
    if model_name not in data["model_names"]:
        data["model_names"].append(model_name)

    bucket = data.get(model_name)
    if not isinstance(bucket, list):
        bucket = []
        data[model_name] = bucket

    lname = str(layer_entry["layersname"])
    for i, existing in enumerate(bucket):
        if isinstance(existing, dict) and str(existing.get("layersname", "")) == lname:
            bucket[i] = layer_entry
            break
    else:
        bucket.append(layer_entry)

    dirpath = os.path.dirname(os.path.abspath(json_path))
    fd, tmp_path = tempfile.mkstemp(prefix="._ga_tmp_", suffix=".json", dir=dirpath)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, sort_keys=False)
            f.write("\n")
        os.replace(tmp_path, json_path)
    finally:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except Exception:
            pass


__all__ = ["upsert_ga_result_json"]

