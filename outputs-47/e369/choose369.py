"""E369: rule for the short descriptions as a plain sum of log-odds with the notebook's fixed weights (Qwen3.5-9B's kinds of evidence 0.54 each, the plain completions 1, scaled back to the number of kinds), with or without the demand that every kind agrees ("U"). All candidates are listed here; the best one on the filtered practice set
plus the labelled tasks without the rule tasks is taken; a nested check (5 parts of the tasks of both sets, 20 shuffles) shows what this procedure gains on tasks that took no part in the choice. The test takes no part; its changes are only listed.
Evidence: J, EP (with precedents), T (slower look, where it was asked), M = plain completions: P (step 8) alone or its mean with E337 (ps) and the tutorial pages of E368 (page, header, recite).
J0: the comparison without the sentence (E377, Qwen3.5-9B, weight 0.54).
J8, EP8, M8: the quick comparison of Qwen3-8B (E344) without and with precedents and their mean, another model, so weight 1, at most one of them in a rule.
I35, I7: the given calls after the programs of the two results (E379; Qwen3.5-9B weight 0.54, Coder-7B weight 1). ER, ES: which of the two functions did the author write (E333, Qwen3.5-9B, weight 0.54). ER8, ER7: the same question to Qwen3-8B / Coder-7B (E385, weight 1). Env JFIELD=look or formcheck: this verdict takes the place of J wherever it was asked.
Env MEAN=1: the plain evidence is fixed to the mean of P and all named forms (rule 2b of E368/E370, the evidence of version 95), also in the present rule, so only the other kinds of evidence are chosen.
Env DROP="838 143 ...": practice tasks to leave out because their label (version 89's answer to the exact description) is doubtful: another answer in version 95, or shown to be wrong by exhaustive counting.
Usage: choose369.py SHORT2_TAG ORIG_TAG TEST_TAG [pool] [page] [header] [recite] [middle] [cpp] [J8] [EP8] [M8] [J0]   (the further names: join comp_MODE{_s2 for pool, _wpage, _wheader, _wrecite}.json, field ps). Written with Claude."""
import itertools, json, math, os, sys
import numpy as np
A = sys.argv[1:]; TAGS = dict(zip(("short2", "orig", "test"), A[:3])); SECOND = [a for a in A[3:] if a in ("J8", "EP8", "M8", "I7", "ER8", "ER7")]; EXTRA = SECOND + [a for a in A[3:] if a in ("J0", "I35", "JI", "FC", "ER", "ES")]; MORE = [a for a in A[3:] if a not in EXTRA]; os.environ["TAG"] = TAGS["orig"]; sys.argv = ["x"]; H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); sys.path.insert(0, f"{O}/v89nb")
from score89 import *
KEEP = set(json.load(open(f"{O}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in os.environ.get("DROP", "").split()}; JOIN = {"pool": "_s2", "page": "_wpage", "header": "_wheader", "recite": "_wrecite", "middle": "_wmiddle", "cpp": "_wcpp"}
name = lambda k, c: (k.split("|")[0], c["new"], c["old"]); D = {}
for m, tag in TAGS.items():
    comp = json.load(open(f"{O}/v89nb/cache/comp_{m}{tag}.json")); D[m] = {k: c for k, c in comp.items() if (m != "short2" or k.split("|")[0] in KEEP) and (m != "test" or c["own"])}
    if os.environ.get("JFIELD"):
        for c in D[m].values():
            if c.get(os.environ["JFIELD"]) is not None: c["with"], c["without"] = c[os.environ["JFIELD"]], None
    for f in MORE:
        p = f"{O}/v89nb/cache/comp_{m}{JOIN[f]}.json"; other = {name(k, c): c.get("ps") for k, c in json.load(open(p)).items()} if os.path.exists(p) else {}
        for k, c in D[m].items(): c[f"m_{f}"] = other.get(name(k, c))
    print(m, tag, len(D[m]), "comparisons;", {f: sum(c.get(f"m_{f}") is not None for c in D[m].values()) for f in MORE})
FORMS = [("P",)] + [("P", f) for f in MORE] + ([("P", *[f for f in MORE if f != "pool"])] if len([f for f in MORE if f != "pool"]) > 1 else []) + ([("P", *MORE)] if len(MORE) > 1 else []); FORMS = list(dict.fromkeys(FORMS)); FORMS = FORMS[-1:] if os.environ.get("MEAN") else FORMS
def memory(c, form):
    v = [signal(c, "P") if f == "P" else c.get(f"m_{f}") for f in form]; return None if any(x is None for x in v) else sum(v) / len(v)
CAND = [(form, kinds, lim, u) for form in FORMS for kinds in [k + x for x in [()] + [(e,) for e in EXTRA] for k in (("J",), ("J", "T"), ("J", "EP"), ("J", "EP", "T"))] for lim in (3, 6, 10, 20) for u in (True, False)]; NOW = (FORMS[0], ("J", "T"), 3, True)
def changes(m, cand):
    """{task: new result} for one rule."""
    form, kinds, lim, u = cand; best = {}
    for k, c in D[m].items():
        p = memory(c, form); s = {x: signal(c, x) for x in kinds}
        if p is None or s["J"] is None: continue
        if u and (p <= 0 or any(v is None or v <= 0 for v in s.values())): continue
        got = [v for x, v in s.items() if v is not None and x not in SECOND]; other = [v for x, v in s.items() if v is not None and x in SECOND]; e = (lo(p) + sum(map(lo, other)) + SAME * sum(map(lo, got))) * (1 + len(other) + len(got)) / (1 + len(other) + SAME * len(got)); t = k.split("|")[0]  # scaled back to the number of kinds, as in the notebook
        if e >= math.log(lim) and e > best.get(t, (-9,))[0]: best[t] = (e, c)
    return {t: c for t, (e, c) in best.items()}
def outcome(m, cand):
    r = {}
    for t, c in changes(m, cand).items(): ref = V.K(L[m][t]["ref"]); r[t] = 1 if V.K(json.loads(c["new"])) == ref else -1 if V.K(json.loads(c["old"])) == ref else 0
    return r
OUT = {c: {m: outcome(m, c) for m in ("short2", "orig")} for c in CAND}; tasks = [("short2", t) for t in sorted(KEEP)] + [("orig", t) for t in sorted(L["orig"]) if t not in BE]
X = np.array([[OUT[c][m].get(t, 0) for m, t in tasks] for c in CAND], float); RIGHT = X > 0
W = float(os.environ.get("PRIOR", 0.31)); X = np.where(RIGHT, W * X, X)  # on the test the vote is right much more often: another candidate is right in 9% of the disputed short descriptions instead of 24% (estimate of E346), odds ratio 0.31; so a right change counts 0.31 and a wrong one 1
size = np.array([len(c[0]) + len(c[1]) for c in CAND]); now = CAND.index(NOW); order = np.lexsort((np.array([c[3] is False for c in CAND]), -np.array([c[2] for c in CAND]), size))  # ties: fewer kinds, higher threshold, with the demand
def pick(cols):
    v = X[:, cols].sum(1); best = v.max(); return next(i for i in order if v[i] > best - 1e-9)
def show(i):
    form, kinds, lim, u = CAND[i]; r = {m: OUT[CAND[i]][m] for m in OUT[CAND[i]]}; f = lambda d, v: sum(x == v for x in d.values()); clean = {t: x for t, x in r["orig"].items() if t not in BE}; rule = {t: x for t, x in r["orig"].items() if t in BE}
    return f"{'+'.join(form):28} {' '.join(kinds):7} {lim:2}:1 {'all agree' if u else 'sum only '} | practice +{f(r['short2'], 1)} -{f(r['short2'], -1)} | labelled +{f(clean, 1)} -{f(clean, -1)} (rule tasks +{f(rule, 1)} -{f(rule, -1)}) | net {(RIGHT[i] * 1.0).sum() - (X[i] < 0).sum():+.0f}, with the test's share {X[i].sum():+.2f} | test {len(changes('test', CAND[i]))}"
print("now:", show(now)); print("rule 2b, the present rule with the mean of all forms:", show(CAND.index((FORMS[-1], ("J", "T"), 3, True)))); print("the best rules:")
for i in sorted(range(len(CAND)), key=lambda i: (-round(X[i].sum(), 6), size[i], -CAND[i][2]))[:16]: print("  ", show(i))
gain, base, seen = [], [], {}
for s in range(20):
    parts = np.random.RandomState(s).permutation(len(tasks)) % 5; g = 0
    for p in range(5): i = pick(parts != p); g += X[i, parts == p].sum(); seen[CAND[i]] = seen.get(CAND[i], 0) + 1
    gain.append(g)
i = pick(np.ones(len(tasks), bool)); print("chosen:", show(i)); print(f"nested: the procedure gains {np.mean(gain):.2f} (sd over shuffles {np.std(gain):.2f}) on left-out tasks, the present rule {X[now].sum():.2f}; chosen in the parts:", ", ".join(f"{'+'.join(c[0])} {' '.join(c[1])} {c[2]}:1 {'U' if c[3] else 'sum'} {n}x" for c, n in sorted(seen.items(), key=lambda x: -x[1])[:5]))
w = lambda i, m: " ".join(sorted((("+" if x > 0 else "-" if x < 0 else "o") + t[5:] + ("r" if t in BE else "") for t, x in OUT[CAND[i]][m].items()), key=lambda x: ("+-o".index(x[0]), x))); print("   practice:", w(i, "short2")); print("   labelled:", w(i, "orig"))
a, b = changes("test", CAND[i]), changes("test", NOW); print("   test, now:", " ".join(sorted((t[5:] for t in b), key=int)), "| with the chosen rule:", " ".join(sorted((t[5:] + ("" if t in b and V.K(json.loads(b[t]["new"])) == V.K(json.loads(c["new"])) else "*") for t, c in a.items()), key=lambda x: int(x.strip("*")))))
