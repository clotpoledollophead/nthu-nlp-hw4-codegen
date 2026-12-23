"""E257: what each rule card does to the 7B on labelled tasks (train/dev): share of right programs with the chosen cards minus the share without them, averaged over the tasks where the card was shown; then the tasks with the
largest loss and gain. Only for finding weak cards; uses outs257.json from `make257.py eval`. Usage: effect257.py [KIND]   (KIND = first part of the ids, default C2). Written with Claude."""
import sys; KIND7 = sys.argv[1] if len(sys.argv) > 1 else "C2"; sys.argv = ["x", "none"]
from make257 import *
D = json.load(open(H8 / "outs257.json")); L, _ = lifts("sheet_q35.jsonl"); shown = {k: by_lift(v, least=0.1, sure=2) if KIND7 == "C2" else by_lift(v) for k, v in L.items()}; names = [n for n, *_ in C2]
base = {"orig": {t: POOL[t]["c7"] for t in LAB}, "style": {t: V.VAL[t]["c7"] for t in LAB}}; share = lambda P, t: sum(V.K(o) == V.K(REF2[t]) for o in P if o) / max(len(P), 1); G = {}
for tag in base:
    for t in LAB:
        new = [o for j in range(9) for o in D.get(f"{KIND7}|{tag}|{t}|{j}", [])]
        if new: G[tag, t] = (share(base[tag][t], t), share(new, t))
print(len(G), "labelled descriptions; share of right programs", *(f"{tag}: {sum(a for k, (a, _) in G.items() if k[0] == tag) / 128:.1%} -> {sum(b for k, (_, b) in G.items() if k[0] == tag) / 128:.1%}" for tag in base))
E = {i: [(G[k][1] - G[k][0], k) for k in G if i in shown[k]] for i in range(len(C2))}
for i in sorted(E, key=lambda i: sum(x for x, _ in E[i]) / max(len(E[i]), 1)):
    x = [d for d, _ in E[i]]
    if x: print(f"  {names[i]:24s} shown {len(x):3d}, mean change {sum(x) / len(x):+.3f}, up by 0.2 or more {sum(d >= .2 for d in x)}, down {sum(d <= -.2 for d in x)}")
order = sorted(G, key=lambda k: G[k][1] - G[k][0]); text = lambda k: " ".join(row_of(*k)["prompt"].split("\n\nImplement")[0].split())[:170]
for title, part in (("largest losses", order[:14]), ("largest gains", order[::-1][:14])):
    print("==", title)
    for k in part: print(f"  {k[0]} {k[1][5:]} {G[k][0]:.2f} -> {G[k][1]:.2f} | {text(k)} | {', '.join(names[i] for i in shown[k])}")
