"""How much could a better vote still gain? Labelled tasks (train + dev, 128 with a reference): V77's vote, the share of the weighted votes behind it, and whether the right
answer was among the samples at all. CPU only, no test answers involved. Written with Claude."""
import json, sys
from collections import Counter
import try73 as T
V = json.load(open("../v77/pool_val.json")); REF = {t: v for t, v in json.load(open("../e209/ref.json")).items()}
def KK(k):
    try: return T.K(json.loads(k))
    except OverflowError: return k
W = {"c7": 1, "q3": 10, "q35": 10}; rows = []
for t, e in V.items():
    if t not in REF: continue
    r = KK(json.dumps(REF[t])) if not isinstance(REF[t], str) else KK(REF[t]); b = T.base76(e); v = KK(b[0]) if b else None; c = Counter()
    for s, w in W.items():
        for k, *_ in e.get(s, []):
            if k and not T.none(k): c[KK(k)] += w
    tot = sum(c.values()) or 1; rows.append((t, v == r, c[v] / tot, c[r] / tot, [x[0] for x in c.most_common(3)].index(r) + 1 if r in [x[0] for x in c.most_common(3)] else 0))
print("labelled tasks", len(rows), "| vote right", sum(r[1] for r in rows))
for lo, hi in ((0, .5), (.5, .8), (.8, .999), (.999, 2)):
    R = [r for r in rows if lo <= r[2] < hi]; print(f"  share of the votes {lo:.0%}-{min(hi,1):.0%}: {len(R)} tasks, right {sum(r[1] for r in R)}; wrong ones where the right answer was sampled: {sum(not r[1] and r[3] > 0 for r in R)}")
print("  wrong tasks (share of the vote's answer, share of the right answer):", [(r[0][5:], round(r[2], 2), round(r[3], 2)) for r in rows if not r[1]])
