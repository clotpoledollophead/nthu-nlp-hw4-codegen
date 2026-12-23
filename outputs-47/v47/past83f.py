"""Which uploads had which answer on 206 and 819, and the pairs of uploads with few other differences. Written with Claude."""
import sys; sys.path.insert(0, "v47")
from past83d import D, n
V = list(D)
for q in ("206", "819"):
    g = {}
    for v in V: g.setdefault(D[v]["MBPP/" + q], []).append(f"{v}({n[v]})")
    for k, x in g.items(): print(q, k[:90], "|", " ".join(x))
a80 = D["v80"]; rows = []
for i, a in enumerate(V):
    for b in V[i + 1:]:
        d = [t for t in a80 if D[a].get(t) != D[b].get(t)]
        if len(d) <= 16 and d:
            to = [t[5:] for t in d if D[b].get(t) == a80[t]]; aw = [t[5:] for t in d if D[a].get(t) == a80[t]]; ne = [t[5:] for t in d if a80[t] not in (D[a].get(t), D[b].get(t))]
            if n[b] - n[a] > len(to) + len(ne) or n[a] - n[b] > len(aw) + len(ne) or (("206" in to + aw + ne) != ("819" in to + aw + ne)): rows.append((len(d), a, b, n[b] - n[a], to, aw, ne))
for l, a, b, s, to, aw, ne in sorted(rows)[:40]: print(f"{a}->{b} {s:+d}: to V80's {' '.join(to) or '-'} | away {' '.join(aw) or '-'} | neither {' '.join(ne) or '-'}")
