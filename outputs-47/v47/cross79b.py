"""Reads cross79.json: test tasks where a program of a related task (description similarity) gives a losing candidate. No labels. Written with Claude."""
import csv, json, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, ".")
import style79 as S, try73 as T
K = T.K; Q = json.load(open("../v77/pool_test.json")); F = {r["task_id"]: K(json.loads(r["outputs"])) for r in csv.DictReader(open("../submission-v77.csv"))}
D = {**{t: S.D(r) for t, r in S.test.items()}, **{t: S.D(r) for t, r in S.solved.items()}}
STOP = set("a an the of to in is or and given if for with whether function python write find check return by from using not that it are on as be each".split())
W = {t: set(re.findall(r"[a-z0-9]+", d.lower())) - STOP for t, d in D.items()}
sim = lambda a, b: len(W[a] & W[b]) / max(1, len(W[a] | W[b]))
support, against = defaultdict(list), defaultdict(list)
for p, src, res in json.load(open("../v78/cross79.json")):
    for u, o in res:
        if u == p: continue
        try: k = K(json.loads(o))
        except (OverflowError, ValueError): continue
        (support if k == F[u] else against)[u].append((sim(p, u), p, src, k))
n = lambda k: len({json.dumps(x) for x in json.loads(k)})
rows = []
for u, a in against.items():
    c = Counter(k for s in ("c7", "q3", "q35") for k, b, _ in ((K(json.loads(x[0])) if x[0] else None, x[1], x[2]) for x in Q[u].get(s, [])) if k)
    s = max([x[0] for x in support[u]] or [0])
    for sm, p, src, k in a:
        if c.get(k, 0) >= 2 and n(k) > 1 and sm >= 0.3 and sm > s: rows.append((sm, u, p, src, k, c[k], c[F[u]], s))
rows.sort(reverse=True); seen = set()
print("conflicts:", len(rows), "tasks:", len({r[1] for r in rows}), "| tasks with support from another program:", len(support))
for sm, u, p, src, k, a, b, s in rows:
    if (u, k) in seen: continue
    seen.add((u, k)); print(f"{sm:.2f} {u[5:]} | {D[u][16:150]} || {src} {p[5:]} | {D[p][16:140]} || theirs ({a}) {k[:90]} | V77 ({b}) {F[u][:90]} | best support {s:.2f}")
