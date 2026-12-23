"""Idea N: candidate groups that are nearly equal to V77's answer: (a) numbers within 1 % (constant, rounding, stopping rule), (b) same text
apart from letter case, spaces or punctuation, (c) same items in another order, (d) same items with another nesting. Written with Claude."""
import csv, json, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, ".")
import style79 as S, try73 as T
K = T.K; Q = json.load(open("../v77/pool_test.json")); F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v77.csv"))}
def flat(v):
    if isinstance(v, list): return [y for x in v for y in flat(x)]
    if isinstance(v, dict): return [y for k, x in v.items() for y in [k, *flat(x)]]
    return [v]
num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
def kind(a, b):
    x, y = flat(a), flat(b)
    if len(x) == len(y) and all(type(p) == type(q) or (num(p) and num(q)) for p, q in zip(x, y)):
        if any(num(p) for p in x) and all((abs(p - q) <= 0.01 * max(abs(p), abs(q), 1e-9)) if num(p) else p == q for p, q in zip(x, y)) and x != y: return "a number"
    sx, sy = [str(p) for p in x], [str(p) for p in y]
    if len(sx) == len(sy) and any(isinstance(p, str) for p in x) and all(re.sub(r"\W|_", "", p).lower() == re.sub(r"\W|_", "", q).lower() for p, q in zip(sx, sy)) and x != y: return "b text form"
    if x == y or sx == sy: return "d nesting" if a != b else None
    if sorted(sx) == sorted(sy) and len(a) == len(b) and all(sorted(map(str, flat(p))) == sorted(map(str, flat(q))) for p, q in zip(a, b)): return "c order"
    return None
g = defaultdict(list)
for t, f in F.items():
    c = defaultdict(Counter); raw = {}
    for s in ("c7", "q3", "q35"):
        for x, b, _ in Q[t].get(s, []):
            if x: k = K(json.loads(x)); c[k][s] += 1; raw[k] = json.loads(x)
    v = K(f); tot = lambda k: sum(c[k][s] * w for s, w in (("c7", 1), ("q3", 10), ("q35", 10)))
    for k in c:
        if k != v and tot(k) >= 6 and kind(f, raw[k]): g[kind(f, raw[k])].append((tot(k), t, dict(c[v]), dict(c[k]), raw[k]))
for n in sorted(g):
    print("==", n, len(g[n]))
    for w, t, a, b, r in sorted(g[n], key=lambda z: -z[0]): print(f"  {t[5:]} {S.original(S.D(S.test[t])):+.0f} {S.D(S.test[t])[8:170]} | V77 {a} {json.dumps(F[t])[:120]} | other {b} {json.dumps(r)[:120]}")
