"""Vague titles (E207, 128 tasks): the 7B and the reasoning models each agree firmly, but on different answers. Who is right, by how firm the 7B is? (Truth = V80's answer to
the exact description.) Written with Claude."""
import csv, json
from collections import Counter
import try73 as T
csv.field_size_limit(10**9); Z7, Z3, Z35 = (json.load(open(f"../v83/{x}.json")) for x in ("c7", "q3", "q35"))
def KK(k):
    try: return T.K(json.loads(k))
    except OverflowError: return k
F = {r["task_id"]: KK(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
def maj(ks):
    c = Counter(KK(k) for k in ks if k); return c.most_common(1)[0] if c else (None, 0)
for lo in (7, 6, 5):
    for a, b in ((0, .5), (.5, .8), (.8, 1.01)):
        c = Counter(); L = []
        for t in Z3:
            if t not in Z35 or t not in Z7: continue
            x, m = maj(Z3[t] + Z35[t]); y, k = maj(Z7[t]); s = k / max(1, len(Z7[t]))
            if x and y and x != y and m >= lo and a <= s < b: w = "reasoning" if x == F[t] else "7B" if y == F[t] else "neither"; c[w] += 1; L.append(f"{t[5:]}:{w}({m}/8,{k}/{len(Z7[t])})")
        print(f"reasoning at least {lo}/8, 7B's majority {a:.0%}-{min(b,1):.0%}: {dict(c)}", " ".join(L) if lo == 7 or b > 1 else "")
