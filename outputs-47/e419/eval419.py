"""E419: scores the kept/rewritten question with 40 or 120 of the organisers' decisions as examples, by the rules written before the results (EXPERIMENTS.md).
K = [log P(kept) - log P(rewritten)] of the new result minus the same of the present result, limited to +-2, weight 0.54 as for the other signals.
Generative AI usage: written with help from Claude."""
import json, math, os, sys
H19 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(H19), "e418"))
from eval418 import C9, LAB, OWN, SHORTENED, SUB, TEST, V, auc, key, signal, lo, BE, SAME, val
def table(files):
    P = {}
    for f in files:
        for r in map(json.loads, open(f"{H19}/out_{f}.jsonl")):
            i = r["id"].split("|", 1)[1]; P.setdefault(i, []).append(math.log(max(r["p"]["kept"], 1e-6)) - math.log(max(r["p"]["rewritten"], 1e-6)))
    return {k: sum(v) / len(v) for k, v in P.items()}
Q = {"120 examples, Qwen3-8B": [f"n120_{r}_Q3" for r in range(3)], "40 examples, Qwen3-8B": [f"n40_{r}_Q3" for r in range(3)], "40 examples, Qwen3.5-9B": [f"n40_{r}_Q35" for r in range(3)]}
Q["mean of all"] = sum(Q.values(), [])
for name, files in Q.items():
    P = table(files); a = [P[key("test", t, SUB[t])] for t in TEST if OWN[t] and key("test", t, SUB[t]) in P]; b = [P[key("short2", t, LAB["short2"][t]["ref"])] for t in SHORTENED if key("short2", t, LAB["short2"][t]["ref"]) in P]
    row = [f"kept~rewritten {auc(a, b):.3f} ({len(a)}/{len(b)})"]
    for m in ("orig", "short2"):
        R, W = [], []
        for k, c in C9[m].items():
            t = k.split("|")[0]
            if m == "orig" and t in BE or m == "short2" and t not in SHORTENED: continue
            x, y = P.get(key(m, t, c["old"])), P.get(key(m, t, c["new"]))
            if x is None or y is None: continue
            ref = V.K(val(LAB[m][t]["ref"])); n, o = V.K(val(c["new"])) == ref, V.K(val(c["old"])) == ref
            if n == o: continue
            d = max(-2, min(2, y - x)); jp = SAME * lo(signal(c, "J") or 0) + lo(signal(c, "P") or 0); (R if n else W).append((d, jp, jp + 0.54 * d))
        row.append(f"{m}: " + " ".join(f"{auc([x[i] for x in R], [x[i] for x in W]):.3f}" for i in range(3)) + f" ({len(R)}/{len(W)})")
    print(f"{name:26}", " | ".join(row))
