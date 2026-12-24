"""E341, check: results that the scoring treats as equal (numbers within 1e-9, relative or absolute) but the vote counts as different results. Reads the programs of every task (programs_MODE.json). Written with Claude."""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent
def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool): return a is b or (isinstance(a, bool) and isinstance(b, bool) and a == b)
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a == b or abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))
    if isinstance(a, list) and isinstance(b, list): return len(a) == len(b) and all(map(same, a, b))
    if isinstance(a, dict) and isinstance(b, dict): return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    return type(a) == type(b) and a == b
W = {"c7": 1, "q3": 10, "q35": 10}
for m in ("orig", "style", "test"):
    P = json.load(open(H / f"programs_{m}.json")); n = 0; lead = []; split = []
    for t, p in P.items():
        ks = list(p["results"]); G = []
        for k in ks:
            v = json.loads(k)
            for g in G:
                if same(g[0], v): g[1].append(k); break
            else: G.append([v, [k]])
        if all(len(g[1]) == 1 for g in G): continue
        n += 1; votes = lambda k: sum(w * sum(p["results"][k].get(s, {}).values()) for s, w in W.items()); a = max(ks, key=votes); b = max(G, key=lambda g: sum(map(votes, g[1])))
        split.append(t[5:] + ":" + "/".join(str(votes(k)) for g in G if len(g[1]) > 1 for k in g[1]))
        if a not in b[1]: lead.append((t, votes(a), [votes(k) for k in b[1]]))
    print(f"{m}: {n} tasks with results that only differ by rounding noise; the leading answer would change in {len(lead)}: {lead}\n   votes: {' '.join(split)}"[:1500])
