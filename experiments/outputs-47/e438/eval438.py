"""E438: the comparison with the Chinese description as further evidence X, scored by the rule written before the outputs (EXPERIMENTS.md, 12-26): separation of P + J + X against P + J (version 101's evidence; mean of labelled and practice at least +0.02, neither below -0.01).
Writes comp files with X in the place of the reverse field "au_room" (choose369.py's ER slot, tag _z38). Shows nothing of the test. Generative AI usage: written with help from Claude."""
import json, os, sys
H0 = os.path.dirname(os.path.abspath(__file__)); O0 = os.path.dirname(H0); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{O0}/v89nb")
from score89 import BE, V, signal, lo, SAME
LAB0 = json.load(open(f"{O0}/v89nb/cache/lab89.json")); DOUBT = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KEEP0 = set(json.load(open(f"{O0}/e308/kept308_form.json"))) - DOUBT; K0 = lambda v: V.K(json.loads(v) if isinstance(v, str) else v)
R = {r["id"]: r for x in "ab" for r in map(json.loads, open(f"{H0}/out_{x}.jsonl"))}; print(len(R), "answers")
def zh(m, k):
    a = [R.get(f"{m}|{k}|{o}") for o in ("old first", "new first")]; return None if None in a else sum((p["b"] - p["a"]) * s for r, s in zip(a, (1, -1)) for p in r["p"]) / sum(len(r["p"]) for r in a)
def auc(a, b): return sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
base = {}
for m, tag in (("orig", "_v101"), ("short2", "_ek"), ("test", "_v101")):
    D = json.load(open(f"{O0}/v89nb/cache/comp_{m}{tag}.json")); X = {k: zh(m, k) for k in D}; json.dump({k: {**c, "au_room": X[k]} for k, c in D.items() if c["own"]}, open(f"{O0}/v89nb/cache/comp_{m}_z38.json", "w"))
    if m == "test": continue
    G, W = [], []
    for k, c in D.items():
        t = k.split("|")[0]; p, j, x = signal(c, "P"), signal(c, "J"), X[k]
        if None in (p, j, x) or m == "orig" and t in BE or m == "short2" and t not in KEEP0: continue
        ref = K0(LAB0[m][t]["ref"]); n, o = K0(c["new"]) == ref, K0(c["old"]) == ref
        if n != o: (G if n else W).append((lo(p), SAME * lo(j), SAME * lo(x)))
    f = lambda w: auc([sum(a * b for a, b in zip(w, v)) for v in G], [sum(a * b for a, b in zip(w, v)) for v in W])
    print(f"{m:7} right {len(G)}, wrong {len(W)} | P + J {f((1, 1, 0)):.3f} | P + J + X {f((1, 1, 1)):.3f} | P + X instead of J {f((1, 0, 1)):.3f} | P + mean of J and X {f((1, .5, .5)):.3f} | J alone {f((0, 1, 0)):.3f} | X alone {f((0, 0, 1)):.3f}"); base[m] = f((1, 1, 1)) - f((1, 1, 0))
d = list(base.values()); print(f"P + J + X against P + J: labelled {d[0]:+.3f}, practice {d[1]:+.3f}, mean {sum(d) / 2:+.3f} ->", "PASSED the first condition" if sum(d) / 2 >= 0.02 and min(d) >= -0.01 else "failed the first condition")
