"""One model's answers on the 59 disputed labelled tasks: plain prompt against the new one (majority of 4 programs, right samples). Usage: lab1.py q3|q35 ANSWERS KIND. Written with Claude."""
import sys
from common216 import *
import schemes213 as V
from collections import Counter
m, path, kind = sys.argv[1:4]; ref = {t: V.K(v) for t, v in V.ref.items()}; maj = lambda L: (lambda c: c.most_common(1)[0][0] if c else None)(Counter(V.K(o) for o in L if o and not V.none(o))); store = O / "v87nb/outs87.json"; C = json.load(open(store)); D = {}; cut = 0; n = 0
for r in map(json.loads, open(path)):
    k, t = r["id"].split("|"); key = f"{path}|{r['id']}"; cut += sum(r["cut"]); n += len(r["cut"])
    if key not in C: C[key] = list(g["sandbox_pool"].map(lambda s: g["collect_outputs"](VAL[t], g["clean_code"](s, VAL[t])), r["texts"]))
    if t in V.VAL: D[t] = C[key]
json.dump(C, open(store, "w")); old = {t: V.VAL[t]["q35" if m == "q35" else "q3first"] for t in D}; a = {t for t in D if maj(old[t]) == ref[t]}; b = {t for t in D if maj(D[t]) == ref[t]}
print(f"{m} on {len(D)} labelled tasks: plain majority right {len(a)}, {kind} {len(b)} | better {' '.join(t[5:] for t in sorted(b - a))} | worse {' '.join(t[5:] for t in sorted(a - b))} | right samples plain {sum(V.K(o) == ref[t] for t in D for o in old[t] if o)}, {kind} {sum(V.K(o) == ref[t] for t in D for o in D[t] if o)} of {n} | reasoning cut {cut}/{n}")
