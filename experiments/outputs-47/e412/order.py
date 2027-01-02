"""Labelled tasks and test: comparisons whose results contain the same items in another order. Which one is right, and does the precise sentence name an order? (CPU only.) Written with Claude."""
import os, sys, json, re; H9 = os.path.dirname(os.path.abspath(__file__)); O9 = os.path.dirname(H9); os.environ["TAG"] = "_v100"; sys.argv = ["x"]; sys.path.insert(0, f"{O9}/v89nb")
from score89 import *
def bag(x): return json.dumps(sorted(bag(y) for y in x)) if isinstance(x, list) else json.dumps(x)
clean = lambda x: [clean(y) for y in x] if isinstance(x, list) else int(x) if isinstance(x, float) and x.is_integer() else x
js = lambda o: all(not isinstance(x, list) or sorted(x, key=json.dumps) == x for x in clean(o))
for m in ("style", "orig"):
    C9 = json.load(open(f"{O9}/v89nb/cache/comp_{m}_v100.json"))
    for k, c in C9.items():
        a, b = json.loads(c["old"]), json.loads(c["new"]); t = k.split("|")[0]
        if a != b and all(bag(x) == bag(y) for x, y in zip(a, b)):
            ref = V.K(L[m][t]["ref"]); print(m, t[5:], "right:", "present" if V.K(a) == ref else "rival" if V.K(b) == ref else "neither", "| set order: present", js(a), "rival", js(b), "reference", js(json.loads(ref) if isinstance(ref, str) else ref), "|", (L[m][t].get("prompt") or L[m][t].get("text") or "").split("\n")[0][16:200])
