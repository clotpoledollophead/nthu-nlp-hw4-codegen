"""E446 and E447: one more kind of evidence for the exact descriptions, by the rule written before the outputs (EXPERIMENTS.md, 12-26 17:49). Usage: eval_exact.py J8 | LX
J8 = the quick comparison answered by Qwen3-8B (weight 1); LX = tanh(mean over the three models of the difference in log-probability of the best program of both results / 8), weight 0.54 (field au_room, evidence ER).
Rule: labelled tasks in exact wording: no loss; reading list (170): at most one worse; pairs with a known result (E350, clean ones): J + X right on at least two more than J alone. Only then the changed test answers are listed (blind reading afterwards). Generative AI usage: written with help from Claude."""
import json, math, os, sys
KIND = sys.argv[1]; H9 = os.path.dirname(os.path.abspath(__file__)); O9 = os.path.dirname(H9); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{O9}/v89nb")
from score89 import *
sys.path.insert(0, f"{O9}/e350"); from same350 import same
CX = {"test": C["test"], "style": C["style"], "pairs2": json.load(open(f"{O9}/v89nb/cache/comp_pairs2_d446.json"))}; key_ = lambda v: V.K(json.loads(v)); n = {}
if KIND == "J8":
    A = {r["id"]: r["p"] for r in map(json.loads, open(os.environ.get("OUT446", f"{O9}/e446/out446_q3.jsonl")))}
    for m, D in CX.items():
        for s, field in (("with_rules", "with_q3"), ("without_rules", "without_q3")):
            got = {}
            for r in map(json.loads, open(f"{O9}/v89nb/cache/dump_{s}_{m}_d446.jsonl")):
                if r["id"] in A: k, order = r["key"].rsplit("|", 1); got.setdefault(k, {})[order] = [(p["b"] - p["a"]) * (1 if order == "old first" else -1) for p in A[r["id"]]]
            for k, v in got.items():
                if k in D and len(v) == 2: x = [y for o in v.values() for y in o]; D[k][field] = sum(x) / len(x); n[m] = n.get(m, 0) + 1
    X = "J8"
else:
    INDEX, files = json.load(open(f"{O9}/e447/index447.json")), [f for f in ("7b", "q35", "q3") if os.path.exists(f"{O9}/e447/out_{f}.jsonl")]; LL = {}; print("models:", files)
    for f in files:
        for r in map(json.loads, open(f"{O9}/e447/out_{f}.jsonl")): m, t, res, *_ = INDEX[r["id"]]; d = LL.setdefault((m, t, V.K(json.loads(res))), {}); d[f] = max(d.get(f, -1e9), r["ll"])
    for m, D in CX.items():
        for k, c in D.items():
            t = k.split("|")[0]; a, b = LL.get((m, t, key_(c["old"]))), LL.get((m, t, key_(c["new"])))
            if a and b and len(a) == len(b) == len(files): c["au_room"] = math.tanh(sum(b[f] - a[f] for f in files) / len(files) / 8); n[m] = n.get(m, 0) + 1
    X = "ER"
print("comparisons with the new evidence:", n); BASE = "J P R T G".split(); NEWK = ["J", "P", "R", "T", X, "G"]; D = L["style"]
def auc(a, b): return sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
for m in ("style",):
    R, W = [], []
    for k, c in CX[m].items():
        ref = V.K(D[k.split("|")[0]]["ref"]); a, b = key_(c["new"]) == ref, key_(c["old"]) == ref
        if a != b and signal(c, X) is not None: (R if a else W).append((signal(c, X), total(c, BASE), total(c, NEWK)))
    print("separation, labelled:", [f"{w} {auc([r[i] for r in R], [r[i] for r in W]):.3f}" for i, w in enumerate((X, "version 101", "with " + X))], f"({len(R)}/{len(W)})")
A0, r0 = exact(BASE); A1, r1 = exact(NEWK); _, s0 = labelled("style", BASE); _, s1 = labelled("style", NEWK); print(f"labelled {len(s0)} -> {len(s1)} (+ {short(s1 - s0)} | - {short(s0 - s1)}); reading list {len(r0)} -> {len(r1)} (- {short(r0 - r1)})")
P = json.load(open(f"{O9}/e350/pairs350.json")); CLEAN = json.load(open(f"{O9}/e350/pairs350_clean.json")); ok = {"J": {}, "JX": {}, X: {}}
for k, c in CX["pairs2"].items():
    t = k.split("|")[0]; a, b = same(json.loads(c["new"]), P[t]["right"]), same(json.loads(c["old"]), P[t]["right"])
    if a == b or t not in CLEAN or not same(json.loads(c["old"] if a else c["new"]), P[t]["other"]): continue
    j, x = signal(c, "J"), signal(c, X)
    if j is None or x is None: continue
    w = 1 if X == "J8" else SAME; both = SAME * lo(j) + w * lo(x)
    for name, s in (("J", j), ("JX", both), (X, x)): ok[name][t] = (s > 0) == a and s != 0
up, down = [t for t in ok["J"] if ok["JX"][t] and not ok["J"][t]], [t for t in ok["J"] if ok["J"][t] and not ok["JX"][t]]; print(f"known pairs ({len(ok['J'])} clean): J {sum(ok['J'].values())}, {X} {sum(ok[X].values())}, together {sum(ok['JX'].values())} (+ {short(up)} | - {short(down)})")
good = len(s1) >= 119 and not s0 - s1 and len(r0 - r1) <= 1 and len(up) - len(down) >= 2; ch = {t for t in set(A0) | set(A1) if V.K(A0.get(t, old[t])) != V.K(A1.get(t, old[t]))}
print(f"{len(ch)} exact test answers would differ from version 101 ->", "PASSED, read blind: " + short(ch) if good else "failed")
if good: json.dump({t: A1.get(t, old[t]) for t in ch}, open(f"{H9}/changes_{KIND}.json", "w"))
