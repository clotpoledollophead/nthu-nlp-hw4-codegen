"""E462: does the judge's own answer "both results fit the sentence" mark the changes that are close to a coin flip?
Reads the stored step 9 answers (four probabilities per answer: old, new, both, neither) of the short descriptions.  Usage: open462.py.  Generative AI usage: written with help from Claude."""
import contextlib, csv, io, json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); sys.argv = ["x"]; sys.path[:0] = [f"{O}/night", H]; csv.field_size_limit(10**9)
with contextlib.redirect_stdout(io.StringIO()): import eval445 as E
FIRST = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(f"{O}/submission-v101.csv"))}; K = lambda v: E.V.K(json.loads(v) if isinstance(v, str) else v)
main = {m: E.changes(E.OLD, E.F_old, m, "R0", math.log(3)) for m in ("orig", "short2", "test")}; known = set(E.TASKS)
def raw(m, tag):
    D = {}
    for r in map(json.loads, open(f"{O}/v89nb/cache/dump_with_rules_{m}{tag}.jsonl")):
        k, order = r["key"].rsplit("|", 1)
        for p in r.get("p") or []:
            old, new = (p["a"], p["b"]) if order == "old first" else (p["b"], p["a"]); D.setdefault(k, []).append((old, new, p["both"], p["neither"]))
    return {k: np.mean(v, 0) for k, v in D.items()}
RAW = {"orig": raw("orig", "_m16"), "short2": raw("short2", "_m16"), "test": raw("test", "_d446")}
rows = []; bad = 0; miss = 0
for m in ("orig", "short2", "test"):
    for k, c in E.OLD[m].items():
        t = k.split("|")[0]; q = RAW[m].get(k)
        if m != "test" and (m, t) not in known: continue
        if q is None: miss += 1; continue
        f = E.F_old[m][k]
        if f["J"] is None or abs((q[1] - q[0]) - f["J"]) > .02: bad += 1
        rows.append((m, t, k, c, f, q))
print("comparisons:", len(rows), "| without raw answers:", miss, "| raw answers differ from the stored J:", bad)
def kind(m, t, c): return E.outcome(m, t, c)
know = [r for r in rows if r[0] != "test"]
for name, g in (("both", lambda q: q[2]), ("both + neither", lambda q: q[2] + q[3])):
    print(f"\nshare of the probability on '{name}': mean of right / wrong / neither rivals:", {o: round(float(np.mean([g(q) for m, t, k, c, f, q in know if kind(m, t, c) == o])), 3) for o in ("right", "wrong", "neither")})
    for lo_, extra in ((.1, None), (.2, None), (.3, None), (.5, None), (.2, "P"), (.2, "T"), (.2, "J")):
        best = {}
        for m, t, k, c, f, q in rows:
            if t in main[m] or g(q) < lo_ or (extra and (f[extra] is None or f[extra] <= 0)): continue
            s = g(q) + (f["J"] or 0) * .01
            if s > best.get((m, t), (-9,))[0]: best[m, t] = (s, c)
        r = {"right": [], "wrong": [], "neither": []}; test = []
        for (m, t), (s, c) in best.items():
            if m == "test": test += [t[5:]] if K(c["new"]) != K(FIRST[t]) else []
            else: r[kind(m, t, c)].append(("" if m == "orig" else "p") + t[5:])
        a, b = .31 * len(r["right"]), len(r["wrong"]); print(f"  >= {lo_}{' and ' + extra + ' > 0' if extra else '':10} right {len(r['right']):2} wrong {len(r['wrong']):2} neither {len(r['neither']):2} -> {a / max(b, .01):.2f}:1 | right: {' '.join(r['right'])} | test {len(test)}: {' '.join(sorted(test, key=int))}")
