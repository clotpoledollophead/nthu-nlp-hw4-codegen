"""V78 experiment: plain-text few-shot (no chat format, no thinking). The 6 most similar solved train/dev exercises and the new
exercise as one text; the model continues it with the program. Short and fast, so all three models can give 20 samples per task.
Same text layout as ms73raw.py. Validation tasks never see themselves; dev sees train only, test sees train + dev.
Usage: [HW4_VAL=...] [HW4_CLARIFY=74] python raw77.py OUT.jsonl   (ids: "V:" + task id in validation mode; appends)"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent))
import common47 as C

TOP, SHOTS = "# Solutions to a collection of short Python exercises\n\n", 6


def head(r, i, question=False):
    d, sig = (r["prompt"] if question else r.get("orig_prompt", r["prompt"])).split("\n\nImplement this Python function:")
    calls = [c if len(c) <= 160 else c[:160] + " ..." for c in C.calls(r)[:3]]
    return f"## Exercise {i}\n{d.strip()}\nSignature: {sig.strip()}\nCalls: " + "; ".join(calls) + "\nSolution:\n```python\n"


def similar(r):
    pool = C._POOL_TEST if C.VAL_MODE or r not in C.DEV else C.TRAIN
    w = C.WORDS(r["prompt"])
    sc = [(len(w & C.WORDS(t["prompt"])) / max(len(w | C.WORDS(t["prompt"])), 1), i, t) for i, t in enumerate(pool) if t["task_id"] != r["task_id"]]
    sc.sort(key=lambda x: (-x[0], x[1]))
    return [t for _, _, t in sc[:SHOTS]][::-1]  # most similar last


with open(sys.argv[1], "a") as f:
    for r in C.TASKS:
        s = similar(r)
        t = TOP + "".join(head(x, i + 1) + x["code"].replace("\r", "").rstrip() + "\n```\n\n" for i, x in enumerate(s)) + head(r, len(s) + 1, True)
        f.write(json.dumps({"id": ("V:" if C.VAL_MODE else "") + r["task_id"], "pre": "none", "tail": t}) + "\n")
print(len(C.TASKS), "prompts")
