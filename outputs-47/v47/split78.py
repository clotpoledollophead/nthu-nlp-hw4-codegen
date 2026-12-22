"""V78 evidence, part 3: when the 7B's clear majority and the two reasoning models disagree, who matches the reference?
Validation set only (train/dev references). Also: test tasks whose candidate groups differ only in a special value. Written with Claude."""
import json, re, sys
from collections import Counter
sys.path.insert(0, ".")
import try73 as T
P = json.load(open("../v77/pool_val.json")); K = T.K
def top(e, s):
    c = Counter(k for k, b, _ in e.get(s, []) if k); return c.most_common(1)[0] if c else (None, 0)
rows = []
for t, e in P.items():
    if not e.get("ref"): continue
    ref = K(e["ref"]); a, na = top(e, "c7"); b, nb = top(e, "q3"); c, nc = top(e, "q35"); w = T.base76(e)[0]
    n7 = len(e["c7"]); eq = lambda x: x is not None and K(json.loads(x)) == ref
    rows.append((t, na / n7, a, b, c, w, eq(a), eq(b), eq(c), eq(w)))
same = lambda x, y: x is not None and y is not None and K(json.loads(x)) == K(json.loads(y))
for lo in (0.5, 0.7, 0.85):
    d = [r for r in rows if r[1] >= lo and same(r[3], r[4]) and not same(r[2], r[3])]
    print(f"7B majority >= {lo:.0%}, both reasoning models agree on something else: {len(d)} tasks | 7B right {sum(r[6] for r in d)}, reasoning right {sum(r[7] for r in d)}, neither {sum(not r[6] and not r[7] for r in d)}", [r[0] for r in d])
SENT = lambda v: v is None or v is False or (type(v) in (int, float) and v in (-1, 0)) or v in ("", "None", "-1") or v == []
def only_special(x, y):
    """The two answers differ, and only at calls where both give a special value."""
    x, y = json.loads(x), json.loads(y); d = [(p, q) for p, q in zip(x, y) if K([p]) != K([q])]
    return bool(d) and len(d) < len(x) and all(SENT(p) and SENT(q) for p, q in d)
print("\nvalidation tasks where a candidate group differs from the winner only in special values:")
for r in rows:
    e = P[r[0]]; g = Counter(k for s in ("c7", "q3", "q35") for k, b, _ in e.get(s, []) if k)
    alt = [(k, n) for k, n in g.items() if r[5] and only_special(r[5], k)]
    if alt: print(r[0], "winner", r[5][:90], g[r[5]], "right" if r[9] else "WRONG", "| others", [(k[:90], n, "right" if K(json.loads(k)) == K(e["ref"]) else "wrong") for k, n in sorted(alt, key=lambda x: -x[1])[:3]])
print("\ntest tasks where a candidate group differs from V77's answer only in special values:")
import csv
F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v77.csv"))}; Q = json.load(open("../v76/pool_test.json"))
D = {r["task_id"]: r["prompt"].split("\n\nImplement")[0] for r in map(json.loads, open("../../data/test.jsonl"))}
for t, f in F.items():
    g = Counter(k for s in ("c7", "q3", "q35") for k, b, _ in Q[t].get(s, []) if k)
    alt = [(k[:80], n) for k, n in g.items() if len(json.loads(k)) == len(json.loads(f)) and only_special(f, k)]
    if alt: print(t[5:], "|", D[t][:150].replace("\n", " "), "| V77", f[:80], "| others", sorted(alt, key=lambda x: -x[1])[:3])
print("\ncapital letters in the samples of 159:")
for s in ("c7", "q3", "q35"):
    v = [json.loads(k) for k, b, _ in Q["MBPP/159"][s] if k]; print(s, "capital", sum(all(isinstance(x, str) and x[:1].isupper() for x in o) for o in v), "lower", sum(all(isinstance(x, str) and x[:1].islower() for x in o) for o in v), "of", len(v))
