"""How many of the 600 test answers of V87 (preview from the saved answers, V87 itself is not finished) equal V77's, V80's and V85's. Preview = V87's base vote; the search step and the final
checks are taken from V85 where the programs' vote is the same. Written with Claude."""
import sys; sys.path.insert(0, "../e216")
from common216 import *
import csv, schemes213 as V
from collections import Counter
S = {v: {r["task_id"]: V.K(json.loads(r["outputs"])) for r in csv.DictReader(open(O / f"submission-v{v}.csv"))} for v in ("77", "80", "85", "31")}
base = {t: V.K(V.answer(V.TEST[t])) for t in V.TEST}; base["MBPP/838"] = "not decided yet"
second = {}
C = {m: json.load(open(f"../e216/outs216_{m}.json")) for m in ("q35", "q3")}
def tally(m, extra):
    c, first = Counter(), {}
    for o, w in [(o, 1) for o in m["c7"]] + [(o, 10) for o in m["q3"]] + [(o, 10) for o in extra]:
        if o and not V.none(o): k = V.K(o); c[k] += w; first.setdefault(k, len(first))
    return max(c, key=lambda k: (c[k], -first[k]))
for t in KNOWN: second[t] = tally(V.TEST[t], C["q35"].get(f"ES|{t}", []) + C["q3"].get(f"ES|{t}", []))
now = {**base, **second}; same = lambda a, b: sum(a[t] == b[t] for t in b)
print("of 600:", {f"V{a} = V{b}": same(S[a], S[b]) for a, b in (("77", "80"), ("80", "85"), ("77", "85"))})
for name, p in (("V87 without the second look", base), ("V87 with the second look on the affected tasks", now)): print(name, {f"= V{v}": same(p, S[v]) for v in S}, "| affected tasks equal to V80:", sum(p[t] == S["80"][t] for t in KNOWN), "of 24, to V77:", sum(p[t] == S["77"][t] for t in KNOWN))
d = [t for t in S["80"] if now[t] != S["80"][t]]; print("different from V80:", len(d), "| affected:", [t[5:] for t in d if t in KNOWN], "| other:", [t[5:] for t in d if t not in KNOWN]); d = [t for t in S["77"] if now[t] != S["77"][t]]; print("different from V77:", len(d), "| affected:", [t[5:] for t in d if t in KNOWN], "| other:", [t[5:] for t in d if t not in KNOWN])
