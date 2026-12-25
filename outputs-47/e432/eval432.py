"""E432: signal L = tanh((log-probability of the best program of the other result - that of the present answer) / 8), mean of the two prompts; separation alone and with P + J (weight 0.54), rule as written before the output (EXPERIMENTS.md, 12-26 07:35). Writes comp files with L in the field "au_room" (evidence "ER" of choose369.py), tag _bL.
Usage: eval432.py. Generative AI usage: written with help from Claude."""
import json, math, os, sys
H3 = os.path.dirname(os.path.abspath(__file__)); O3 = os.path.dirname(H3); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{O3}/v89nb")
from score89 import BE, V, signal, lo, SAME
LAB3 = json.load(open(f"{O3}/v89nb/cache/lab89.json")); OWN3 = json.load(open(f"{O3}/v89nb/own89.json")); DOUBT = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KEEP3 = set(json.load(open(f"{O3}/e308/kept308_form.json"))) - DOUBT
K3 = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); INDEX = json.load(open(f"{H3}/index432.json")); LL = {}
for r in map(json.loads, open(f"{H3}/out432.jsonl")): m, t, res, n, name = INDEX[r["id"]]; LL.setdefault((m, t, K3(res)), {}).setdefault(name, []).append(r["ll"])
def score(m, t, r, names=("near", "rand")): d = LL.get((m, t, r)); return None if not d or any(n not in d for n in names) else sum(max(d[n]) for n in names) / len(names)
def L_(m, k, c, names=("near", "rand")):
    t = k.split("|")[0]; a, b = score(m, t, K3(c["old"]), names), score(m, t, K3(c["new"]), names); return None if a is None or b is None else math.tanh((b - a) / 8)
def auc(a, b): return sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
has = lambda f: os.path.exists(f"{O3}/v89nb/cache/{f}"); C3 = {m: json.load(open(f"{O3}/v89nb/cache/comp_{m}{t}.json")) for m, t in (("test", "_v101"), ("orig", "_v101"), ("short2", "_ek"))}; C3 = {m: {k: c for k, c in D.items() if (m != "short2" or k.split("|")[0] in KEEP3) and (m != "test" or OWN3[k.split("|")[0]])} for m, D in C3.items()}
for names in (("near", "rand"), ("near",), ("rand",)):
    d = []
    for m in ("orig", "short2"):
        R, W, none = [], [], 0
        for k, c in C3[m].items():
            t = k.split("|")[0]
            if m == "orig" and t in BE: continue
            ref = K3(LAB3[m][t]["ref"]); n, o = K3(c["new"]) == ref, K3(c["old"]) == ref
            if n == o: continue
            x = L_(m, k, c, names); none += x is None; b = lo(signal(c, "P") or 0) + SAME * lo(signal(c, "J") or 0); (R if n else W).append((x or 0, b, b + SAME * lo(x or 0)))
        v = [auc([r[i] for r in R], [r[i] for r in W]) for i in range(3)]; d.append(v[2] - v[1]); print("+".join(names), m, f"alone {v[0]:.3f}, P+J {v[1]:.3f}, P+J+L {v[2]:.3f} ({len(R)}/{len(W)}, without a score {none})")
    print("   mean gain", round(sum(d) / 2, 3), "PASSED the first half" if sum(d) / 2 >= 0.02 and min(d) >= -0.01 else "failed")
for m, D in C3.items(): json.dump({k: {**c, "au_room": L_(m, k, c)} for k, c in D.items()}, open(f"{O3}/v89nb/cache/comp_{m}_bL.json", "w"))
