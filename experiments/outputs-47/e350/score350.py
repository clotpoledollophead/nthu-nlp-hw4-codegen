"""E350, step 3: compares versions of the judge and decision rules on the practice set for exact descriptions ("exact2": the right result is that of the program for which the sentence was written). For every tag: how well each kind of evidence separates right from wrong other
results (comparisons with exactly one right result), and how many answers a rule changes for the better or the worse. With two or more tags: difference to the first tag on the same comparisons (bootstrap over tasks). "fit": learned weights, always judged on left-out tasks.
"apply": what the learned rule changes on the exact test descriptions (prior correction as in E346). Usage: score350.py TAG [TAG ...] [fit] [apply "KINDS" LIM TESTTAG]; SET=style: the same for the labelled exact descriptions (self-test). Written with Claude."""
import json, math, os, sys
import numpy as np
ARG = sys.argv[1:]; H350 = os.path.dirname(os.path.abspath(__file__)); TAGS = [a for a in ARG if a.startswith("_")]; SET = os.environ.get("SET", "exact2"); APPLY = ARG[ARG.index("apply") + 1:ARG.index("apply") + 4] if "apply" in ARG else None
if APPLY and APPLY[2] in TAGS and TAGS.count(APPLY[2]) == 1 and ARG.index(APPLY[2]) > ARG.index("apply"): TAGS.remove(APPLY[2])
os.environ["TAG"] = APPLY[2] if APPLY else "_n92"; sys.argv = ["x"]; sys.path[:0] = [f"{H350}/../v89nb", f"{H350}/../e309"]
import score89 as Q; from score89 import *
F = f"{H350}/../v89nb/cache"; X = {t: json.load(open(f"{F}/comp_{SET}{t}.json")) for t in TAGS}; sys.path.insert(0, H350); from same350 import same
fl = lambda v: float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and abs(v) < 1e300 else [fl(x) for x in v] if isinstance(v, list) else {k: fl(x) for k, x in v.items()} if isinstance(v, dict) else v; ok_ = lambda t, a: same(a, L[SET][t]["ref"])
VOTE = {t: ok_(t, x["answer"]) for t, x in L[SET].items()}
SHOW = ("J", "JW", "W", "F", "P", "R", "T", "Tr", "Tn", "C", "C7", "C3", "C35", "JM", "J8", "T8"); RULES = ["J P R T U G", "JW P R Tr U G", "J P R T U", "J P R U G", "J P U G", "J R T U G"]; DU[SET] = {}
def single(C_, k):
    """{comparison (task, new result): (signal, is the new result right)} where exactly one result is right."""
    out = {}
    for key_, c in C_.items():
        t = key_.split("|")[0]; a, b = ok_(t, json.loads(c["new"])), ok_(t, json.loads(c["old"]))
        s = total(c, k.split()) if " " in k else signal(c, k)
        if a != b and s is not None: out[t, c["new"]] = (s, a)
    return out
def auc(d):
    a, b = np.array([s for s, y in d if y]), np.array([s for s, y in d if not y]); return float(((a[:, None] > b[None]) + 0.5 * (a[:, None] == b[None])).mean()) if len(a) and len(b) else float("nan")
def moves(C_, kinds, lim):
    Q.C[SET] = C_; A = answers(SET, kinds.split(), None, math.log(lim))[0]; r = {t: (ok_(t, a), VOTE[t]) for t, a in A.items()}; return {t for t, (a, b) in r.items() if a and not b}, {t for t, (a, b) in r.items() if b and not a}, {t for t, (a, b) in r.items() if a == b}
def boot(a, b, n=1000):
    """95 % range of the difference in separation, tasks drawn with replacement."""
    ks = sorted(set(a) & set(b)); T_ = sorted({k[0] for k in ks}); by = {t: [k for k in ks if k[0] == t] for t in T_}; rng = np.random.RandomState(0); D = []
    for _ in range(n): use = [k for i in rng.randint(0, len(T_), len(T_)) for k in by[T_[i]]]; D.append(auc([b[k] for k in use]) - auc([a[k] for k in use]))
    return auc([b[k] for k in ks]) - auc([a[k] for k in ks]), *np.nanpercentile(D, (2.5, 97.5)), len(ks)
c0 = X[TAGS[0]]; T_ = {k.split("|")[0] for k in c0}; right = {t for t in T_ if any(ok_(t, json.loads(c["new"])) for k, c in c0.items() if k.split("|")[0] == t)}
print(f"{SET}: {len(L[SET])} tasks, vote right {sum(VOTE.values())}, disputed {len(T_)} (vote right {sum(VOTE[t] for t in T_)}, another result right {len(right)}); comparisons {len(c0)}")
S1 = {t: {k: single(C_, k) for k in SHOW + tuple(RULES[0:1] + ["J P R T", "J P R", "J T"])} for t, C_ in X.items()}
for t in TAGS: print(f"{t:8} separation:", "  ".join(f"{k} {auc(list(d.values())):.3f} ({sum(y for _, y in d.values())}/{sum(not y for _, y in d.values())})" for k, d in S1[t].items() if d))
for t in TAGS[1:]:
    print(f"{t} against {TAGS[0]}:", "  ".join(f"{k} {d:+.3f} [{lo_:+.3f}, {hi:+.3f}]" for k in ("J", "JW", "F", "R", "T", "Tr", "J P R T U G") if S1[t][k] and S1[TAGS[0]][k] for d, lo_, hi, n in [boot(S1[TAGS[0]][k], S1[t][k])]))
print("right / wrong / other changes at odds 2, 3, 5, 8:")
for t in TAGS:
    for r in RULES: print(f"  {t:8} {r:14}", "   ".join("{}/{}/{} net {:+d}".format(len(a), len(b), len(o), len(a) - len(b)) for l in (2, 3, 5, 8) for a, b, o in [moves(X[t], r, l)]))
if "fit" in ARG or APPLY:
    os.environ["ALL"] = "1"; sys.argv = ["x", os.environ["TAG"]]; import fit309 as F9; F9.L[SET] = L[SET]
    FEAT = ["J P R T", "J P R T C", "J P R", "J P R T C7", "J P R T C7 C3 C35"]; prior = lambda ks: np.array([0.0] + [0.0 if k[0] == "C" else 0.5 for k in ks])
    if "fit" in ARG:
        for t in TAGS:
            F9.SETS[SET] = X[t]
            for f in FEAT:
                ks = f.split(); R, w = F9.cross(SET, ks, 1.0, prior(ks), (0.5, 0.65, 0.75, 0.9), rounds=10); print(f"  {t:8} learned {f:18}", "   ".join(f">={l}: {a:.1f}/{b:.1f}/{c:.1f} net {a - b:+.1f}" for l, (a, b, c) in R.items()), " weights", " ".join(f"{k} {v:+.2f}" for k, v in zip(["const"] + ks, w)))
    if APPLY:
        ks, lim = APPLY[0].split(), float(APPLY[1]); F9.SETS[SET] = X[TAGS[0]]; D = F9.tasks(SET, ks); w = F9.fit(D, 1.0, prior(ks)); G = {}
        for k, c in C["test"].items():
            if not c["own"]: G.setdefault(k.split("|")[0], []).append((k, c))
        X_ = {t: np.array([F9.feats(c, ks) for _, c in v]) for t, v in G.items()}; rate = lambda A, a: float(np.mean([(lambda e: e.sum() / (1 + e.sum()))(np.exp(np.clip(x @ w + a, -30, 30))) for x in A])); p0 = p1 = rate([x for _, x, y in D if y is not None], 0.0); add = 0.0
        for _ in range(500): add = math.log(p1 / (1 - p1)) - math.log(p0 / (1 - p0)); p1 = min(.98, max(.005, rate(X_.values(), add)))
        def pick(x): s = np.concatenate([[0.0], x @ w + add]); p = np.exp(s - s.max()); p /= p.sum(); i = int(p.argmax()); return i if i and p[i] >= lim else 0
        new = {t: json.loads(v[i - 1][1]["new"]) for t, v in G.items() if (i := pick(X_[t]))}; now = {t for t in READ if V.K(new.get(t, old[t])) in OK[t]}; kn = [t for t in KN if t in new]; v85 = lambda t: V.K(V.V85[t])
        print(f"other results right: practice {p0:.2f}, exact test descriptions {p1:.2f} (log-odds {add:+.2f}); weights {' '.join(f'{x:+.2f}' for x in w)}\n  {len(new)} replaced, reading {len(base)} -> {len(now)} (+ {short(now - base)} | - {short(base - now)}), affected: V85's {short(t for t in kn if V.K(new[t]) == v85(t))}, other {short(t for t in kn if V.K(new[t]) != v85(t))}")
