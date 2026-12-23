"""Test of eval242.py with invented verdicts (always "neither", always the right side, always the wrong side). Written with Claude."""
import json, sys
sys.path.insert(0, ".")
for name in ("lab", "lab2"):
    for kind in ("neither", "both"): open(f"tmp_{name}_{kind}.jsonl", "w").write("".join(json.dumps({"id": json.loads(l)["id"], "texts": [f"So ...\nContradicts: {kind}"] * 3, "cut": [False] * 3}) + "\n" for l in open(f"{name}.jsonl")))
