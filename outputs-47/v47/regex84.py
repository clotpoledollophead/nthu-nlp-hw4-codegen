"""Pattern / regex tasks among the test tasks with the original wording: does V80 answer booleans or texts, and what do the exact descriptions of the similar tasks say? Written with Claude."""
import csv, json, re
from collections import Counter
import style79 as S
csv.field_size_limit(10**9); F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}; EXTRA = {"MBPP/" + x for x in open("../v83/ids2.txt").read().split()}
W = re.compile(r"regex|regular expression|\bmatch|pattern|starts? with|ends? with|begins? with|validat|\bvalid\b|contains? (only|a |an |any)|followed by|vowel|e-?mail|sequence of|end (alpha|num)|start(ing)? and end", re.I); n = Counter()
for t in F:
    d = " ".join(S.D(S.test[t]).split()); orig = S.original(S.D(S.test[t])) > 0 and t not in EXTRA
    if W.search(d) or re.search(r"match|regex|pattern|valid|check_(str|char|alph|sub)", S.test[t]["entry_point"]):
        kind = "bool" if all(isinstance(v, bool) for v in F[t]) else "text" if all(isinstance(v, str) for v in F[t]) else "other"; n[("original" if orig else "exact", kind)] += 1
        if orig and kind in ("bool", "text"): print(t[5:], kind, S.test[t]["entry_point"], "|", d[:170], "|", json.dumps(F[t])[:70])
print(dict(n))
