"""Plain completions of the different models on the 23 affected tasks with stored completions (V85's answer as a proxy) and on the labelled tasks: favourite result right? Usage: plain241.py. Written with Claude."""
from form241 import *
if __name__ == "__main__":
    P = Q3.POOL["known"]; print("models:", list(RAWS))
    for t in sorted(P, key=lambda t: int(t[5:])):
        y = V.K(V.V85[t]); L_ = []
        for m in RAWS: o, p = favourite(RAWS[m]["known"].get(t, [])); n = sum(V.K(x) == y for x in RAWS[m]["known"].get(t, []) if x); L_.append(f"{m} {n:2d}/40{'*' if o is not None and V.K(o) == y else ' '}(top {p:.2f})")
        print(f"  {t[5:]:>4}", " | ".join(L_))
    for m in RAWS: print(m, "favourite right:", {s: sum(o is not None and V.K(o) == Q3.RIGHT[s][t] for t in Q3.POOL[s] for o in [favourite(RAWS[m][s].get(t, []))[0]]) for s in ("orig", "style", "known")})
    ms = list(RAWS)
    for c in [c for n in (2, 3) for c in itertools.combinations(ms, n)]:
        r = {}
        for s in ("orig", "style", "known"):
            r[s] = 0
            for t in Q3.POOL[s]:
                d = Counter(); [d.update({V.K(o): 1 / max(len(RAWS[m][s].get(t, [])), 1)}) for m in c for o in RAWS[m][s].get(t, []) if o and not V.none(o)]; r[s] += bool(d) and d.most_common(1)[0][0] == Q3.RIGHT[s][t]
        print("  together", "+".join(c), r)
