"""E451, scored by the rules in EXPERIMENTS.md (12-27 08:12), known tasks only (labelled ones without the rule tasks, practice set). Missing answer files are skipped. Writes new451.json (new rivals of the short tasks, src448.py-like). Usage: eval451.py. Generative AI usage: written with help from Claude."""
import io, contextlib, os, sys, json, math
from collections import Counter
H1 = os.path.dirname(os.path.abspath(__file__)); O1 = os.path.dirname(H1); sys.path.insert(0, f"{O1}/night"); buf = io.StringIO()
with contextlib.redirect_stdout(buf): import eval445 as E
V, L, lo, SAME = E.V, E.L, E.lo, E.SAME; J = lambda f: json.load(open(f"{O1}/{f}.json")) if os.path.exists(f"{O1}/{f}.json") else None
FORMS = {"7B file": "e451/shares_file7", "7B calls": "e451/shares_calls7", "7B train": "e451/shares_train7", "Qwen3-8B file": "e451/shares_file3", "Qwen3-8B calls": "e451/shares_calls3", "Qwen3.5-9B file": "e451/shares_file35", "Qwen3.5-9B calls": "e451/shares_calls35"}
S = {n: x for n, f in FORMS.items() if (x := J(f)) is not None}; E26 = [J(f"e426/shares_{x}") for x in ("header", "page", "middle")]; print("forms:", ", ".join(S), "| missing:", ", ".join(n for n in FORMS if n not in S) or "none")
def auc(a, b): return sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
def data(m):
    out = []
    for k, c in E.OLD[m].items():
        t = k.split("|")[0]
        if (m, t) not in E.TASKS: continue
        o = E.outcome(m, t, c); f = E.F_old[m][k]
        if o != "neither" and f["P"] is not None: out.append((o == "right", f"{m}|{t}", c, f))
    return out
D = {m: data(m) for m in ("orig", "short2")}; diff = lambda s, i, c: s.get(i, {}).get(c["new"], 0) - s.get(i, {}).get(c["old"], 0)
def scores(ev):
    """Separation of one evidence alone and together with J, on the labelled and on the practice comparisons."""
    r = []
    for m, X in D.items():
        a = [(y, ev(i, c, f), lo(ev(i, c, f)) + SAME * lo(f["J"] or 0)) for y, i, c, f in X]; r += [auc([x[1] for x in a if x[0]], [x[1] for x in a if not x[0]]), auc([x[2] for x in a if x[0]], [x[2] for x in a if not x[0]])]
    return r
P9 = lambda i, c, f: (6 * f["P"] + sum(diff(s, i, c) for s in E26)) / 9; seven = [n for n in S if n.startswith("7B")]
table = {"P6 (version 101)": lambda i, c, f: f["P"], "P9 (E426)": P9, **{"only " + n: (lambda s: lambda i, c, f: diff(s, i, c))(s) for n, s in S.items()}}
if len(seven) == 3: table["P12 = P9 + the three file forms of the 7B"] = lambda i, c, f: (9 * P9(i, c, f) + sum(diff(S[n], i, c) for n in seven)) / 12
R = {}
for n, ev in table.items(): R[n] = scores(ev); print(f"{n:42} labelled alone {R[n][0]:.3f}, with J {R[n][1]:.3f} | practice alone {R[n][2]:.3f}, with J {R[n][3]:.3f}")
if len(seven) == 3:
    a, b = R["P12 = P9 + the three file forms of the 7B"], R["P9 (E426)"]; g = [a[1] - b[1], a[3] - b[3]]; print(f"rule 1: against P9 + J labelled {g[0]:+.3f}, practice {g[1]:+.3f}, mean {sum(g) / 2:+.3f} ->", "PASSED the first half" if sum(g) / 2 >= 0.01 and min(g) >= -0.01 else "failed")
base = {m: E.changes(E.OLD, E.F_old, m, "R0", math.log(3)) for m in ("orig", "short2", "test")}; seen = {}
for m, X in E.NEW_.items():
    for k, c in X.items(): seen.setdefault(f"{m}|{k.split('|')[0]}", set()).update((c["new"], c["old"]))
own = json.load(open(f"{O1}/v89nb/own89.json")); sys.path.insert(0, f"{O1}/v89nb"); from score89 import old as OLD87
def present(m, t):
    if t in base[m]: return V.K(json.loads(base[m][t][1]["new"]))
    return V.K(OLD87[t]) if m == "test" else V.K(L[m][t]["answer"]) if L[m][t].get("answer") else None
groups = {"7B": [n for n in S if n.startswith("7B")], "Qwen3-8B": [n for n in S if n.startswith("Qwen3-8B")], "Qwen3.5-9B": [n for n in S if n.startswith("Qwen3.5")]}; groups = {k: v for k, v in groups.items() if v}
def mean(names, i):
    out = {}
    for n in names:
        for r, s in S[n].get(i, {}).items(): out[r] = out.get(r, 0) + s / len(names)
    return out
KN = [(m, t) for m, t in E.TASKS if L[m][t].get("answer")]; ref = lambda m, t: V.K(L[m][t]["ref"]); wrong = [(m, t) for m, t in KN if present(m, t) != ref(m, t)]; name = lambda m, t: ("" if m == "orig" else "p") + t[5:]
print("\nright result of the tasks that are wrong now, share per model (only where a model returns it):")
for m, t in wrong:
    s = {k: mean(v, f"{m}|{t}").get(ref(m, t), 0) for k, v in groups.items()}
    if max(s.values()) >= 0.05: print("  ", name(m, t), {k: round(x, 2) for k, x in s.items()}, "| compared before" if ref(m, t) in seen.get(f"{m}|{t}", ()) else "| NEVER COMPARED")
NEW, hit, stat = {}, [], Counter()
for m, T in (("orig", [t for mm, t in KN if mm == "orig"]), ("short2", [t for mm, t in KN if mm == "short2"]), ("test", [t for t in own if own[t]])):
    for t in T:
        i = f"{m}|{t}"; best = {}
        for v in groups.values():
            for r, s in mean(v, i).items():
                if s >= 0.1 and r != present(m, t) and r not in seen.get(i, ()): best[r] = max(best.get(r, 0), s)
        top = sorted(best, key=lambda r: -best[r])[:3]; stat[m, "tasks"] += bool(top); stat[m, "results"] += len(top); NEW[i] = top
        if m != "test" and (m, t) in wrong and ref(m, t) in top: hit.append((name(m, t), round(best[ref(m, t)], 2)))
print("rule 2, new rivals:", {f"{m} {w}": n for (m, w), n in stat.items()}, "| right results among them:", hit or "none", "->", "go on" if len(hit) >= 2 else "stop")
if len(groups) == 3:
    out = {"right": [], "wrong": [], "neither": []}
    for m, t in KN:
        M = [mean(v, f"{m}|{t}") for v in groups.values()]; tops = [max(x, key=x.get) if x else None for x in M]; a = present(m, t)
        if tops[0] is None or len(set(tops)) > 1 or tops[0] == a: continue
        lead = [x[tops[0]] - max([s for r, s in x.items() if r != tops[0]] or [0]) for x in M]
        if min(lead) >= 0.3 and sum(lead) / 3 >= 0.5: out["right" if tops[0] == ref(m, t) else "wrong" if a == ref(m, t) else "neither"].append(name(m, t))
    v = 0.31 * len(out["right"]) - len(out["wrong"]); print("rule 3, all three models agree:", {k: " ".join(x) or "-" for k, x in out.items()}, f"value {v:+.2f} ->", "PASSED" if len(out["right"]) >= 3 * max(len(out["wrong"]), 1e-9) and v > 0 else "failed")
json.dump(NEW, open(f"{H1}/top451.json", "w"))
