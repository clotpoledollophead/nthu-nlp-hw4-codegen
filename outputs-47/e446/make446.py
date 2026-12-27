"""E446: the quick comparison of version 101 for the exact descriptions, the same prompts for a second judge (Qwen3-8B): the exact test descriptions, the labelled tasks in their exact wording and the pairs with a known right result (E350). The prompts were written down by
v89nb/collect89.py (cache/dump_STEP_MODE_d446.jsonl). Usage: make446.py -> in446.jsonl. Generative AI usage: written with help from Claude."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent; C = H.parent / "v89nb/cache"; OWN = json.load(open(H.parent / "v89nb/own89.json")); D, n = {}, {}
for m in ("style", "pairs2", "test"):
    for s in ("with_rules", "without_rules"):
        for r in map(json.loads, open(C / f"dump_{s}_{m}_d446.jsonl")):
            if m == "test" and OWN[r["key"].split("|")[0]]: continue
            n[m, s] = n.get((m, s), 0) + 1; D.setdefault(r["id"], r["messages"])
(H / "in446.jsonl").write_text("".join(json.dumps({"id": i, "messages": x}) + "\n" for i, x in D.items())); print(n, "|", len(D), "different prompts; longest", max(sum(len(y["content"]) for y in x) for x in D.values()), "characters")
