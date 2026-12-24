"""E323: shares of the results among the 40 programs that Coder-7B wrote for neutral names (E315b) -> shares315.json {"MODE|TASK": {result: share}}. The denominator is the number of answers, as for the plain completions (step 8). Written with Claude."""
import os, sys, json; from collections import Counter, defaultdict
os.environ.setdefault("TAG", "_v"); sys.argv = ["x"]; O_ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"; sys.path[:0] = [f"{O_}/v89nb", f"{O_}/e213", f"{O_}/e221"]
from score89 import V
cwd = os.getcwd(); os.chdir(f"{O_}/e244"); from common213 import *; os.chdir(cwd)
rows = {"orig": ROW, "style": VAL, "test": ROW}; items = []
for f in ("test", "lab"):
    for r in map(json.loads, open(f"{O_}/e315/out_{f}.7b.jsonl")):
        w, t = r["id"].split("|")[-2:]; items += [(w, t, x) for x in r["texts"]]
def run(it):
    w, t, x = it
    try: c = g["clean_code"](x, rows[w][t]); o = g["collect_outputs"](rows[w][t], c) if c else []; return V.K(o) if o and not V.none(o) else None
    except Exception: return None
S, n = defaultdict(Counter), Counter()
for (w, t, _), o in zip(items, g["sandbox_pool"].map(run, items)): n[f"{w}|{t}"] += 1; S[f"{w}|{t}"][o] += 1
json.dump({k: {o: x / n[k] for o, x in c.items() if o} for k, c in S.items()}, open(f"{O_}/e315/shares315.json", "w")); print(len(S), "tasks,", len(items), "programs; answers per task", Counter(n.values()))
