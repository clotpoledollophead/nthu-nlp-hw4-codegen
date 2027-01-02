"""Idea T: does the length of the thinking part (saved as think_tokens) predict V77's errors? Validation first, then the test tasks with
the longest thinking. Written with Claude."""
import json, sys
from pathlib import Path
import try73 as T, style79 as S
J = lambda p: [json.loads(l) for l in open(p)] if Path(p).exists() else []
V = json.load(open("../v77/pool_val.json")); Q = json.load(open("../v77/pool_test.json")); ok, ids = T.score(V, T.base76)
def lengths(files, pre=""):
    d = {}
    for f in files:
        for x in J(f):
            i = x["id"]
            if pre and i.startswith(pre): i = i[len(pre):]
            elif pre and "|" in i: continue
            if x.get("think_tokens"): d[i] = sum(x["think_tokens"]) / len(x["think_tokens"])
    return d
v3 = lengths(["../p65/q3.jsonl", "../val63/q4_out.jsonl"], "V|"); v35 = lengths(["../p65/q35.jsonl"], "V|")
t3 = lengths(["../v72/q4_out.jsonl"]); t35 = lengths(["../v72/q35.jsonl"])
def auc(score):
    a = [score(t) for t in ids if t not in ok and score(t) is not None]; b = [score(t) for t in ids if t in ok and score(t) is not None]
    return len(a), len(b), sum((x > y) + 0.5 * (x == y) for x in a for y in b) / max(1, len(a) * len(b))
def agree(P):
    def f(t):
        w, c = T.base76(P[t]); return -(c.get(w, 0) / max(1, sum(c.values()))) if w is not None else 0
    return f
print("wrong / right / AUC (0.5 = no signal): Qwen3-8B thinking", auc(v3.get), "| Qwen3.5-9B thinking", auc(v35.get), "| low vote share", auc(agree(V)))
r = lambda d: {t: i for i, t in enumerate(sorted(d, key=d.get, reverse=True))}
a, b = r(t3), r(t35); both = sorted((t for t in t3 if t in t35 and t in S.test), key=lambda t: a[t] + b[t])
print("\ntest tasks with the longest thinking in both models (task, tokens Qwen3-8B / Qwen3.5-9B, vote share):")
for t in both[:45]: print(f"  {t:9} {t3[t]:6.0f} {t35[t]:6.0f} {-agree(Q)(t):.2f}  {S.D(S.test[t])[:130]}")
