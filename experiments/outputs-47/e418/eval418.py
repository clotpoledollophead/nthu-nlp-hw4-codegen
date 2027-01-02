"""E418: scores the kept/rewritten question by the rules written before the results (EXPERIMENTS.md). K = log P(kept | new result) - log P(kept | present result).
Generative AI usage: written with help from Claude."""
import json, math, os, sys
H18 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H18); O18 = os.path.dirname(H18); os.environ["TAG"] = "_v101"
from make418 import TEST, LABELLED, OWN, LAB, SUB, SHORTENED, norm, val, load
sys.argv = ["x"]; sys.path.insert(0, f"{O18}/v89nb"); from score89 import BE, V, signal, lo, SAME
def auc(right, wrong):
    if not right or not wrong: return float("nan")
    return sum((a > b) + 0.5 * (a == b) for a in right for b in wrong) / (len(right) * len(wrong))
def table(names):
    P = {}
    for n in names:
        for r in map(json.loads, open(f"{H18}/out_{n}.jsonl")): P.setdefault(r["id"], []).append(math.log(max(r["p"]["kept"], 1e-6)) - 0 * math.log(max(r["p"]["rewritten"], 1e-6)))
    return {k: sum(v) / len(v) for k, v in P.items() if len(v) == len(names)}
C9 = {"test": load("test", "_v101"), "orig": load("orig", "_v101"), "short2": load("short2", "_ek")}
key = lambda m, t, r: f"{m}|{t}|{norm(val(r))}"
def pairs(m, P):
    for k, c in C9[m].items():
        t = k.split("|")[0]
        if m == "test" and not OWN[t] or m == "short2" and t not in SHORTENED: continue
        a, b = P.get(key(m, t, c["old"])), P.get(key(m, t, c["new"]))
        if a is not None and b is not None: yield t, c, b - a
VARIANTS = {"a Q3.5-9B": ["a_Q35"], "b Q3.5-9B": ["b1_Q35", "b2_Q35"], "a Q3-8B": ["a_Q3"], "b Q3-8B": ["b1_Q3", "b2_Q3"], "b both": ["b1_Q35", "b2_Q35", "b1_Q3", "b2_Q3"], "all": ["a_Q35", "b1_Q35", "b2_Q35", "a_Q3", "b1_Q3", "b2_Q3"]}
if __name__ == "__main__":
    print(f"{'':12} kept~rewritten | kept test: present > rival | labelled original: K, JP, JP+K (clean) | practice K, JP, JP+K | test pairs K>0 with P>0")
    for name, files in VARIANTS.items():
        P = table(files)
        kept = [P[key("test", t, SUB[t])] for t in TEST if OWN[t] and key("test", t, SUB[t]) in P]; new = [P[key("short2", t, LAB["short2"][t]["ref"])] for t in SHORTENED if key("short2", t, LAB["short2"][t]["ref"]) in P]
        T9 = list(pairs("test", P)); best = {}
        for t, c, k in T9: best.setdefault(t, []).append(k)
        wins = [k < 0 for v in best.values() for k in v]; row = [f"{auc(kept, new):.3f} ({len(kept)}/{len(new)})", f"{sum(wins) / len(wins):.3f} of {len(wins)}"]
        for m in ("orig", "short2"):
            R, W = [], []
            for t, c, k in pairs(m, P):
                if m == "orig" and t in BE: continue
                ref = V.K(L_ref(m, t)) if False else V.K(json.loads(LAB[m][t]["ref"]) if isinstance(LAB[m][t]["ref"], str) else LAB[m][t]["ref"]); n, o = V.K(val(c["new"])) == ref, V.K(val(c["old"])) == ref
                if n == o: continue
                j, p = signal(c, "J"), signal(c, "P"); jp = SAME * lo(j or 0) + lo(p or 0); (R if n else W).append((k, jp, jp + k))
            row.append(" ".join(f"{auc([x[i] for x in R], [x[i] for x in W]):.3f}" for i in range(3)) + f" ({len(R)}/{len(W)})")
        row.append(", ".join(f"{t[5:]}:{k:+.2f}" for t, c, k in sorted(T9, key=lambda x: -x[2]) if (signal(c, "P") or 0) > 0 and k > 0)[:150])
        print(f"{name:12}", " | ".join(row))
