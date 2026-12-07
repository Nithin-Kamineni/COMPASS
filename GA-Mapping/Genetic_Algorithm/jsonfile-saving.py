# from __future__ import annotations

# import json
# import os
# import tempfile
# from typing import Any, Dict


# def upsert_ga_result_json(json_path: str, model_name: str, layer_entry: Dict[str, Any]) -> None:
#     """
#     Upsert a GA layer entry into a persistent JSON file.

#     JSON shape:
#       {
#         "model_names": ["alexnet", "bert", ...],
#         "alexnet": [ {layer_entry}, ... ],
#         "bert":   [ {layer_entry}, ... ]
#       }

#     Update key:
#       - model_name bucket
#       - within bucket: match by layer_entry["layersname"]

#     Writes atomically (temp file + replace).
#     """
#     if not isinstance(model_name, str) or not model_name.strip():
#         raise ValueError("model_name must be a non-empty string")
#     if "layersname" not in layer_entry:
#         raise ValueError('layer_entry must contain key "layersname"')

#     os.makedirs(os.path.dirname(os.path.abspath(json_path)), exist_ok=True)

#     data: Dict[str, Any] = {"model_names": []}
#     if os.path.isfile(json_path):
#         try:
#             with open(json_path, "r", encoding="utf-8") as f:
#                 loaded = json.load(f)
#             if isinstance(loaded, dict):
#                 data = loaded  # type: ignore[assignment]
#         except Exception:
#             # Keep a fresh structure if file is corrupt/unreadable.
#             data = {"model_names": []}

#     if "model_names" not in data or not isinstance(data.get("model_names"), list):
#         data["model_names"] = []
#     if model_name not in data["model_names"]:
#         data["model_names"].append(model_name)

#     bucket = data.get(model_name)
#     if not isinstance(bucket, list):
#         bucket = []
#         data[model_name] = bucket

#     lname = str(layer_entry["layersname"])
#     replaced = False
#     for i, existing in enumerate(bucket):
#         if isinstance(existing, dict) and str(existing.get("layersname", "")) == lname:
#             bucket[i] = layer_entry
#             replaced = True
#             break
#     if not replaced:
#         bucket.append(layer_entry)

#     # Atomic write
#     dirpath = os.path.dirname(os.path.abspath(json_path))
#     fd, tmp_path = tempfile.mkstemp(prefix="._ga_tmp_", suffix=".json", dir=dirpath)
#     try:
#         with os.fdopen(fd, "w", encoding="utf-8") as f:
#             json.dump(data, f, indent=2, sort_keys=False)
#             f.write("\n")
#         os.replace(tmp_path, json_path)
#     finally:
#         try:
#             if os.path.exists(tmp_path):
#                 os.remove(tmp_path)
#         except Exception:
#             pass

