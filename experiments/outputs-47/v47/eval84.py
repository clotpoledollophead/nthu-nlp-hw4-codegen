"""E210: score a trial model on the 128 labelled tasks: alone, and in the place of each of the three models in V77's vote (115). Usage: eval84.py ANSWERS.json (from
clause82.py eval). The rule was fixed before any result: at least 118 of 128 in one of the three places. CPU only. Written with Claude."""
import json, sys
from collections import Counter
import try73 as T
V = json.load(open("../v77/pool_val.json")); REF = json.load(open("../e209/ref.json")); N = json.load(open(sys.argv[1]))
def KK(k):
    try: return T.K(json.loads(k))
    except OverflowError: return k
R = {t: KK(v if isinstance(v, str) else json.dumps(v)) for t, v in REF.items() if t in V and t in N}
def maj(ks):
    c = Counter(KK(k) for k in ks if k and not T.none(k)) or Counter(KK(k) for k in ks if k); return c.most_common(1)[0] if c else (None, 0)
right = lambda e, t: (lambda v: v is not None and v[0] is not None and KK(v[0]) == R[t])(T.base76(e))
base = {t: right(V[t], t) for t in R}; print(len(R), "tasks | V77's vote", sum(base.values()), "| alone: majority right", sum(maj(N[t])[0] == R[t] for t in R), "| right at least once", sum(any(k and KK(k) == R[t] for k in N[t]) for t in R))
for s, reps in (("q35", 1), ("q3", 1), ("c7", 10)):
    new = {t: right(dict(V[t], **{s: [[k, False, False] for k in N[t] if k] * reps}), t) for t in R}
    print(f"in the place of {s}: {sum(new.values())} | better {[t[5:] for t in R if new[t] and not base[t]]} worse {[t[5:] for t in R if base[t] and not new[t]]}")
seen = lambda t: any(x[0] and KK(x[0]) == R[t] for s in ("c7", "q3", "q3raw", "q35") for x in V[t].get(s, []))
for t in R:
    if not base[t]: m = maj(N[t]); print(f"   wrong in V77: {t[5:]:4} right answer sampled before: {seen(t)} | by this model {sum(bool(k) and KK(k) == R[t] for k in N[t])}/{len(N[t])} | its majority {str(m[0])[:70]} {m[1]} | truth {R[t][:70]}")
