"""E327 (count only): complete results that at least two of the eight hand-worked answers of a task give and that are no rival yet. Does some saved program return them (7B programs under the 10% limit, any prompt)? right = labelled reference / reading list / version 85's answer for the 24 affected tasks (coverage only)."""
import os, sys, json
O_ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"; sys.argv = ["x", "e303/out_q3.jsonl:e303/calls303.jsonl,e303/out_q35.jsonl:e303/calls303.jsonl"]; os.environ["TAG"] = "_a92"; O_ = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"
exec(open("/tmp/claude-1037/s/880155380459/scratchpad/handwit.py").read().split("X, n = {}, {}")[0])
from collections import Counter, defaultdict
HW, BAD_ = H, BAD
sys.path[:0] = [f"{O_}/e213", f"{O_}/e221"]; cwd = os.getcwd(); os.chdir(f"{O_}/e244"); from common213 import *; os.chdir(cwd)
own = json.load(open(f"{O_}/v89nb/own89.json")); rows = {"orig": ROW, "style": VAL, "test": ROW}
KK = lambda o: V.K(o)
T = defaultdict(dict)  # results by hand
for (m, t), L_ in HW.items():
    if t not in rows[m]: continue
    x = rows[m][t]["inputs"]; N = len(x) if isinstance(x, list) else len(json.loads(x)); c = Counter()
    for v in L_:
        if len(v) == N and all(i in v and v[i] is not BAD_ for i in range(N)):
            try: c[KK([v[i] for i in range(N)])] += 1
            except OverflowError: pass
    T[m, t] = {k: n for k, n in c.items() if n >= 2}
riv = defaultdict(set)
for m in C:
    for k, c in C[m].items(): riv[m, k.split("|")[0]] |= {KK(json.loads(c["new"])), KK(json.loads(c["old"]))}
todo = {(m, t): {k: n for k, n in d.items() if k not in riv[m, t]} for (m, t), d in T.items()}; todo = {k: v for k, v in todo.items() if v}
print("tasks with a twice-worked complete result:", Counter(m for (m, t), d in T.items() if d), "| of these with one that is no rival yet:", Counter(m for m, _ in todo))
P = defaultdict(lambda: defaultdict(list))
for name, files in {"names7b": ["e315/out_test.7b", "e315/out_lab.7b"], "nocalls": ["e324/out_nocalls"], "cpp": ["e324/out_cpp"], "direct": ["e292/out_test.0", "e292/out_test.1"]}.items():
    for f in files:
        p = f"{O_}/{f}.jsonl"
        if not os.path.exists(p): print("no file", f); continue
        for r in map(json.loads, open(p)):
            a = r["id"].split("|"); a = a[1:] if a[0] in ("C", "V", "S") else a
            if (a[0], a[1]) in todo: P[a[0], a[1]][name] += r["texts"]
hits = defaultdict(list)
for m in ("test", "style", "orig"):
    RC = json.load(open(f"{O_}/v89nb/cache/runs_{m}.json"))
    for k, o in RC.items():
        t = k.split("\0", 1)[0]
        if (m, t) in todo and o:
            try: q = KK(o)
            except Exception: continue
            if q in todo[m, t]: hits[m, t, q].append("saved")
def run(it):
    (m, t), name, x = it
    try: c = g["clean_code"](x, rows[m][t]); o = g["collect_outputs"](rows[m][t], c) if c else []; return V.K(o) if o and not V.none(o) else None
    except Exception: return None
items = [(k, n, x) for k, D in P.items() for n, X in D.items() for x in X]; print(len(items), "programs to run")
for it, q in zip(items, g["sandbox_pool"].map(run, items)):
    if q in todo[it[0]]: hits[(*it[0], q)].append(it[1])
for (m, t, q), h in sorted(hits.items()):
    ref = {V.K(L[m][t]["ref"])} if m != "test" else (OK.get(t, set()) | ({V.K(V.V85[t])} if t in KN else set()))
    print(m, t, "own" if m == "orig" or (m == "test" and own.get(t)) else "exact", "| by hand", todo[m, t][q], "| programs", dict(Counter(h)), "|", ("RIGHT" if q in ref else "not right" if ref else "?"), "|", str(q)[:110])
