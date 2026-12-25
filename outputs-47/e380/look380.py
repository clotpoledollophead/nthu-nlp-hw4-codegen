"""E379, first look (CPU only): which comparisons of short descriptions differ only in the form of the result (same values: other order, other nesting, other letter case, other word for "nothing found") and which in the values, and how well every kind of evidence separates right from wrong in both groups. Written with Claude."""
import io, os, sys, contextlib, json
from collections import Counter
C = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/e369/choose369.py"; sys.argv = [C, "_s8", "_s8", "_s8", "header", "page", "recite", "middle", "cpp"]
src = open(C).read().split("OUT = {c:")[0]; g = {"__file__": C, "__name__": "x"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, C, "exec"), g)
form = g["FORMS"][-1]; sg = g["signal"]; V = g["V"]; L = g["L"]; BE = g["BE"]
def atoms(v):
    if isinstance(v, dict): return [a for k, x in v.items() for a in atoms(k) + atoms(x)]
    if isinstance(v, list): return [a for x in v for a in atoms(x)]
    if isinstance(v, str):
        try: return [round(float(v), 6)]
        except ValueError: return [v.strip().lower()]
    if isinstance(v, bool) or v is None: return [str(v)]
    return [round(float(v), 6)]
EMPTY = {"-1.0", "None", "False", "", "[]", "0.0"}
def kind(a, b):
    """form: for every call the same values (as a multiset, letter case and text/number ignored), or both name "nothing"; mixed: only for some calls; values: for no call that differs."""
    a, b = json.loads(a), json.loads(b); d = [(x, y) for x, y in zip(a, b) if json.dumps(x) != json.dumps(y)]; n = 0
    for x, y in d:
        p, q = Counter(map(str, atoms(x))), Counter(map(str, atoms(y)))
        n += p == q
    return "form" if n == len(d) else "mixed" if n else "values"
def auc(a, b): return sum((x > y) + 0.5 * (x == y) for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
SIG = {"J": lambda c: sg(c, "J"), "EP": lambda c: sg(c, "EP"), "P": lambda c: sg(c, "P"), "mean of 6": lambda c: g["memory"](c, form), "C votes": lambda c: sg(c, "C")}
for sets in (("short2",), ("orig",), ("short2", "orig")):
    G = {}
    for m in sets:
        for k, c in g["D"][m].items():
            t = k.split("|")[0]; ref = V.K(L[m][t]["ref"]); r = 1 if V.K(json.loads(c["new"])) == ref else 0 if V.K(json.loads(c["old"])) == ref else None
            if r is not None: G.setdefault(kind(c["new"], c["old"]), []).append((r, c, m, t))
    for q in ("form", "mixed", "values"):
        R = G.get(q, []); print("+".join(sets), q, "right rivals", sum(r for r, *_ in R), "wrong", sum(1 - r for r, *_ in R), {n: round(auc([f(c) for r, c, *_ in R if r and f(c) is not None], [f(c) for r, c, *_ in R if not r and f(c) is not None]), 3) for n, f in SIG.items()})
    if len(sets) == 2:
        for r, c, m, t in G["form"] + G.get("mixed", []):
            if r: print("  right rival, form/mixed:", m, t[5:] + ("r" if m == "orig" and t in BE else ""), {n: round(f(c), 2) if f(c) is not None else None for n, f in SIG.items()}, "| T", sg(c, "T"), "| old", c["old"][:70], "| new", c["new"][:70])
n = Counter(); T = {}
for k, c in g["D"]["test"].items(): q = kind(c["new"], c["old"]); n[q] += 1; T.setdefault(q, set()).add(k.split("|")[0])
print("test comparisons:", dict(n), {q: len(x) for q, x in T.items()})
