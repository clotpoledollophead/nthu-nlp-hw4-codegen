"""E373: K = the smallest share difference over several forms of Coder-7B's plain completions (the form of step 8 and those of E368/E370/E337). A rival of a short description with K >= theta replaces the answer even if the judge is against it; everything else stays as in the present rule (all kinds of evidence have to agree, 3 : 1).
theta is chosen on the filtered practice set only (score 0.31 x right - wrong; ties: the higher one); the labelled tasks without the rule tasks and without the two examples that led to the idea are a check, a nested check shows what the choice gains on tasks that took no part in it.
Usage: agree373.py SHORT2_TAG ORIG_TAG TEST_TAG FORM [FORM ...] [test]   (forms: header page recite middle cpp pool; the test is only listed with "test", after the rules 1 to 4 are met). Written with Claude."""
import json, math, os, sys
import numpy as np
A = sys.argv[1:]; TEST = "test" in A[3:]; TAGS = dict(zip(("short2", "orig", "test"), A[:3])); FORMS = [a for a in A[3:] if a != "test"]; os.environ["TAG"] = TAGS["orig"]; sys.argv = ["x"]; HERE = os.path.dirname(os.path.abspath(__file__)); O47 = os.path.dirname(HERE); sys.path.insert(0, f"{O47}/v89nb")
from score89 import *
KEEP = set(json.load(open(f"{O47}/e308/kept308_form.json"))); JOIN = {"pool": "_s2", **{f: f"_w{f}" for f in ("page", "header", "recite", "middle", "cpp")}}; IDEA = {"MBPP/581", "MBPP/747"}; THETAS = (0.3, 0.4, 0.5, 0.6, 0.7, 0.8); W = 0.31
name = lambda k, c: (k.split("|")[0], c["new"], c["old"]); D = {}
for m, tag in TAGS.items():
    if m == "test" and not TEST: continue
    comp = json.load(open(f"{O47}/v89nb/cache/comp_{m}{tag}.json")); D[m] = {k: c for k, c in comp.items() if (m != "short2" or k.split("|")[0] in KEEP) and (m != "test" or c["own"])}
    for f in FORMS:
        other = {name(k, c): c.get("ps") for k, c in json.load(open(f"{O47}/v89nb/cache/comp_{m}{JOIN[f]}.json")).items()}
        for k, c in D[m].items(): c[f"m_{f}"] = other.get(name(k, c))
    for c in D[m].values(): v = [signal(c, "P")] + [c[f"m_{f}"] for f in FORMS]; c["K"] = None if any(x is None for x in v) else min(v)
    print(m, tag, len(D[m]), "comparisons,", sum(c["K"] is not None for c in D[m].values()), "with all forms")
def changes(m, theta):
    """{task: (new result, by agreement?)}: the present rule first (sum of the log-odds, every kind positive), then the rivals with K >= theta."""
    best = {}
    for k, c in D[m].items():
        p, j, t = signal(c, "P"), signal(c, "J"), signal(c, "T"); tid = k.split("|")[0]
        if j is None or p is None or p <= 0 or j <= 0 or t is None or t <= 0: continue
        e = (lo(p) + SAME * (lo(j) + lo(t))) * 3 / (1 + 2 * SAME)
        if e >= math.log(3) and e > best.get(tid, (-9,))[0]: best[tid] = (e, c, False)
    if theta is not None:
        strong = {}
        for k, c in D[m].items():
            tid = k.split("|")[0]
            if tid not in best and c["K"] is not None and c["K"] >= theta and c["K"] > strong.get(tid, (-9,))[0]: strong[tid] = (c["K"], c, True)
        best.update(strong)
    return best
def outcome(m, theta):
    """The changes that only the agreement brings: 1 right, -1 wrong, 0 both wrong."""
    r = {}
    for t, (_, c, extra) in changes(m, theta).items():
        if extra: ref = V.K(L[m][t]["ref"]); r[t] = 1 if V.K(json.loads(c["new"])) == ref else -1 if V.K(json.loads(c["old"])) == ref else 0
    return r
f = lambda d, v: sum(x == v for x in d.values()); s = lambda d: W * f(d, 1) - f(d, -1); P = {x: outcome("short2", x) for x in THETAS}; Q = {x: outcome("orig", x) for x in THETAS}; words = lambda d: " ".join(sorted((("+" if x > 0 else "-" if x < 0 else "o") + t[5:] + ("r" if t in BE else "") for t, x in d.items()), key=lambda x: ("+-o".index(x[0]), x)))
for m in ("short2", "orig"):
    b = {t: V.K(json.loads(c["new"])) == V.K(L[m][t]["ref"]) for t, (_, c, _) in changes(m, None).items()}; print(m, "present rule: right", sum(b.values()), "of", len(b), "changes")
for x in THETAS: clean = {t: v for t, v in Q[x].items() if t not in BE and t not in IDEA}; print(f"K >= {x}: practice +{f(P[x], 1)} -{f(P[x], -1)} o{f(P[x], 0)} (score {s(P[x]):+.2f}) | labelled without rule tasks and the two examples +{f(clean, 1)} -{f(clean, -1)} | all labelled: {words(Q[x])}")
pick = lambda T: max(THETAS, key=lambda x: (round(W * sum(P[x].get(t, 0) > 0 for t in T) - sum(P[x].get(t, 0) < 0 for t in T), 6), x)); tasks = sorted(KEEP); best = pick(tasks); gain = []
for seed in range(20):
    parts = np.random.RandomState(seed).permutation(len(tasks)) % 5; g = 0
    for p in range(5): x = pick([t for t, q in zip(tasks, parts) if q != p]); left = [P[x].get(t, 0) for t, q in zip(tasks, parts) if q == p]; g += W * sum(v > 0 for v in left) - sum(v < 0 for v in left)
    gain.append(g)
clean = {t: v for t, v in Q[best].items() if t not in BE and t not in IDEA}; print("chosen: K >=", best, "| practice:", words(P[best])); print(f"rule 2 (at least 3 right, right >= 4 x wrong): {f(P[best], 1) >= 3 and f(P[best], 1) >= 4 * f(P[best], -1)} | rule 3 (labelled, right >= wrong): {f(clean, 1) >= f(clean, -1)} | rule 4 (nested score > 0): {np.mean(gain) > 0} ({np.mean(gain):+.2f}, sd {np.std(gain):.2f})")
if TEST: now, new = changes("test", None), changes("test", best); print("test, present rule:", " ".join(sorted((t[5:] for t in now), key=int)), "| only by agreement:", " ".join(sorted((t[5:] for t, x in new.items() if x[2]), key=int)))
