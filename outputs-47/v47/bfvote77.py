"""V77 experiment, last step: V76's vote plus the brute-force samples (bf77.py) with weight w each on the search tasks.
  python bfvote77.py POOL_VAL.json POOL_TEST.json [SOURCE=bf3]   prints validation accuracy and every changed test task"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, re, sys
from collections import Counter
from try73 import K, base76, score, winner

V, T = (json.load(open(p)) for p in sys.argv[1:3]); N = (sys.argv[3] if len(sys.argv) > 3 else "bf3").split("+")
Q = {r["task_id"]: r for r in map(json.loads, open("../../data/test.jsonl"))}
D = lambda r: re.sub(r"^Write a (python )?function (to|that|which) ", "", r["prompt"].split("\n\nImplement")[0])


def add(w, order=False):
    def f(e):
        w0, c = base76(e); B = [(k, w) for n in N for k, b, _ in e.get(n, []) if k and not b]
        return (w0, c) if w0 is None and not B or not B else winner([(k, x) for k, x in c.items()] + B)
    return f


V = {t: e for t, e in V.items() if e.get("ref") and any(e.get(n) for n in N)}
ok0, ids = score(V, base76); print(f"validation tasks with these samples: {len(ids)}; V76's vote right: {len(ok0)}")
for w in (2, 5, 10, 20, 40):
    ok, _ = score(V, add(w)); f = add(w); ch = []
    for t, e in T.items():
        if t in Q and any(e.get(n) for n in N):
            a, b = base76(e)[0], f(e)[0]
            if (K(json.loads(a)) if a else None) != (K(json.loads(b)) if b else None): ch.append((t, a, b))
    print(f"w={w}: validation {len(ok)} (+{len(ok - ok0)} -{len(ok0 - ok)}); test changes {len(ch)}: {' '.join(t[5:] for t, _, _ in ch)}")
for t, a, b in ch:
    A, B = json.loads(a) if a else None, json.loads(b); r = Q[t]; i = next(i for i in range(len(B)) if A is None or K(A[i]) != K(B[i]))
    print(f"  {t[5:]} | {D(r)[:200]}\n     {r['inputs'][i][:110]} : {json.dumps(A[i])[:90] if A else None} -> {json.dumps(B[i])[:90]}")
