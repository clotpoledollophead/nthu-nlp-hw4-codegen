"""E463, scored by the rules in EXPERIMENTS.md (12-27), known tasks only.  Z1 = votes of the programs with an unusual layout, Z2 = the most frequent word-for-word program of each result (Coder-7B, five forms without example code).
Usage: eval463.py [known463.json].  Generative AI usage: written with help from Claude."""
import contextlib, io, json, math, os, sys
from collections import Counter
import numpy as np
H3 = os.path.dirname(os.path.abspath(__file__)); O3 = os.path.dirname(H3); FILE = sys.argv[1] if len(sys.argv) > 1 else f"{H3}/known463.json"; FILE = os.path.abspath(FILE); sys.argv = ["x"]; sys.path.insert(0, f"{O3}/night")
with contextlib.redirect_stdout(io.StringIO()): import eval445 as E
V, L, lo, SAME = E.V, E.L, E.lo, E.SAME; RUN = json.load(open(FILE)); mean = lambda *x: sum(y for y in x if y is not None) / max(1, sum(y is not None for y in x)) if any(y is not None for y in x) else None
U, B2, N = {}, {}, {}
for k, v in RUN.items():
    N[k] = len(v); U[k] = Counter(r for r, form, u, b in v if r and u); texts = {}
    for r, form, u, b in v:
        if r and b: texts.setdefault(r, Counter())[b] += 1
    B2[k] = {r: c.most_common(1)[0][1] / len(v) for r, c in texts.items()}
def z(m, t, c):
    k = f"{m}|{t}"
    if k not in RUN: return None, None, 0
    a, b, n = E.key_(c["old"]), E.key_(c["new"]), sum(U[k].values()); return (U[k][b] - U[k][a]) / (n + 5), B2[k].get(b, 0) - B2[k].get(a, 0), n
auc = lambda a, b: sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
X = {m: [(m, k.split("|")[0], c, E.F_new[m][k], E.outcome(m, k.split("|")[0], c), z(m, k.split("|")[0], c)) for k, c in E.NEW_[m].items() if (m, k.split("|")[0]) in E.TASKS] for m in ("orig", "short2")}
def line(name, ev):
    r = []
    for m in X:
        a = [(x[4] == "right", ev(x)) for x in X[m] if x[4] != "neither" and ev(x) is not None]; r.append((auc([v for y, v in a if y], [v for y, v in a if not y]), sum(y for y, v in a), sum(not y for y, v in a)))
    print(f"{name:34}", " | ".join(f"{n} {v:.3f} ({a}/{b})" for n, (v, a, b) in zip(("labelled", "practice"), r))); return [v for v, *_ in r]
pj = lambda x: lo(x[3]["P"] or 0) + SAME * lo(x[3]["J"] or 0); print("programs per task:", Counter(N.values()).most_common(2), "| tasks with at least 20 unusual programs:", sum(sum(c.values()) >= 20 for c in U.values()), "of", len(U))
line("J", lambda x: x[3]["J"]); line("P", lambda x: x[3]["P"]); a = line("P + J", pj); good = {}
for i, name in ((0, "Z1 unusual layout"), (1, "Z2 word for word")):
    line(name, lambda x: x[5][i]); b = line(f"P + J + {name[:2]}", lambda x: pj(x) + SAME * lo(x[5][i] or 0)); g = [y - x for x, y in zip(a, b)]; good[i] = sum(g) / 2 >= 0.02 and min(g) >= -0.01; print(f"   rule 1, {name}: mean gain {sum(g) / 2:+.3f} ->", "PASSED" if good[i] else "failed")
def score(x, rule, i):
    f = x[3]; J, P, T, Z, n = f["J"], f["P"], f["T"], x[5][i], x[5][2]
    if J is None or P is None: return None
    if rule == "d": return Z if Z is not None and Z >= 0.5 and n >= 20 and J > -0.5 else None
    if rule == "a": P = mean(P, Z)
    if rule in ("present", "a", "b"):
        if T is None or min(J, P, T) <= 0 or rule == "b" and (Z is None or Z <= 0): return None
        s = (lo(P) + SAME * (lo(J) + lo(T))) * 3 / (1 + 2 * SAME); return s if s >= math.log(3) - 1e-9 else None
    same = [v for v in (J, T, Z) if v is not None]; s = (lo(P) + SAME * sum(map(lo, same))) * (1 + len(same)) / (1 + SAME * len(same)); return s if s >= math.log(10) - 1e-9 else None
def tally(rule, tasks, i=0, skip=()):
    best = {}
    for m in X:
        for x in X[m]:
            if (m, x[1]) in tasks and (m, x[1]) not in skip and (s := score(x, rule, i)) is not None and s > best.get((m, x[1]), (-99,))[0]: best[m, x[1]] = (s, x[4])
    r = {"right": [], "wrong": [], "neither": []}
    for (m, t), (s, o) in best.items(): r[o].append(("" if m == "orig" else "p") + t[5:])
    return r, set(best)
value = lambda r: 0.31 * len(r["right"]) - len(r["wrong"]); ALL = set(E.TASKS); now, taken = tally("present", ALL); show = lambda n, r: print(f"{n:22} right {len(r['right'])} ({' '.join(r['right'])}), wrong {len(r['wrong'])} ({' '.join(r['wrong'])}), neither {len(r['neither'])} ({' '.join(r['neither'])}), value {value(r):+.2f}"); show("present", now)
for i, name in ((0, "Z1"), (1, "Z2")):
    full = {r: tally(r, ALL, i)[0] for r in ("a", "b", "c")}
    for r in full: show(f"{name} rule {r}", full[r])
    RULES = ("present", "a", "b", "c"); val = {(t, r): value(tally(r, {t}, i)[0]) for t in E.TASKS for r in RULES}; G, B = [], []
    for s in range(20):
        parts = np.random.RandomState(s).permutation(len(E.TASKS)) % 5; q = h = 0
        for p in range(5): A = [t for t, w in zip(E.TASKS, parts) if w != p]; Q = [t for t, w in zip(E.TASKS, parts) if w == p]; best = max(RULES, key=lambda r: (round(sum(val[t, r] for t in A), 6), -RULES.index(r))); q += sum(val[t, best] for t in Q); h += sum(val[t, "present"] for t in Q)
        G.append(q); B.append(h)
    top = max(full, key=lambda r: value(full[r])); ok = value(full[top]) >= value(now) + .5 and len(full[top]["wrong"]) <= len(now["wrong"]) + 1 and np.mean(G) > np.mean(B); print(f"{name}: nested {np.mean(G):+.2f}, present {np.mean(B):+.2f}; best rule {top} -> main file:", "PASSED" if ok and good[i] else "failed")
    d = tally("d", ALL, i, taken)[0]; show(f"{name} rule d (extra)", d); print(f"   {name} second file: 0.31 x right {.31 * len(d['right']):.2f} against 0.5 x wrong {.5 * len(d['wrong']):.2f} ->", "PASSED" if .31 * len(d["right"]) >= .5 * len(d["wrong"]) and len(d["right"]) >= 2 else "failed")
print("\nall right rivals: J, P, Z1 (unusual programs), Z2"); [print(f"  {'' if m == 'orig' else 'p'}{x[1][5:]:5} J {x[3]['J'] or 0:+.2f} P {x[3]['P'] or 0:+.2f} | Z1 {x[5][0] or 0:+.2f} ({x[5][2]:3}) Z2 {x[5][1] or 0:+.2f}") for m in X for x in X[m] if x[4] == "right" and (abs(x[5][0] or 0) > .15 or abs(x[5][1] or 0) > .1)]
