"""E466: applies the rules written before the outputs (EXPERIMENTS.md, 12-27 15:29) to the five new forms (kept original sentences among the solved tasks in front).
Rule 1  P14 = (9 x P9 + five new forms) / 14 against P9 (E426): separation of right from wrong other results, alone and with J, labelled tasks (without the rule tasks) and practice set; then version 101's rule with P14 instead of P.
Rule 2  results that the mean of A or of B gives at least a quarter and that were never compared: do they contain the right result of known tasks that version 101 gets wrong?
Usage: eval466.py [test]   (test = also show the test; only after a rule has passed). Generative AI usage: written with help from Claude."""
import contextlib, io, json, math, os, sys
SHOW = "test" in sys.argv; H6 = os.path.dirname(os.path.abspath(__file__)); O6 = os.path.dirname(H6); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{O6}/night")
with contextlib.redirect_stdout(io.StringIO()): import eval445 as E
from score89 import BE, signal
K6 = lambda v: E.V.K(json.loads(v) if isinstance(v, str) else v); has = lambda f: os.path.exists(f"{O6}/{f}"); J6 = lambda f: json.load(open(f"{O6}/{f}")); short = lambda m, t: ("p" if m == "short2" else "") + t[5:]
NEAR, A, B = [f"near_{f}" for f in ("header", "page", "middle")], ["A_header", "A_page", "A_middle"], ["B_header", "B_page"]
SH = {n: J6(f) for n, f in {**{f"near_{f}": f"e426/shares_{f}.json" for f in ("header", "page", "middle")}, **{n: f"e466/shares_{n}.json" for n in A + B}}.items() if has(f)}; NEW = [n for n in A + B if n in SH]; print("new forms:", " ".join(NEW), "| missing:", " ".join(n for n in A + B if n not in SH))
P9 = {m: {(k.split("|")[0], K6(c["new"])): c["plain"] for k, c in J6(f"v89nb/cache/comp_{m}_bP9.json").items()} for m in ("test", "orig", "short2")}
CP = E.OLD
def gap(n, m, t, c): s = SH[n].get(f"{m}|{t}"); return None if s is None else s.get(K6(c["new"]), 0) - s.get(K6(c["old"]), 0)
def p9(m, t, c): return P9[m].get((t, K6(c["new"])))
def mix(names):
    def value(m, t, c):
        p, g = p9(m, t, c), [gap(n, m, t, c) for n in names]; return None if p is None or None in g else (9 * p + sum(g)) / (9 + len(g))
    return value
auc = lambda a, b: sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
def separation(value):
    out = []
    for m in ("orig", "short2"):
        R, W = [], []
        for k, c in CP[m].items():
            t = k.split("|")[0]; x = value(m, t, c); o = E.outcome(m, t, c)
            if x is None or p9(m, t, c) is None or m == "orig" and t in BE or o == "neither": continue
            (R if o == "right" else W).append((x, E.lo(x) + E.SAME * E.lo(signal(c, "J") or 0)))
        out.append((auc([r[0] for r in R], [r[0] for r in W]), auc([r[1] for r in R], [r[1] for r in W]), len(R), len(W)))
    return out
line = lambda name, s: print(f"{name:26}", " | ".join(f"{w}: alone {a:.3f}, with J {b:.3f} ({r}/{x})" for w, (a, b, r, x) in zip(("labelled", "practice"), s)))
def rule(value, lim=math.log(3)):
    r = {"right": [], "wrong": [], "neither": []}; F = {m: {k: {**f, "P": value(m, k.split("|")[0], CP[m][k])} for k, f in E.F_old[m].items()} for m in CP}
    for m in ("orig", "short2"):
        for t, (s, c) in E.changes(CP, F, m, "R0", lim, tasks=set(E.TASKS)).items(): r[E.outcome(m, t, c)].append(short(m, t))
    return r, F
say = lambda r: f"right {len(r['right'])} ({' '.join(r['right'])}), wrong {len(r['wrong'])} ({' '.join(r['wrong'])}), neither {len(r['neither'])}, value {0.31 * len(r['right']) - len(r['wrong']):+.2f}"
print("version 101's P:", say(rule(lambda m, t, c: signal(c, "P"))[0])); base = separation(mix([])); line("P9", base); r9, F9 = rule(mix([])); print("   rule with P9:", say(r9))
for n in NEAR + NEW: line("  only " + n, separation(lambda m, t, c, n=n: gap(n, m, t, c)))
for name, names in (("P12 = P9 + A", A), ("P11 = P9 + B", B), ("P14 = P9 + A + B", A + B)):
    if not all(n in SH for n in names): continue
    s = separation(mix(names)); d = [[s[i][j] - base[i][j] for i in (0, 1)] for j in (0, 1)]; line(name, s); r, F = rule(mix(names)); print("   against P9: " + "; ".join(f"{w} {x[0]:+.3f} {x[1]:+.3f} mean {sum(x) / 2:+.3f}" for w, x in zip(("alone", "with J"), d)) + f"\n   rule: {say(r)}")
    if name.startswith("P14"): print("   RULE 1:", "PASSED" if all(sum(x) / 2 >= .01 and min(x) >= -.01 for x in d) and 0.31 * len(r["right"]) - len(r["wrong"]) >= 0.31 * len(r9["right"]) - len(r9["wrong"]) and len(r["wrong"]) <= len(r9["wrong"]) else "failed")
    if SHOW:
        a, b = E.changes(CP, F9, "test", "R0", math.log(3)), E.changes(CP, F, "test", "R0", math.log(3)); print("   test changes against P9:", {t[5:]: (a.get(t, (0, {"new": None}))[1]["new"], b.get(t, (0, {"new": None}))[1]["new"]) for t in set(a) | set(b) if (t in a) != (t in b) or a[t][1]["new"] != b[t][1]["new"]})
import csv as csv6; csv6.field_size_limit(10**9); CUR = {r["task_id"]: r["outputs"] for r in csv6.DictReader(open(f"{O6}/submission-v101.csv"))}
LAB = J6("v89nb/cache/lab89.json"); SEEN = {}
for f in os.listdir(f"{O6}/v89nb/cache"):
    if f.startswith("comp_") and f.endswith(".json"):
        m = f.split("_")[1].removesuffix(".json")
        if m in ("test", "orig", "short2"):
            for k, c in J6(f"v89nb/cache/{f}").items(): SEEN.setdefault((m, k.split("|")[0]), set()).update((K6(c["new"]), K6(c["old"])))
def current(m, t): a = CUR[t] if m == "test" else LAB[m][t]["answer"]; return K6(a) if a else None
def fresh(m, t):
    out = {}
    for g in (A, B):
        g = [n for n in g if n in SH]; M = {}
        for n in g:
            for r, x in SH[n].get(f"{m}|{t}", {}).items(): M[r] = M.get(r, 0) + x / len(g)
        for r, x in M.items():
            if x >= .25 and r not in SEEN.get((m, t), set()) and r != current(m, t): out[r] = max(out.get(r, 0), x)
    return out
found, count = [], 0
for m, t in E.TASKS:
    N = fresh(m, t); ref = K6(LAB[m][t]["ref"]); count += len(N)
    if ref in N: found.append((short(m, t), "version 101 right already" if current(m, t) == ref else "NEWLY RIGHT", round(N[ref], 2)))
print(f"RULE 2: {count} new results on known tasks; with the right result:", found, "->", "PASSED" if sum(x[1] == "NEWLY RIGHT" for x in found) >= 2 else "failed")
best = [short(m, t) for m, t in E.TASKS if current(m, t) != K6(LAB[m][t]["ref"])]; print("known tasks that version 101 gets wrong:", len(best)); rows = []
for m, t in E.TASKS:
    ref, now = K6(LAB[m][t]["ref"]), current(m, t)
    if now == ref: continue
    f = lambda names: round(sum(SH[n].get(f"{m}|{t}", {}).get(ref, 0) for n in names) / max(1, len(names)), 2); rows.append((short(m, t), f(NEAR), f([n for n in A if n in SH]), f([n for n in B if n in SH])))
print("share of the right result there (E426, A, B):", " ".join(f"{t}:{a}/{b}/{c}" for t, a, b, c in rows if max(a, b, c) > 0)); print("means:", *(round(sum(r[i] for r in rows) / len(rows), 3) for i in (1, 2, 3)))
if SHOW: print("test, new results:", {t[5:]: {r[:80]: round(x, 2) for r, x in N.items()} for t in {k.split("|")[1] for n in NEW for k in SH[n] if k.startswith("test|")} if (N := fresh("test", t))})
