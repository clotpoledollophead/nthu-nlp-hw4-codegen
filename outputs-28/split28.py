"""Type-balanced holdout for E57 onward. Same pool as V7 (the 100 train.jsonl tasks that are not the 3 fixed few-shot
examples); holdout = 7 collection + 7 math + 6 string tasks (keyword types as in E55; the pool has only 3 'other'
tasks, all kept for training). Keeps as many V7 holdout tasks as possible, picking the rest at random (seed 2026).
Writes outputs-28/split28_even.json {"fit": [...], "holdout": [...]}.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, random, re
from collections import Counter
from pathlib import Path
ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
RULES = [("string", r"\bstring|\bchar|\bword|substring|regex|vowel|letter|uppercase|lowercase|sentence|text\b"),
         ("collection", r"\blist|tuple|dictionar|\barray|element|\bsort|\bmatri|\bset\b|sublist"),
         ("math", r"number|\bsum\b|prime|digit|factorial|divisor|area|volume|perimeter|square|cube|integer|"
                  r"\bodd\b|\beven\b|power|binomial|series|triangle|circle|angle")]
kind = lambda p: next((k for k, q in RULES if re.search(q, p.lower().split("your code should")[0])), "other")
prompt = {r["task_id"]: r["prompt"] for r in map(json.loads, open(ROOT / "data/train.jsonl"))}
old_fit = [json.loads(l)["task_id"] for l in open(ROOT / "outputs-7/raw-7_coder-7b_fit.jsonl")]
old_hold = [json.loads(l)["task_id"] for l in open(ROOT / "outputs-7/raw-7_coder-7b_holdout.jsonl")]
pool = old_fit + old_hold
rng = random.Random(2026)
hold = []
for k, n in (("collection", 7), ("math", 7), ("string", 6)):
    kept = sorted(t for t in old_hold if kind(prompt[t]) == k); rng.shuffle(kept)
    new = sorted(t for t in old_fit if kind(prompt[t]) == k); rng.shuffle(new)
    hold += (kept + new)[:n]
fit = [t for t in pool if t not in hold]
(ROOT / "outputs-28/split28_even.json").write_text(json.dumps({"fit": fit, "holdout": hold}, indent=0))
print("holdout types:", dict(Counter(kind(prompt[t]) for t in hold)), "| fit types:", dict(Counter(kind(prompt[t]) for t in fit)))
print("kept from V7 holdout:", sorted(set(hold) & set(old_hold)))
print("moved into holdout:", sorted(set(hold) - set(old_hold)))
print("moved back to training:", sorted(set(old_hold) - set(hold)))
