"""Idea R: rare candidates (1 or more samples, no rule broken) of the original-wording tasks that return lists, text or dictionaries: does
one of them fit the description better than V77's answer? Reading list, no labels. Written with Claude."""
import csv, json, sys
from collections import Counter, defaultdict
sys.path.insert(0, ".")
import style79 as S, try73 as T
Q = json.load(open("../v77/pool_test.json")); F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v77.csv"))}
ids = json.load(open("../v78/original79.json")); a, b = map(int, sys.argv[1:]); n = 0; J = lambda v: json.dumps(v, ensure_ascii=False).replace(".0,", ",").replace(".0]", "]")
sel = [t for t in ids if any(isinstance(x, (list, dict, str)) for x in F[t])]
print(len(sel), "tasks return lists, text or dictionaries")
for t in sel[a:b]:
    v = T.K(F[t]); c = defaultdict(Counter)
    for s in ("c7", "q3", "q35"):
        for x, bad, _ in Q[t].get(s, []):
            if x and not bad: c[T.K(json.loads(x))][{"c7": "7B", "q3": "Q3", "q35": "Q3.5"}[s]] += 1
    o = [(k, m) for k, m in c.items() if k != v and not all(y is None for y in json.loads(k))]
    if not o: continue
    n += 1; print(f"{t[5:]} {S.D(S.test[t])[17:140]} | {S.test[t]['inputs'][0][:80]} | V77 {J(F[t][0])[:80]} || " + " || ".join(f"{'+'.join(f'{q}x{z}' for q, z in m.items())} {J(json.loads(k)[0])[:62] if T.K(json.loads(k)[0]) != T.K(F[t][0]) else 'same 1st; ' + next((J(p)[:50] + ' vs ' + J(q)[:50] for p, q in zip(json.loads(k), F[t]) if T.K(p) != T.K(q)), '')}" for k, m in sorted(o, key=lambda z: -sum(z[1].values()))[:6]))
print(n)
