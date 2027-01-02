"""E466 preparation: which test answers could still change if one of the three signs (P = plain continuations, J = quick comparison, T = slower look) became better?  The main rule wants all three positive and odds of 3:1.
Lists every other answer for which two signs support it and the third does not (or was never asked), for the known tasks too.  Usage: reach466.py.  Generative AI usage: written with help from Claude."""
import contextlib, csv, io, json, math, os, sys
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); sys.argv = ["x"]; sys.path[:0] = [f"{O}/night"]; csv.field_size_limit(10**9)
with contextlib.redirect_stdout(io.StringIO()): import eval445 as E
K = lambda v: E.V.K(json.loads(v) if isinstance(v, str) else v); A = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(f"{O}/submission-v101.csv"))}; known = set(E.TASKS)
T = {r["task_id"]: r for r in map(json.loads, open(f"{O}/../data/test.jsonl"))}; s_ = lambda v, n=58: json.dumps(v, ensure_ascii=False)[:n]
r2 = lambda x: "  - " if x is None else f"{x:+.2f}"
seen = {}
for X, F in ((E.OLD, E.F_old), (E.NEW_, E.F_new)):
    for m in ("orig", "short2", "test"):
        for k, c in X[m].items():
            t = k.split("|")[0]; f = F[m][k]
            if m == "test" and K(c["old"]) != K(A[t]): continue
            if m != "test" and (m, t) not in known: continue
            P = f["P"] if f["M"] is None else max(f["P"], f["M"]); seen[m, t, c["new"]] = dict(P=f["P"], M=f["M"], J=f["J"], T=f["T"], c=c)
def open_sign(f):
    pos = {x: (f[x] is not None and f[x] > 0) for x in "PJT"}; n = sum(pos.values())
    return None if n != 2 else next(x for x in "PJT" if not pos[x])
C = {m: Counter() for m in ("orig", "short2", "test")}; rows = {}
for (m, t, new), f in seen.items():
    o = open_sign(f)
    if o is None: C[m]["all three" if all(f[x] is not None and f[x] > 0 for x in "PJT") else "fewer than two"] += 1; continue
    o += " never asked" if f[o] is None else ""; C[m][o + ("" if m == "test" else " / " + E.outcome(m, t, f["c"]))] += 1; rows.setdefault((m, o), []).append((t, f))
for m in C: print(m, dict(sorted(C[m].items())))
for (m, o), v in sorted(rows.items()):
    if m != "test": continue
    print(f"\n== test: only {o} is missing ({len({t for t, _ in v})} tasks)")
    for t, f in sorted(v, key=lambda x: -(min(y for y in (x[1]["P"], x[1]["J"], x[1]["T"]) if y is not None))):
        new, old = json.loads(f["c"]["new"]), json.loads(A[t]); i = next((i for i in range(len(old)) if json.dumps(new[i]) != json.dumps(old[i])), 0); print(f"  {t[5:]:4} P {r2(f['P'])} J {r2(f['J'])} T {r2(f['T'])} | ours {s_(old[i], 46):46} | other {s_(new[i], 46):46} | {T[t]['prompt'].partition(chr(10))[0][:95]}")
# the wider circle: the 7B prefers the other answer (P or M > 0) but the judge does not, or the judge prefers it and the 7B is nearly undecided
print("\n\n== wider circle (test)"); wide = {}
for (m, t, new), f in seen.items():
    if m != "test" or f["P"] is None: continue
    p = max(x for x in (f["P"], f["M"]) if x is not None); j = f["J"]; n = sum(x is not None and x > 0 for x in (f["P"], f["J"], f["T"]))
    if n >= 2: continue
    if p > 0 or (j is not None and j > 0 and p > -.35) or (j is not None and j > -.3 and p > -.15): wide.setdefault(t, []).append((p + (j or 0) * .5, f))
for t, v in sorted(wide.items(), key=lambda x: -max(y[0] for y in x[1])):
    old = json.loads(A[t]); print(f"{t[5:]:4} {T[t]['prompt'].partition(chr(10))[0][:150]}")
    for q, f in sorted(v, key=lambda x: -x[0])[:3]:
        new = json.loads(f["c"]["new"]); i = next((i for i in range(len(old)) if json.dumps(new[i]) != json.dumps(old[i])), 0); print(f"       P {r2(f['P'])} M {r2(f['M'])} J {r2(f['J'])} T {r2(f['T'])} | call {i + 1} {str(T[t]['inputs'][i] if isinstance(T[t]['inputs'], list) else '')[:44]:44} | ours {s_(old[i], 44):44} | other {s_(new[i], 50)}")
print(len(wide), "tasks in the wider circle")
