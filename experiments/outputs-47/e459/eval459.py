"""E459, scored by the rules in EXPERIMENTS.md (12-27), known tasks only. Same script as eval453.py; D35 -> S35 and D8 -> S8 = the quick comparison of step 9 by Qwen3.5-9B and Qwen3-8B after a neutral description of both programs, D -> S = their mean. Usage: eval459.py. Writes s459.json {"MODE|TASK|NEW RESULT": [S35, S8]}. Generative AI usage: written with help from Claude."""
import io, contextlib, os, sys, json, math
import numpy as np
H3 = os.path.dirname(os.path.abspath(__file__)); O3 = os.path.dirname(H3); sys.path.insert(0, f"{O3}/night"); buf = io.StringIO()
with contextlib.redirect_stdout(buf): import eval445 as E
V, L, lo, SAME = E.V, E.L, E.lo, E.SAME
HEAD = {f"{m}|{k}": d for m in ("orig", "short2", "test") for f in (f"{O3}/e452/heads_{m}.json", f"{O3}/e452/heads2_{m}.json") if os.path.exists(f) for k, d in json.load(open(f)).items()}
def judged(name):
    out = {}
    for f in (f"{H3}/out_judge_{name}.jsonl",):
        for r in map(json.loads, open(f)) if os.path.exists(f) else ():
            m, t, n, order, _ = r["id"].split("|"); d = HEAD[f"{m}|{t}|{n}"]; out.setdefault((m, t, d["new"]), []).extend((p["b"] - p["a"]) * (1 if order == "old first" else -1) for p in r["p"])
    return {k: sum(v) / len(v) for k, v in out.items()}
D35, D8 = judged("by_q35"), judged("by_q3"); keys = set(D35) | set(D8); mean = lambda *x: sum(y for y in x if y is not None) / max(1, sum(y is not None for y in x)) if any(y is not None for y in x) else None
D = {k: mean(D35.get(k), D8.get(k)) for k in keys}; json.dump({"|".join(k): [D35.get(k), D8.get(k)] for k in keys}, open(f"{H3}/s459.json", "w")); print("comparisons judged:", len(D35), len(D8))
auc = lambda a, b: sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
X = {m: [(m, k.split("|")[0], c, E.F_new[m][k], E.outcome(m, k.split("|")[0], c)) for k, c in E.NEW_[m].items() if (m, k.split("|")[0]) in E.TASKS] for m in ("orig", "short2")}
d = lambda T, x: T.get((x[0], x[1], x[2]["new"]))
def line(name, ev):
    r = []
    for m in X:
        a = [(o == "right", ev(x)) for *x, o in [(*x,) for x in X[m]] if o != "neither" and ev(x) is not None]; r.append((auc([v for y, v in a if y], [v for y, v in a if not y]), sum(y for y, v in a), sum(not y for y, v in a)))
    print(f"{name:34}", " | ".join(f"{m} {v:.3f} ({a}/{b})" for m, (v, a, b) in zip(("labelled", "practice"), r))); return [v for v, *_ in r]
pj = lambda x: lo(x[3]["P"] or 0) + SAME * lo(x[3]["J"] or 0)
line("J", lambda x: x[3]["J"]); line("P", lambda x: x[3]["P"]); line("S35", lambda x: d(D35, x)); line("S8", lambda x: d(D8, x)); line("S", lambda x: d(D, x)); a = line("P + J", pj); b = line("P + J + S", lambda x: pj(x) + SAME * lo(d(D, x) or 0)); g = [y - x for x, y in zip(a, b)]
print(f"rule 1: mean gain {sum(g) / 2:+.3f} ->", "PASSED" if sum(g) / 2 >= 0.02 and min(g) >= -0.01 else "failed")
def score(x, rule):
    f = x[3]; J, P, T, d35, dd = f["J"], f["P"], f["T"], d(D35, x), d(D, x)
    if J is None or P is None: return None
    if rule == "a": J = mean(J, d35)
    if rule in ("present", "a", "b"):
        if T is None or min(J, P, T) <= 0 or rule == "b" and (dd is None or dd <= 0): return None
        s = (lo(P) + SAME * (lo(J) + lo(T))) * 3 / (1 + 2 * SAME); return s if s >= math.log(3) - 1e-9 else None
    same = [v for v in (J, T, dd) if v is not None]; s = (lo(P) + SAME * sum(map(lo, same))) * (1 + len(same)) / (1 + SAME * len(same)); return s if s >= math.log(10) - 1e-9 else None
def tally(rule, tasks):
    best = {}
    for m in X:
        for x in X[m]:
            if (m, x[1]) in tasks and (s := score(x, rule)) is not None and s > best.get((m, x[1]), (-99,))[0]: best[m, x[1]] = (s, x[4])
    r = {"right": [], "wrong": [], "neither": []}
    for (m, t), (s, o) in best.items(): r[o].append(("" if m == "orig" else "p") + t[5:])
    return r
value = lambda r: 0.31 * len(r["right"]) - len(r["wrong"]); RULES = ("present", "a", "b", "c"); ALL = set(E.TASKS); full = {}
for rule in RULES: r = tally(rule, ALL); full[rule] = r; print(f"{rule:8} right {len(r['right'])} ({' '.join(r['right'])}), wrong {len(r['wrong'])} ({' '.join(r['wrong'])}), neither {len(r['neither'])}, value {value(r):+.2f}")
val = {(t, rule): value(tally(rule, {t})) for t in E.TASKS for rule in RULES}; G, B = [], []
for s in range(20):
    parts = np.random.RandomState(s).permutation(len(E.TASKS)) % 5; q = h = 0
    for p in range(5):
        A = [t for t, z in zip(E.TASKS, parts) if z != p]; Z = [t for t, z in zip(E.TASKS, parts) if z == p]; best = max(RULES, key=lambda r: (round(sum(val[t, r] for t in A), 6), -RULES.index(r))); q += sum(val[t, best] for t in Z); h += sum(val[t, "present"] for t in Z)
    G.append(q); B.append(h)
top = max(RULES[1:], key=lambda r: value(full[r])); ok = value(full[top]) >= value(full["present"]) + 0.5 and len(full[top]["wrong"]) <= len(full["present"]["wrong"]) + 1 and np.mean(G) > np.mean(B)
print(f"nested {np.mean(G):+.2f} (sd {np.std(G):.2f}), present {np.mean(B):+.2f}; best rule {top} ->", "PASSED" if ok else "failed")
