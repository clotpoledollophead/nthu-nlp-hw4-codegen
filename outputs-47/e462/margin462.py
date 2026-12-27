"""E462: which looser rules would add changes to the second final file that are good enough (right : wrong on the test at least 0.6 : 1)?
Known tasks: 104 labelled + 188 practice short descriptions.  A right change counts 0.31 (such tasks are rarer in the test).  Only changes that the present main rule does not make are counted.
Usage: margin462.py.  Generative AI usage: written with help from Claude."""
import contextlib, csv, io, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); sys.argv = ["x"]; sys.path[:0] = [f"{O}/night", H]; csv.field_size_limit(10**9)
with contextlib.redirect_stdout(io.StringIO()): import eval445 as E
from option462 import value
lo, SAME, V = E.lo, E.SAME, E.V; K = lambda v: V.K(json.loads(v) if isinstance(v, str) else v)
FIRST = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(f"{O}/submission-v101.csv"))}; SECOND = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(f"{O}/e420/second101_order.csv"))}
P3 = E.load((("test", "_bP3"), ("orig", "_bP3"), ("short2", "_bP3"))); P9 = E.load((("test", "_bP9"), ("orig", "_bP9"), ("short2", "_bP9")))
def total(p, rest):
    got = [v for v in rest if v is not None]; return (lo(p) + SAME * sum(map(lo, got))) * (1 + len(got)) / (1 + SAME * len(got))
def table(X, F):
    """All comparisons with their evidence; p3 = the three forms with solved tasks in front."""
    rows = []
    for m in ("orig", "short2", "test"):
        for k, c in X[m].items():
            t = k.split("|")[0]; f = dict(F[m][k])
            for name, S in (("P3", P3), ("P9", P9)): q = S[m].get(k); f[name] = E.signal(q, "P") if q else None
            rows.append((m, t, c, f))
    return rows
R1, R2 = table(E.OLD, E.F_old), table(E.NEW_, E.F_new)
known = set(E.TASKS); main = {m: E.changes(E.OLD, E.F_old, m, "R0", math.log(3)) for m in ("orig", "short2", "test")}
def run(rows, rule):
    best = {}
    for m, t, c, f in rows:
        if t in main[m] or (m != "test" and (m, t) not in known): continue
        s = rule(f)
        if s is not None and s > best.get((m, t), (-99,))[0]: best[m, t] = (s, c)
    r = {"right": [], "wrong": [], "neither": []}; test = []
    for (m, t), (s, c) in best.items():
        if m == "test": test += [t[5:]] if K(c["new"]) != K(FIRST[t]) else []
        else: r[E.outcome(m, t, c)].append(("" if m == "orig" else "p") + t[5:])
    return r, sorted(test, key=int)
def allpos(p, lim): return lambda f: None if any(f[x] is None or f[x] <= 0 for x in ("J", p, "T")) else (lambda s: s if s >= lim else None)(total(f[p], (f["J"], f["T"])))
def summed(p, lim, veto=-9): return lambda f: None if f[p] is None or f["J"] is None or f["J"] <= veto else (lambda s: s if s >= lim else None)(total(f[p], (f["J"], f["T"])))
def clear(p, g, j): return lambda f: f[p] if f[p] is not None and f["J"] is not None and f[p] >= g and f["J"] > j else None
RULES = {**{f"all agree, {p}, {n}:1": allpos(p, math.log(n)) for p in ("P", "P9", "M") for n in (1, .5)},
         **{f"sum {p} {n}:1": summed(p, math.log(n)) for p in ("P", "P9", "M") for n in (10, 6, 3)},
         **{f"sum {p} {n}:1, J > -0.5": summed(p, math.log(n), -.5) for p in ("P", "P9", "M") for n in (3, 1)},
         **{f"clear {p} >= {g}, J > -0.5": clear(p, g, -.5) for p in ("P", "P9", "M", "P3") for g in (.3, .4, .5)}}
if __name__ == "__main__":
    now = [(.42, .42)] * 2; print(f"present second file: +{value(now)[0]:.2f}"); out = []
    for name, rows in (("comparisons of version 101", R1), ("with E448's new rivals", R2)):
        for rn, rule in RULES.items():
            r, test = run(rows, rule); a, b, n = .31 * len(r["right"]), len(r["wrong"]), .31 * len(r["neither"]); z = a + b + n; ex = [t for t in test if t not in ("534", "490")]
            v = value(now + [(a / z, b / z)] * len(ex)) if z else (0, 0); out.append((v[0], name, rn, r, a / b if b else float("inf"), ex, v[1]))
    for v, name, rn, r, o, ex, p in sorted(out, key=lambda x: -x[0])[:26]: print(f"+{v:.2f} ({p:.0%})  {name[:15]:15} | {rn:26} right {len(r['right'])} wrong {len(r['wrong'])} neither {len(r['neither'])} -> {o:.2f}:1 | test +{len(ex)}: {' '.join(ex)}")
