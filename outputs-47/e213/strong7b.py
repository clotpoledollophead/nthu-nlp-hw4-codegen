"""E213: general rule "a clear majority of the 7B (which sees solved examples) decides" on the original descriptions: test = answers equal to V85 (proxy), labelled = right answers. Written with Claude."""
import schemes213 as V
from collections import Counter
def top(outs):
    c = Counter(V.K(o) for o in outs if o and not V.none(o)); return c.most_common(1)[0] if c else (None, 0)
def rule(m, th, agree=7, **kw):
    a = V.K(V.answer(m, agree=0, **kw)); k7, n7 = top(m["c7"]); kr, nr = top(m["q3first"] + m["q35"])
    if n7 >= th: a = k7
    if agree and nr >= agree: a = kr
    return a
T = {t: V.K(v) for t, v in V.V85.items() if t in V.TEST}; L = {t: V.K(v) for t, v in V.ref.items()}
base = {t: V.K(V.answer(m)) for t, m in V.TEST.items()}; basel = {t: V.K(V.answer(m)) for t, m in V.VAL.items()}
for agree in (7, 8, 0):
    for th in (99, 38, 36, 34, 32, 30, 28, 26, 24, 20):
        a = {t: rule(m, th, agree) for t, m in V.TEST.items()}; b = {t: rule(m, th, agree) for t, m in V.VAL.items()}
        up = [t[5:] for t in T if a[t] == T[t] != base[t]]; dn = [t[5:] for t in T if base[t] == T[t] != a[t]]; lu = [t[5:] for t in L if b[t] == L[t] != basel[t]]; ld = [t[5:] for t in L if basel[t] == L[t] != b[t]]
        print(f"agree {agree} 7B>={th:2d}: test equal to V85 {sum(a[t] == T[t] for t in T)} (+{' '.join(up)} -{' '.join(dn)}) | labelled {sum(b[t] == L[t] for t in L)} (+{' '.join(lu)} -{' '.join(ld)})")
