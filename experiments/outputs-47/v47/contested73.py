"""V73+: the test tasks where another opinion could matter, least certain first: the winner has < 85% of the votes, or >= 3 of the
4 Qwen3-8B samples hit the thinking limit, or one model's majority disagrees with the winner. Uses ../v73/pool_test.json only
(no reference answers). Usage: python contested73.py OUT.txt"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys
from try73 import base, winner
P = json.load(open("../v73/pool_test.json")); rows = []
for t, e in P.items():
    if e.get("ref") is not None: continue  # dev tasks
    w, c = base(e); share = c[w] / sum(c.values()) if w else 0
    cut = sum(x[2] for x in e.get("q3", [])) >= 3
    other = any(winner([("" if b else k, 1) for k, b, _ in e.get(n, [])])[0] not in (w, None) for n in ("c7", "q3", "q35"))
    if share < 0.85 or cut or other: rows.append((share, t))
rows.sort(); open(sys.argv[1], "w").write("\n".join(t for _, t in rows) + "\n"); print(len(rows), "contested test tasks")
