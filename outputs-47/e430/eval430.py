"""E429/E430: scores the new forms by the rules written before the outputs (EXPERIMENTS.md, 12-26 07:31).
Rule 1: the plain evidence as the mean of the six old forms and the new ones (three groups), separation of P + J on the labelled tasks without the rule tasks and on the practice set, against P9 (E426); writes comp files for choose369.py.
Rule M: forms that show similar solved tasks and forms that show other ones both prefer the same other result by at least 0.5, and the comparison is not almost sure against it (J > -0.9): the result takes the answer's place.
Usage: eval430.py [test]   (test = also show the test changes; only after a rule has passed). Generative AI usage: written with help from Claude."""
import csv, json, math, os, sys
SHOW = "test" in sys.argv; H0 = os.path.dirname(os.path.abspath(__file__)); O0 = os.path.dirname(H0); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{O0}/v89nb"); csv.field_size_limit(10**9)
from score89 import BE, V, signal, lo, SAME
LAB0 = json.load(open(f"{O0}/v89nb/cache/lab89.json")); OWN0 = json.load(open(f"{O0}/v89nb/own89.json")); DOUBT = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KEEP0 = set(json.load(open(f"{O0}/e308/kept308_form.json"))) - DOUBT
K0 = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); has = lambda f: os.path.exists(f"{O0}/{f}")
FILES = {**{f"near_{f}": f"e426/shares_{f}.json" for f in ("header", "page", "middle")}, "near24": "e430/shares_near24.json", **{f"rand_{f}": f"e430/shares_rand_{f}.json" for f in ("header", "page", "middle")}, "quirk": "e430/shares_quirk.json", "hundred": "e430/shares_hundred.json", "names": "e430/shares_names.json", "header35": "e430/shares_header35.json", "header3": "e430/shares_header3.json"}
SH = {n: json.load(open(f"{O0}/{f}")) for n, f in FILES.items() if has(f)}; print("forms:", " ".join(SH), "| not there yet:", " ".join(n for n in FILES if n not in SH))
SUB0 = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{O0}/submission-v101.csv"))}
CP = {}
for m, tags in (("test", ("_n1", "_v101")), ("orig", ("_n1", "_v101")), ("short2", ("_n1", "_ek"))):
    tag = next(t for t in tags if has(f"v89nb/cache/comp_{m}{t}.json")); D = json.load(open(f"{O0}/v89nb/cache/comp_{m}{tag}.json")); old = json.load(open(f"{O0}/v89nb/cache/comp_{m}{tags[1]}.json")); same = {(k.split("|")[0], c["new"]): c for k, c in old.items()}
    CP[m] = {k: {**c, "six": same[k.split("|")[0], c["new"]]["plain"] if (k.split("|")[0], c["new"]) in same else None} for k, c in D.items() if (m != "short2" or k.split("|")[0] in KEEP0) and (m != "test" or OWN0[k.split("|")[0]])}; print(m, tag, len(CP[m]), "comparisons, new ones", sum(c["six"] is None for c in CP[m].values()))
def gap(n, m, c, t): s = SH[n].get(f"{m}|{t}"); return None if s is None else s.get(K0(c["new"]), 0) - s.get(K0(c["old"]), 0)
def auc(a, b): return sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
def separation(value):
    """value(m, k, c) -> plain evidence or None; separation alone and together with J, labelled (without rule tasks) and practice; only comparisons that version 101 has too."""
    out = []
    for m in ("orig", "short2"):
        R, W = [], []
        for k, c in CP[m].items():
            t = k.split("|")[0]; x = value(m, k, c)
            if x is None or c["six"] is None or m == "orig" and t in BE: continue
            ref = K0(LAB0[m][t]["ref"]); n, o = K0(c["new"]) == ref, K0(c["old"]) == ref
            if n != o: (R if n else W).append((x, lo(x) + SAME * lo(signal(c, "J") or 0)))
        out.append((auc([r[0] for r in R], [r[0] for r in W]), auc([r[1] for r in R], [r[1] for r in W]), len(R), len(W)))
    return out
def mean_of(names):
    def value(m, k, c):
        g = [gap(n, m, c, k.split("|")[0]) for n in names]; return None if c["six"] is None or None in g else (6 * c["six"] + sum(g)) / (6 + len(g))
    return value
E426 = [f"near_{f}" for f in ("header", "page", "middle")]; RAND = [f"rand_{f}" for f in ("header", "page", "middle")]; NEW7 = E426 + RAND + ["near24", "quirk", "hundred", "names"]
line = lambda name, s: print(f"{name:34}", " | ".join(f"{w}: alone {a:.3f}, with J {b:.3f} ({r}/{x})" for w, (a, b, r, x) in zip(("labelled", "practice"), s)))
line("P6 (version 101)", separation(mean_of([]))); base = separation(mean_of(E426)); line("P9 (E426)", base)
for n in SH: line(f"  only {n}", separation(lambda m, k, c, n=n: gap(n, m, c, k.split("|")[0])))
for name, group in (("all 7B forms", NEW7), ("P9 + rand", E426 + RAND), ("all + the two other models", NEW7 + ["header35", "header3"])):
    if not all(n in SH for n in group): print(f"{name}: waiting for", " ".join(n for n in group if n not in SH)); continue
    s = separation(mean_of(group)); d = [s[i][1] - base[i][1] for i in (0, 1)]; line(name, s); print(f"      against P9 + J: labelled {d[0]:+.3f}, practice {d[1]:+.3f}, mean {sum(d) / 2:+.3f} ->", "PASSED the first half of rule 1" if sum(d) / 2 >= 0.01 and min(d) >= -0.01 else "failed rule 1")
    tag = {"all 7B forms": "_bPall", "P9 + rand": "_bPrand", "all + the two other models": "_bPmore"}[name]
    for m in CP: v = mean_of(group); json.dump({k: {**c, "plain": x} for k, c in CP[m].items() if (x := v(m, k, c)) is not None}, open(f"{O0}/v89nb/cache/comp_{m}{tag}.json", "w"))
NEARG, FREEG = [n for n in E426 + ["near24"] if n in SH], [n for n in RAND + ["quirk", "hundred"] if n in SH]
def mean(names, i):
    M = {}
    for n in names:
        for r, x in SH[n].get(i, {}).items(): M[r] = M.get(r, 0) + x / len(names)
    return M
if FREEG:
    print("rule M: similar =", " ".join(NEARG), "| other =", " ".join(FREEG)); T = [0, 0, 0]
    for m in ("orig", "short2") + (("test",) if SHOW else ()):
        for t in sorted((t for t in (LAB0[m] if m != "test" else OWN0) if m == "orig" or m == "short2" and t in KEEP0 or m == "test" and OWN0[t]), key=lambda t: int(t[5:])):
            a = SUB0[t] if m == "test" else LAB0[m][t]["answer"]; now = K0(a) if a else None; A, B = mean(NEARG, f"{m}|{t}"), mean(FREEG, f"{m}|{t}")
            if not A or not B: continue
            top = max(B, key=B.get); da, db = A.get(top, 0) - A.get(now, 0), B[top] - B.get(now, 0)
            if top == now or db < 0.3: continue
            c = next((c for k, c in CP[m].items() if k.split("|")[0] == t and K0(c["new"]) == top), None); j = signal(c, "J") if c else None; hit = da >= 0.5 and db >= 0.5 and max(A, key=A.get) == top and (j is None or j > -0.9)
            kind = "?" if m == "test" else (lambda ref: "RIGHT" if top == ref else "loses" if now == ref else "neither")(K0(LAB0[m][t]["ref"])); rule = m == "orig" and t in BE
            if hit and not rule and kind != "?": T[("RIGHT", "loses", "neither").index(kind)] += 1
            print(f"  {'*' if hit else ' '} {m:6} {t[5:]:>4}{'r' if rule else ' '} {kind:8} similar {da:+.2f} other {db:+.2f} J {'-' if j is None else round(j, 2)} | {top[:46]} | {str(now)[:46]}")
    print(f"rule M (without rule tasks): right {T[0]}, wrong {T[1]}, neither {T[2]}; with the test's share {0.31 * T[0] - T[1]:+.2f} ->", "PASSED" if T[0] >= 3 * T[1] and 0.31 * T[0] - T[1] > 0 else "failed")
