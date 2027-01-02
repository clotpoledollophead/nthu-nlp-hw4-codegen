"""E411: the slower looks with two calls (T, TP) and with four calls (T4, TP4) averaged: four votes per close comparison and kind instead of two. Reads the saved answers only (comp files _ek and _el). Rule 1: the 12 rules of E404 with the averages against the best one with two calls (+2.72 + 0.3). Rule 2: the looser rule of the second final file (J4 P TP, 6:1, main rule first) with the averages against the one with two calls.
Usage: DROP=... avg411.py. Written with Claude."""
import os, sys, io, contextlib; H6 = os.path.dirname(os.path.abspath(__file__)); O6 = os.path.dirname(H6); __file__ = f"{O6}/e404/eval404.py"; sys.argv = ["x"]
exec(compile(open(__file__).read().split("BEST = {}")[0], "eval404", "exec"), globals()); C8 = load(TAG2, TAG4); n6 = 0
for m in C8["R9"]:
    for rs in C8["R9"][m].values():
        for r in rs:
            if "was" in r and None not in r["was"]: r["T"], r["TP"] = (r["T"] + r["was"][0]) / 2, (r["TP"] + r["was"][1]) / 2; n6 += 1
print(n6, "comparisons with averaged slower looks"); NAMED = (("two calls", A8), ("four calls", B8), ("averaged", C8)); TOP = {}
for name, g in NAMED:
    X = {r: look(g, r) for r in RULES8}; b = min(RULES8, key=lambda r: (-round(X[r][0], 6), len(r[0]), -r[1])); TOP[name] = (b, X[b]); print(f"{name:10} best rule {b} score {X[b][0]:+.2f} wrong {X[b][1]} labelled {X[b][2]} | " + " ".join(f"{X[r][0]:+.2f}/{X[r][1]}" for r in RULES8))
a, c = TOP["two calls"][1], TOP["averaged"][1]; print("rule 1:", "passed" if c[0] >= a[0] + .3 - 1e-9 and c[1] <= a[1] and c[2] >= 108 else "not passed")
def main_rule(rs):
    """Version 99's rule for short descriptions: J4, P and T (two calls) all in favour, at least 3 : 1."""
    best = None
    for r in rs:
        if r["J"] is None or r["T"] is None or not (r["J"] > 0 and r["P"] > 0 and r["T"] > 0): continue
        s = weigh(r, ("J", "P", "T"))
        if s >= math.log(3) and (best is None or s > best[0]): best = (s, r)
    return best and best[1]
key6 = lambda r: r and r["new"]
for name, g in NAMED:
    for lim in (3, 6, 10, 20):
        rule = (("J", "P", "TP"), lim); pick = lambda m, t: main_rule(A8["R9"][m][t]) or choose(g["R9"][m][t], rule); v = [val(pick(*u)) for u in tasks8]; ch = {t: pick("test", t) for t in g["R9"]["test"]}; new = {t: r for t, r in ch.items() if key6(r) != key6(main_rule(A8["R9"]["test"][t]))}
        print(f"second file, {name:10} {lim:2}:1 practice and labelled +{sum(x > 0 for x in v)} -{sum(x < 0 for x in v)} score {sum(.31 if x > 0 else -1 if x < 0 else 0 for x in v):+.2f} | test, differs from the main rule: " + (" ".join(f"{t[5:]}" for t in new) or "-"))
f2 = lambda x: "  -  " if x is None else f"{x:+.2f}"
for t, rs in C8["R9"]["test"].items():
    for r in rs:
        if "was" in r and r["P"] > 0: print(f"{t[5:]:>4} J4 {f2(r['J'])} P {f2(r['P'])} | T {f2(r['was'][0])} TP {f2(r['was'][1])} -> averaged T {f2(r['T'])} TP {f2(r['TP'])} | new {r['new'][:70]} | now {r['old'][:70]}")
