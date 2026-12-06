"""E55 premise check for type experts (c-BTM style): do the small models differ by question type?
Tasks are tagged by keywords in the description (first match wins): string, collection (list/tuple/dict/array),
math (numbers, geometry), other. Per model: own-vote correctness per task from its bench21 results (greedy + 8
samples). Type router: for each type, the model with the most correct fit tasks (80 training tasks) answers every
task of that type; scored on the 51 unseen tasks (31 dev + 20 holdout) against each model alone.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os, re
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); O21 = ROOT / "outputs-21"
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(ROOT / "outputs-28")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text()); g = {}
exec("".join(nb["cells"][3]["source"]), g)
text = {r["task_id"]: r["prompt"].lower() for r in g["dev_rows"] + g["train_rows"]}
FIT = [json.loads(l)["task_id"] for l in open(ROOT / "outputs-7/raw-7_coder-7b_fit.jsonl")]
HOLD = [json.loads(l)["task_id"] for l in open(ROOT / "outputs-7/raw-7_coder-7b_holdout.jsonl")]
EVAL = [r["task_id"] for r in g["dev_rows"]] + HOLD
RULES = [("string", r"\bstring|\bchar|\bword|substring|regex|vowel|letter|uppercase|lowercase|sentence|text\b"),
         ("collection", r"\blist|tuple|dictionar|\barray|element|\bsort|\bmatri|\bset\b|sublist"),
         ("math", r"number|\bsum\b|prime|digit|factorial|divisor|area|volume|perimeter|square|cube|integer|"
                  r"\bodd\b|\beven\b|power|binomial|series|triangle|circle|angle")]
def kind(t):
    s = text[t].split("your code should")[0]
    return next((k for k, p in RULES if re.search(p, s)), "other")
MODELS = {"grpo": "verltool-acecoder-grpo-1.5b", "yi": "yi-coder-1.5b", "oc": "opencoder-1.5b",
          "seed": "seed-coder-8b"}
ok = {}
for m, t in MODELS.items():
    pt = json.loads((O21 / f"results-21_{t}.json").read_text())["per_task"]
    ok[m] = {tid: v["passed"][v["winner"]] for tid, v in pt.items()}
print("types:", dict(Counter(kind(t) for t in FIT + EVAL)), "| fit:", dict(Counter(kind(t) for t in FIT)),
      "| eval:", dict(Counter(kind(t) for t in EVAL)))
small = ["grpo", "yi", "oc"]
print(f"\n{'type':11s} {'n fit/eval':>10s} " + " ".join(f"{m + ' fit/eval':>14s}" for m in small + ["seed"]))
best = {}
for k in ("string", "collection", "math", "other"):
    f = [t for t in FIT if kind(t) == k]; e = [t for t in EVAL if kind(t) == k]
    cells = [f"{sum(ok[m][t] for t in f):5d}/{sum(ok[m][t] for t in e):<3d}".rjust(14) for m in small + ["seed"]]
    best[k] = max(small, key=lambda m: (sum(ok[m][t] for t in f), m == "grpo"))
    print(f"{k:11s} {len(f):4d}/{len(e):<5d} " + " ".join(cells) + f"   best on fit: {best[k]}")
print(f"\non the {len(EVAL)} unseen tasks:")
for m in small + ["seed"]:
    print(f"  {m:28s} {sum(ok[m][t] for t in EVAL)}")
print(f"  {'type router (best per type)':28s} {sum(ok[best[kind(t)]][t] for t in EVAL)}")
print(f"  {'oracle (any small model right)':28s} {sum(any(ok[m][t] for m in small) for t in EVAL)}")
