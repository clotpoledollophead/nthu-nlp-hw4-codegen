"""E216 follow-up on saved answers: do several prompt kinds together find V85's answer (proxy) on the 24 affected tasks more often than one kind? Weights: 7B 1 per program, thinking models 10.
Written with Claude."""
import itertools, sys
from common216 import *
import schemes213 as V
from collections import Counter
good = {t: V.K(V.V85[t]) for t in KNOWN}; X = {}
for m in ("q35", "q3"):
    C = json.load(open(f"outs216_{m}.json"))
    for k, o in C.items(): kind, t = k.split("|"); X.setdefault((m, {"P": "guide"}.get(kind, kind)), {})[t] = o
    X[m, "plain"] = {t: V.TEST[t]["q35" if m == "q35" else "q3"] for t in KNOWN}
kinds = ["plain", "guide", "E", "S"]; res = []
def win(t, use, w7=1, w=10):
    c, first = Counter(), {}
    for o in V.TEST[t]["c7"]:
        if o and not V.none(o): c[V.K(o)] += w7; first.setdefault(V.K(o), len(first))
    for u in use:
        for o in X[u].get(t, []):
            if o and not V.none(o): c[V.K(o)] += w; first.setdefault(V.K(o), len(first))
    return max(c, key=lambda k: (c[k], -first[k])) if c else None
all_ = [(m, k) for m in ("q35", "q3") for k in kinds]
for n in range(1, 9):
    for use in itertools.combinations(all_, n):
        for w in (3, 5, 10):
            ok = [t for t in KNOWN if win(t, use, 1, w) == good[t]]; res.append((len(ok), use, w, ok))
res.sort(key=lambda r: -r[0]); print("best mixes (chosen on these very tasks, so optimistic):")
for r in res[:6]: print(r[0], " ".join("+".join(u) for u in r[1]), "weight", r[2], "|", " ".join(t[5:] for t in r[3]))
for name, use in {"plain, both": [(m, "plain") for m in ("q35", "q3")], "E, both": [(m, "E") for m in ("q35", "q3")], "plain + E": [(m, k) for m in ("q35", "q3") for k in ("plain", "E")], "plain + E + S + guide": all_, "E + S + guide": [u for u in all_ if u[1] != "plain"], "E + guide": [u for u in all_ if u[1] in ("E", "guide")]}.items(): print(f"{name:24s}", {w: sum(win(t, use, 1, w) == good[t] for t in KNOWN) for w in (3, 5, 10)})
some = {t for t in KNOWN for u in all_ for o in X[u].get(t, []) if o and V.K(o) == good[t]} | {t for t in KNOWN if any(o and V.K(o) == good[t] for o in V.TEST[t]["c7"])}; print("V85's answer appears in at least one program:", len(some), "| never:", [t[5:] for t in KNOWN if t not in some])
