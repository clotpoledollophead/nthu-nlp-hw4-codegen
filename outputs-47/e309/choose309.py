"""E308/E309/E333: which decision rule for the short descriptions? All candidates were listed before the practice set had results. Hand-set rules (log-odds added) and learned weights (conditional logit of fit309.py, always judged on left-out tasks of the
practice set) are compared on the practice set (label = version 89's answer for the exact description of the same task); the winner must also hold on the labelled short descriptions without the tasks behind the rule examples.
Pass: at least 5 more net right changes than version 91's rule U on the practice set, right changes >= 3 x wrong ones, labelled >= 87 with at most one task worse. Most net right changes win; ties: fewer kinds, then hand-set.
Later additions, also before any result: EP = the judge with precedents (E338); env PVAR=PS|PA|..., JVAR=JM and EVAR=EN put another variant in the place of P, J or EP in all candidates (E337, E336, E343, only if the variant has passed its own rule); nested = how much the whole
procedure "take the best candidate" gains on tasks that took no part in the choice (5 parts, 20 shuffles; it must be >= 3 more than rule U).
12-24 19:31, before any result: C7 = Coder-7B's programs of step 1 alone (separation 0.880 on the labelled short descriptions without the rule tasks, J 0.869, P 0.853) and A7 = its programs written "as the author most probably wrote it" (E349, only if they exist on the practice set).
E346, also before any result: outside the practice set, learned rules are always used with the prior correction (function prior_shift).
12-24 23:46, before any answer of the judge: env KEPT308=kept308_form.json = only the practice tasks without forms that the test's own short descriptions practically never have (filter308.py); this is the main set, all 240 tasks are the second check.
Usage: choose309.py TAG_SHORT2 TAG_LABELLED [nested] [apply KINDS LIM]   apply: what the learned rule (trained on the practice set) would change on the short test descriptions (tag TAG_LABELLED). SELFTEST=1: the labelled tasks play both roles. Written with Claude."""
import json, math, os, sys
import numpy as np
from collections import Counter
ARGS309 = sys.argv[1:]; T2, TL = ARGS309[:2]; sys.argv = ["x", TL, T2]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit309 import *
import fit309 as F9
if os.environ.get("SELFTEST"): SETS["short2"] = SETS["orig"]; L["short2"] = L["orig"]
KEEP = {k.split("|")[0] for k in SETS["short2"]}; KEPT = set(json.load(open(f"{F9.H9}/../e308/{os.environ.get('KEPT308', 'kept308.json')}"))) if not os.environ.get("SELFTEST") else set(L["orig"])
C["short2"] = SETS["short2"]; DU["short2"] = {}; L["short2"] = {t: x for t, x in L["short2"].items() if t in KEPT}
have = {k: sum(signal(c, k) is not None for c in SETS["short2"].values()) for k in ("J", "P", "C", "T", "ER", "ES", "ET", "E", "EP", "EN", "PS", "JM", "XJ", "J8", "EP8", "M8", "H", "P35", "P3", "C7", "C3", "C35", "A7", "A35", "TP")}
print("practice set:", len(L["short2"]), "tasks,", len(KEEP), "disputed,", len(SETS["short2"]), "comparisons; signals there:", {k: n for k, n in have.items() if n})
y0 = tasks("short2", "J"); print("answer of the vote right:", sum(V.K(x["answer"]) == V.K(x["ref"]) for x in L["short2"].values()), "of", len(L["short2"]), "| disputed: vote right", sum(y == 0 for *_, y in y0), ", another result right", sum(bool(y) for *_, y in y0), ", none right", sum(y is None for *_, y in y0))
HAND = ["J P T U", "J P", "J P T", "J P C", "J P ER", "J P ES", "J P E", "J P ER ES", "J P T ER", "J P T ES", "P ER", "P ES", "J P EP", "J P T EP", "P EP", "J P J8", "J P T J8", "J P M8", "J P EP M8", "J P T EP M8", "J P C7", "J P C7 T", "J P C7 EP", "J P A7", "J P T A7", "J P EP A7", "J P TP", "J P T TP", "J P EP TP"]
LEARNED = ["J P", "J P T", "J P C", "J P C T", "J P ER", "J P ES", "J P T ER", "J P T ES", "J P C T ER ES", "J P P35 P3", "J P C7 C3 C35", "J P T C7 C3 C35 P35 P3 ER ES", "J P EP", "J P T EP", "J P J8", "J P EP M8", "J P T EP M8", "J P C7", "J P C7 T", "J P C7 EP", "J P T C7 EP", "J P A7", "J P EP A7", "J P TP", "J P EP TP", "J P C7 TP"]
VAR = {"P": os.environ.get("PVAR", "P"), "J": os.environ.get("JVAR", "J"), "EP": os.environ.get("EVAR", "EP")}; SAME_ = {"P": "P", "J": "J", "EP": "EP"}; HAND, LEARNED = ([HAND[0]] * (VAR != SAME_) + [" ".join(VAR.get(k, k) for k in x.split()) for x in N_] for N_ in (HAND, LEARNED)); HAND = list(dict.fromkeys(HAND)); LEARNED = list(dict.fromkeys(LEARNED[1:] if VAR != SAME_ else LEARNED))
ok = lambda ks: all(have.get(k, 1) for k in ks if k != "U")
def hand(m, ks, drop=()):
    a, b = labelled(m, ks); a, b = a - set(drop), b - set(drop); n = set(answers(m, ks)[0]) - set(drop); return len(b - a), len(a - b), len(n - (b - a) - (a - b)), len(b)
def moved(x, w, lim, add):
    """Like decide(), with the log-odds of all other results moved by add."""
    s = np.concatenate([[0.0], x @ w + add]); p = np.exp(s - s.max()); p /= p.sum(); i = int(p.argmax()); return i if i and p[i] >= lim else 0
def prior_shift(m, ks, w, drop=()):
    """E346: the practice set consists of descriptions that somebody found necessary to make precise, so step 6 is wrong more often there than on real short descriptions. EM of Saerens et al. (2002): without any label, the share of tasks with another right result is
    estimated on the new tasks, and the log-odds of the other results are moved by the change of this share."""
    rate = lambda X, a: float(np.mean([(lambda e: e.sum() / (1 + e.sum()))(np.exp(np.clip(x @ w + a, -30, 30))) for x in X])); A = [x for _, x, y in tasks("short2", ks) if y is not None]; B = [x for t, x, _ in tasks(m, ks) if t not in drop]; p0 = p1 = rate(A, 0.0)
    for _ in range(500):
        a = math.log(p1 / (1 - p1)) - math.log(p0 / (1 - p0)); new = min(.98, max(.005, rate(B, a)))
        if abs(new - p1) < 1e-7: break
        p1 = new
    return a, p0, p1
def learned_on(m, w, ks, lim, drop=(), add=0.0):
    r = [0, 0, 0]
    for t, x, y in tasks(m, ks):
        if t in drop: continue
        i = moved(x, w, lim, add)
        if i: r[0 if y == i else 1 if y == 0 else 2] += 1
    return r
rows = []; base_ = None
for s in HAND:
    ks = s.split()
    if not ok(ks): continue
    a, b, c, _ = hand("short2", ks); x, y, z, n = hand("orig", ks, BE); rows.append((a - b, -len(ks), 1, "set by hand  " + s, a, b, c, n, y, "")); base_ = a - b if s == "J P T U" else base_
for s in LEARNED:
    ks = s.split()
    if not ok(ks): continue
    prior = np.array([0.0] + [0.0 if k[0] == "C" else 0.5 for k in ks]); R, w = cross("short2", ks, 1.0, prior, (0.5, 0.65, 0.75, 0.9)); w = fit(tasks("short2", ks), 1.0, prior)
    good = [(a - b, l) for l, (a, b, c) in R.items() if a >= 3 * b] or [(a - b, l) for l, (a, b, c) in R.items()]; net, l = max(good); a, b, c = R[l]
    x0, y0_, _ = learned_on("orig", w, ks, l, BE); add, p0, p1 = prior_shift("orig", ks, w, BE); x, y, z = learned_on("orig", w, ks, l, BE, add); n0 = len(labelled("orig", ["J"])[0] - set(BE)); rows.append((a - b, -len(ks), 0, f"learned >={l} {s}", a, b, c, n0 + x - y, y, f"[without the correction {n0 + x0 - y0_}, {y0_}; share of other right results {p0:.2f} -> {p1:.2f}, log-odds {add:+.2f}] " + " ".join(f"{k}{v:+.2f}" for k, v in zip(["const"] + ks, w))))
print(f"{'rule':44} practice: right wrong other  net | labelled short, clean: right, worse | pass?")
for net, _, _, name, a, b, c, n, worse, w in sorted(rows, reverse=True): print(f"{name:44} {a:15.1f} {b:5.1f} {c:5.1f} {net:5.1f} | {n:22} {worse:6} | {'PASS' if base_ is not None and net >= base_ + 5 and a >= 3 * b and n >= 87 and worse <= 1 else '-'} {w}")
if "nested" in ARGS309:
    use_h = [x for x in HAND if ok(x.split())]; use_l = [x for x in LEARNED if ok(x.split())]; T_ = sorted(KEEP, key=lambda t: int(t[5:])); ref = {t: V.K(L["short2"][t]["ref"]) for t in T_}; vote = {t: V.K(L["short2"][t]["answer"]) for t in T_}; gain = lambda t, a: (a == ref[t]) - (vote[t] == ref[t])  # +1 right change, -1 wrong change, 0 neither
    HG = {x: {t: gain(t, V.K(a)) for t, a in answers("short2", x.split())[0].items()} for x in use_h}; DT = {x: {t: (f, y) for t, f, y in tasks("short2", x.split())} for x in use_l}; PR = {x: np.array([0.0] + [0.0 if k[0] == "C" else 0.5 for k in x.split()]) for x in use_l}
    def net(D, ts): v = [D.get(t, 0) for t in ts]; return sum(v), v.count(1), v.count(-1)
    def learned(x, train, test, lim): w = fit([(t, *DT[x][t]) for t in train], 1.0, PR[x]); return {t: ((1 if DT[x][t][1] == i else -1 if DT[x][t][1] == 0 else 0) if (i := decide(DT[x][t][0], w, lim)) else 0) for t in test}
    total_, base_n, picks = [], [], Counter()
    for r in range(int(os.environ.get("ROUNDS", 20))):
        o = np.random.RandomState(100 + r).permutation(len(T_)); got = 0
        for f in range(5):
            test = [T_[i] for i in o[f::5]]; train = [t for t in T_ if t not in set(test)]; u = net(HG[use_h[0]], train)[0]; best = (u + 4, 0, None)
            for x in use_h:
                n_, a, b = net(HG[x], train)
                if a >= 3 * b and (n_, -len(x.split())) > best[:2]: best = (n_, -len(x.split()), (x, None))
            for x in use_l:
                inner = {l: {} for l in (0.5, 0.65, 0.75, 0.9)}
                for q in range(5):
                    out_ = train[q::5]; rest = [t for t in train if t not in set(out_)]
                    for l in inner: inner[l].update(learned(x, rest, out_, l))
                for l, D_ in inner.items():
                    n_, a, b = net(D_, train)
                    if a >= 3 * b and (n_, -len(x.split()) - .5) > best[:2]: best = (n_, -len(x.split()) - .5, (x, l))
            rule = best[2] or (use_h[0], None); picks[f"{rule[0]}{'' if rule[1] is None else f' learned >={rule[1]}'}"] += 1
            got += net(HG[rule[0]] if rule[1] is None else learned(rule[0], train, test, rule[1]), test)[0]
        total_.append(got); base_n.append(net(HG[use_h[0]], T_)[0])
    print(f"nested: the whole procedure gains {np.mean(total_):.1f} (sd over shuffles {np.std(total_):.1f}), rule U gains {np.mean(base_n):.1f} -> {'PASS' if np.mean(total_) >= np.mean(base_n) + 3 else 'keep U'}; chosen: {dict(picks.most_common(6))}")
if "apply" in ARGS309:
    ks, lim = ARGS309[ARGS309.index("apply") + 1].split(), float(ARGS309[ARGS309.index("apply") + 2]); prior = np.array([0.0] + [0.0 if k[0] == "C" else 0.5 for k in ks]); w = fit(tasks("short2", ks), 1.0, prior); G = {}
    for k, c in C["test"].items():
        if c["own"]: G.setdefault(k.split("|")[0], []).append((k, c))
    X_ = {t: np.array([feats(c, ks) for _, c in v]) for t, v in G.items()}; rate = lambda D, a: float(np.mean([(lambda e: e.sum() / (1 + e.sum()))(np.exp(np.clip(x @ w + a, -30, 30))) for x in D])); p0 = p1 = rate([x for _, x, y in tasks("short2", ks) if y is not None], 0.0); add = 0.0
    for _ in range(500): add = math.log(p1 / (1 - p1)) - math.log(p0 / (1 - p0)); p1 = min(.98, max(.005, rate(X_.values(), add)))
    out = {t: v[i - 1][0] for t, v in G.items() if (i := moved(X_[t], w, lim, add))}; print(f"share of other right results: practice set {p0:.2f}, short test descriptions {p1:.2f} (log-odds {add:+.2f}); weights", " ".join(f"{x:+.2f}" for x in w)); print("short test descriptions that would change:", " ".join(sorted((k[5:] for k in out.values()), key=lambda x: int(x.split("|")[0]))))
