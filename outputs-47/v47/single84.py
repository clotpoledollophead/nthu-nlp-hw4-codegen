"""Each source alone on the labelled tasks (128 with a reference), to see which of the three models a new one could replace. CPU only. Written with Claude."""
import json
from collections import Counter
import try73 as T
V = json.load(open("../v77/pool_val.json")); REF = json.load(open("../e209/ref.json"))
def KK(k):
    try: return T.K(json.loads(k))
    except OverflowError: return k
R = {t: KK(v if isinstance(v, str) else json.dumps(v)) for t, v in REF.items() if t in V}
def maj(ks):
    c = Counter(KK(k) for k in ks if k and not T.none(k)) or Counter(KK(k) for k in ks if k); return c.most_common(1)[0][0] if c else None
S = {s: {t: [KK(k[0]) for k in V[t].get(s, []) if k[0]] for t in R} for s in ("c7", "q3", "q3raw", "q35")}
for s in S: print(f"{s:6} answers per task {Counter(len(V[t].get(s, [])) for t in R).most_common(2)} | majority right {sum(maj(S[s][t]) == R[t] for t in R)} | right at least once {sum(R[t] in S[s][t] for t in R)} | share of right answers {sum(sum(k == R[t] for k in S[s][t]) / max(1, len(S[s][t])) for t in R) / len(R):.3f}")
vote = {t: KK(T.base76(V[t])[0]) for t in R}; print("vote right", sum(vote[t] == R[t] for t in R), "| right at least once in any source", sum(any(R[t] in S[s][t] for s in S) for t in R))
def without(s, t): e = dict(V[t]); e[s] = []; return T.base76(e)
for s in ("c7", "q3", "q35"):
    n = 0
    for t in R:
        try: v = without(s, t); n += v is not None and v[0] is not None and KK(v[0]) == R[t]
        except Exception as x: pass
    print(f"vote without {s}: {n}")
print("majority of q3raw + q35:", sum(maj(S["q3raw"][t] + S["q35"][t]) == R[t] for t in R))
