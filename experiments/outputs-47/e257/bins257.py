"""E257: does a card help more when the sheet is surer about it? Labelled tasks (train/dev), without the tasks behind the card examples: change of the share of right programs, grouped by the probability and the lift of the
shown cards, and for descriptions that got no card or only cards that name no convention. Kinds: C2 = Coder-7B (with - without cards), N8 / N9 = Qwen3-8B / Qwen3.5-9B without thinking (C - D). Usage: bins257.py. Written with Claude."""
import sys; sys.argv = ["x", "none"]
from make257 import *
D = json.load(open(H8 / "outs257.json")); L, _ = lifts("sheet_q35.jsonl"); names = [n for n, *_ in C2]; share = lambda P, t: sum(V.K(o) == V.K(REF2[t]) for o in P if o) / max(len(P), 1)
base = {"orig": lambda t: POOL[t]["c7"], "style": lambda t: V.VAL[t]["c7"]}; G = {}
for k, o in D.items():
    n, w, t, _ = k.split("|")
    if w == "test" or t in BEHIND: continue
    if n == "C2": G["C2", w, t] = share(o, t) - share(base[w](t), t)
    elif n.endswith("C") and f"{n[:-1]}D|{w}|{t}|0" in D: G[n[:-1], w, t] = share(o, t) - share(D[f"{n[:-1]}D|{w}|{t}|0"], t)
mean = lambda x: f"{sum(x) / len(x):+.3f} ({len(x)})" if x else "-"
for kind in sorted({k[0] for k in G}):
    show = lambda w, t: by_lift(L[w, t], least=0.1, sure=2) if kind == "C2" else by_lift(L[w, t]); X = {k[1:]: v for k, v in G.items() if k[0] == kind}; print(f"== {kind}: mean change {mean(list(X.values()))}; no card {mean([v for (w, t), v in X.items() if not show(w, t)])}")
    for lab, f in (("probability", lambda c: c[1]), ("lift", lambda c: c[0])):
        edges = (0, .15, .25, .4, .6, .8, 1.01) if lab == "probability" else (-9, 4, 5, 6, 7, 8, 20)
        print(f"   by {lab} of the surest card:", ", ".join(f"{a}-{b}: {mean([v for (w, t), v in X.items() if show(w, t) and a <= max(f(L[w, t][i]) for i in show(w, t)) < b])}" for a, b in zip(edges, edges[1:])))
    E = {i: [v for (w, t), v in X.items() if i in show(w, t)] for i in range(len(C2))}; print("   per card:", ", ".join(f"{names[i]} {mean(E[i])}" for i in sorted(E, key=lambda i: sum(E[i]) / max(len(E[i]), 1)) if len(E[i]) > 1))
