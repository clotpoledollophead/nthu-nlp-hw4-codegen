"""V83's rule count_one_number: where it applies, what it changes in the vote on the test and validation tasks, and what the labelled tasks say. Written with Claude."""
import csv, json, re, sys
sys.path.insert(0, ".."); csv.field_size_limit(10**9)
import rules58 as R, style79 as S, try73 as T
J = lambda p: [json.loads(l) for l in open(p)]; rx = re.compile(R._COUNT.pattern, re.I | re.S); kind = lambda v: type(v).__name__
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}; P, PV = json.load(open("../v77/pool_test.json")), json.load(open("../v77/pool_val.json"))
from collections import Counter
c = Counter()
for r in J("../../data/train.jsonl") + J("../../data/dev.jsonl"):
    d = r["prompt"].split("\n\nImplement")[0]
    if rx.search(d):
        x = [re.split(r"==", a, maxsplit=1)[1].strip()[:40] for a in (eval(r["test_list"]) if isinstance(r["test_list"], str) else r["test_list"])]; bad = any(y[:1] in "[({" for y in x); c[bad] += 1; print("LAB", r["task_id"], " ".join(d.split())[17:140], x[:3], "<-- LIST" if bad else "")
print("labelled: single values", c[False], "lists or dictionaries", c[True]); hit = [t for t in S.test if rx.search(S.D(S.test[t]))]
k = Counter("list/dict" if any(isinstance(v, (list, dict)) for v in F[t]) else "single" for t in hit); print("test tasks where it applies:", len(hit), dict(k), [t[5:] for t in hit if any(isinstance(v, (list, dict)) for v in F[t])])
miss = [t for t in S.test if t not in hit and re.search(r"\bcount\b|number of", S.D(S.test[t])) and any(isinstance(v, (list, dict)) for v in F[t])]; print("mentions a count but does not apply, answer is a list:", [(t[5:], " ".join(S.D(S.test[t]).split())[17:110]) for t in miss])
def veto(e):
    return {s: [[k, b or bool(k and any(isinstance(v, (list, dict)) for v in json.loads(k))), *z] for k, b, *z in v] if s in ("c7", "q3", "q35", "q3raw") else v for s, v in e.items()}
for name, pool in (("test", P), ("validation", PV)):
    for t, e in pool.items():
        d = S.D(S.test[t]) if t in S.test else e.get("desc") or ""
        if not d:
            r = LAB.get(t) if (LAB := globals().get("LAB") or {r["task_id"]: r for r in J("../../data/train.jsonl") + J("../../data/dev.jsonl")}) else None; d = r["prompt"].split("\n\nImplement")[0] if r else ""
        if d and rx.search(d):
            a, b = T.base76(e)[0], T.base76(veto(e))[0]
            if a != b: print(name, t, "|", " ".join(d.split())[17:130], "\n   before", str(a)[:140], "\n   after ", str(b)[:140])
