"""E344, by kind of answer: how well the first judge (Qwen3.5-9B: J), the second judge (Qwen3-8B: J8, EP8, M8), both together and the plain evidence separate right from wrong results, for lists/tuples/dictionaries and for the other kinds; practice set and labelled tasks (with and without the rule tasks). Also: on how many comparisons with a right rival each judge prefers it. Written with Claude."""
import io, json, os, sys, contextlib
C = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e369/choose369.py"; sys.argv = [C, "_s6", "_s6", "_s6", "header", "page", "recite", "middle", "cpp"]
src = open(C).read().split("OUT = {c:")[0]; g = {"__file__": C, "__name__": "x"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, C, "exec"), g)
sg, V, L, BE, form, lo, SAME = g["signal"], g["V"], g["L"], g["BE"], g["FORMS"][-1], g["lo"], g["SAME"]
S = {"J": lambda c: sg(c, "J"), "J8": lambda c: sg(c, "J8"), "EP": lambda c: sg(c, "EP"), "EP8": lambda c: sg(c, "EP8"), "M8": lambda c: sg(c, "M8"), "J+J8": lambda c: SAME * lo(sg(c, "J")) + lo(sg(c, "J8")), "P": lambda c: sg(c, "P"), "mean of 6": lambda c: g["memory"](c, form)}
def kind(v):
    x = [y for y in v if y is not None]
    return "list" if any(isinstance(y, (list, dict)) for y in x) else "bool" if any(isinstance(y, bool) for y in x) else "number" if any(isinstance(y, (int, float)) for y in x) else "text"
R = []
for m in ("short2", "orig"):
    for k, c in g["D"][m].items():
        t = k.split("|")[0]; ref = V.K(L[m][t]["ref"]); r = 1 if V.K(json.loads(c["new"])) == ref else 0 if V.K(json.loads(c["old"])) == ref else None
        if r is not None: R.append((m, t, r, kind(json.loads(c["old"])), c))
def auc(X, f):
    a = [f(c) for *_, r, _, c in X if r]; b = [f(c) for *_, r, _, c in X if not r]; return round(sum((x > y) + 0.5 * (x == y) for x in a for y in b) / (len(a) * len(b)), 3) if a and b else None
for name, keep in (("practice", lambda m, t: m == "short2"), ("labelled, no rule tasks", lambda m, t: m == "orig" and t not in BE), ("both", lambda m, t: m == "short2" or t not in BE)):
    for q in ("list", "other"):
        X = [x for x in R if keep(x[0], x[1]) and (x[3] == "list") == (q == "list")]; print(f"{name:24} {q:6} {sum(x[2] for x in X)}/{sum(1 - x[2] for x in X)}", {n: auc(X, f) for n, f in S.items()})
X = [x for x in R if x[2]]; print("right rivals preferred (> 0):", {n: f"{sum(f(x[4]) > 0 for x in X)}/{len(X)}" for n, f in S.items()}); Y = [x for x in R if not x[2]]; print("wrong rivals preferred (> 0):", {n: f"{sum(f(x[4]) > 0 for x in Y)}/{len(Y)}" for n, f in S.items()})
