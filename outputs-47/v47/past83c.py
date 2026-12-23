"""For each step between uploads: tasks where the change went to V80's answer (gain if V80 is right), away from it, or neither. Compares the expected with the observed change. Written with Claude."""
import sys; sys.path.insert(0, "v47")
import past83 as P
V = list(P.SC); D, n = P.D, P.n
for a, b in zip(V, V[1:]):
    to = [t[5:] for t in D["v80"] if D[a][t] != D[b][t] and D[b][t] == D["v80"][t]]; away = [t[5:] for t in D["v80"] if D[a][t] != D[b][t] and D[a][t] == D["v80"][t]]
    nei = [t[5:] for t in D["v80"] if D[a][t] != D[b][t] and D["v80"][t] not in (D[a][t], D[b][t])]
    print(f"{a}->{b}: to V80's {len(to)}, away {len(away)}, neither {len(nei)} | expected {(len(to) - len(away)) / 3:+.1f}, observed {n[b] - n[a]:+d}\n    to: {' '.join(to)}\n    away: {' '.join(away)}\n    neither: {' '.join(nei)}")
for v in V: x = [t for t in D["v80"] if D[v][t] != D["v80"][t]]; print(f"{v}: {len(x)} tasks differ from V80; expected {-len(x) / 3:+.1f} if V80 is right everywhere, observed {n[v] - n['v80']:+d}")
