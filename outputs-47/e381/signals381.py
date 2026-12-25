"""E381 (b): grades -> evidence. For every comparison the mean grade of both results over criteria, orders and answers; G = tanh((logit(new) - logit(old)) / 2), so that the log-odds of the decision step are the difference of the logits. Fields: grade (all three criteria), grade_text, grade_author, grade_calls, grade_mean (mean of G and J).
Usage: signals381.py MODE BASE_TAG OUT_TAG FILE. Prints how well each one separates right from wrong other results, and how many tasks are right if the result with the best mean grade is taken. Written with Claude."""
import json, math, os, sys
MODE, BASE, OUT, FILE = sys.argv[1:5]; H_ = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H_); FILE = os.path.abspath(FILE); C_ = f"{O7}/v89nb/cache"; comp = json.load(open(f"{C_}/comp_{MODE}{BASE}.json")); src = json.load(open(f"{C_}/comp_{MODE}_{'x' if MODE == 'short2' else 'n92'}.json"))
S, low, n = {}, 0, 0
for r in map(json.loads, open(FILE)):
    m, t, num, order, crit = r["id"].split("|")
    if m != MODE: continue
    for a, b, share in r["g"]:
        n += 1; low += share < .5
        if a is None or b is None: continue
        S.setdefault(f"{t}|{num}", {}).setdefault(crit, {}).setdefault(order, []).append((b, a) if order == "old first" else (a, b))  # (new, old)
mean_ = lambda v: sum(v) / len(v); logit = lambda p: math.log(min(max(p, .02), .98) / (1 - min(max(p, .02), .98)))
def pair(d, crits):
    v = [x for c in crits for x in [d[c]["old first"], d[c]["new first"]]]; return mean_([mean_([p[0] for p in x]) for x in v]), mean_([mean_([p[1] for p in x]) for x in v])
CR = ("text", "author", "calls"); name_ = lambda k, c: (k.split("|")[0], c["new"], c["old"]); full = lambda d: all(c in d and len(d[c]) == 2 for c in CR); by = {name_(k, src[k]): {"grade": pair(d, CR), **{f"grade_{c}": pair(d, (c,)) for c in CR}} for k, d in S.items() if k in src and full(d)}; hit = 0
for k, c in comp.items():
    g = by.get(name_(k, c)); j = c["with"] if c.get("with") is not None else c.get("without")
    if not g: continue
    hit += 1; c["grades"] = g["grade"]; c.update({f: math.tanh((logit(a) - logit(b)) / 2) for f, (a, b) in g.items()}); c["grade_mean"] = None if j is None else (c["grade"] + j) / 2
f = f"{C_}/comp_{MODE}{OUT}.json"; json.dump(comp, open(f + ".new", "w")); os.replace(f + ".new", f); open(f"{C_}/duels_{MODE}{OUT}.json", "w").write("{}"); print(MODE, OUT, len(comp), "comparisons,", hit, "with grades |", n, "answers,", low, "without clear letters")
if MODE == "test": raise SystemExit
os.environ["TAG"] = "_s4"; sys.argv = ["x"]; sys.path.insert(0, f"{O7}/v89nb")
from score89 import *
KEEP = set(json.load(open(f"{O7}/e308/kept308_form.json"))); ref = lambda t: V.K(L[MODE][t]["ref"])
def auc(f, clean):
    a, b = [], []
    for k, c in comp.items():
        t = k.split("|")[0]; s = f(c)
        if s is None or c.get("grade") is None or (MODE == "short2" and t not in KEEP) or (clean and t in BE): continue
        if V.K(json.loads(c["new"])) == ref(t): a.append(s)
        elif V.K(json.loads(c["old"])) == ref(t): b.append(s)
    return f"{sum((x > y) + .5 * (x == y) for x in a for y in b) / max(1, len(a) * len(b)):.3f} ({len(a)}/{len(b)})"
FN = {"J": lambda c: signal(c, "J"), "G": lambda c: c.get("grade"), **{x: (lambda c, x=x: c.get("grade_" + x)) for x in CR}, "mean of G and J": lambda c: c.get("grade_mean"), "P": lambda c: signal(c, "P")}
for clean in ((False, True) if MODE == "orig" else (False,)): print("without the rule tasks:" if clean else "all:", {n_: auc(f_, clean) for n_, f_ in FN.items()})
T = {}
for k, c in comp.items():
    t = k.split("|")[0]
    if c.get("grades") and not (MODE == "short2" and t not in KEEP): T.setdefault(t, []).append(c)
def best(t, margin):
    old = V.K(json.loads(T[t][0]["old"])); g_old = mean_([c["grades"][1] for c in T[t]]); c = max(T[t], key=lambda c: c["grades"][0] - c["grades"][1]); return V.K(json.loads(c["new"])) if c["grades"][0] - c["grades"][1] > margin else old
now = {t for t in T if V.K(json.loads(T[t][0]["old"])) == ref(t)}
for margin in (0, .05, .1, .2, .3): r = {t for t in T if best(t, margin) == ref(t)}; print(f"tournament by grade alone, lead over the vote's answer > {margin}: {len(r)} of {len(T)} right, the vote {len(now)} (+{len(r - now)} -{len(now - r)})")
