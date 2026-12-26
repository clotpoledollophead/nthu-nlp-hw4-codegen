"""E439: do all groups of prompts with solved tasks in front (similar, random, same style, Chinese) agree on another result? Only the labelled tasks (without the rule tasks) and the practice set; the test is not read here.
A result replaces the answer if every group prefers it by at least LEAD and the comparison is not clearly against it (J > JMIN). Usage: agree439.py. Generative AI usage: written with help from Claude."""
import json, os, sys
HA = os.path.dirname(os.path.abspath(__file__)); OA = os.path.dirname(HA); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OA}/v89nb")
from score89 import BE, V, signal
LABA = json.load(open(f"{OA}/v89nb/cache/lab89.json")); KA = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); KEEPA = set(json.load(open(f"{OA}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
F = {"near": [f"e426/shares_{f}.json" for f in ("header", "page", "middle")], "rand": [f"e430/shares_rand_{f}.json" for f in ("header", "page", "middle")], "same": [f"e436/shares_same_{f}.json" for f in ("header", "page")], "zh": [f"e437/shares_zh_{f}.json" for f in ("header", "page")]}; G = {g: [json.load(open(f"{OA}/{f}")) for f in x] for g, x in F.items()}
def lead(g, i, new, old): return sum(s.get(i, {}).get(new, 0) - s.get(i, {}).get(old, 0) for s in G[g]) / len(G[g])
rows = []
for m, tag in (("orig", "_v101"), ("short2", "_ek")):
    comp = json.load(open(f"{OA}/v89nb/cache/comp_{m}{tag}.json"))
    # version 101's own changes first (J, P, T), so that only its remaining answers are looked at
    now = {}
    import math; from score89 import lo, SAME
    for k, c in comp.items():
        t = k.split("|")[0]; s = [signal(c, x) for x in ("P", "J", "T")]
        if None in s or min(s) <= 0: continue
        e = (lo(s[0]) + SAME * (lo(s[1]) + lo(s[2]))) * 3 / (1 + 2 * SAME)
        if e >= math.log(3) and e > now.get(t, (-9,))[0]: now[t] = (e, KA(c["new"]))
    for k, c in comp.items():
        t = k.split("|")[0]
        if m == "short2" and t not in KEEPA or m == "orig" and t in BE: continue
        old = now[t][1] if t in now else KA(c["old"]); new = KA(c["new"])
        if new == old: continue
        ref = KA(LABA[m][t]["ref"]); L = {g: lead(g, f"{m}|{t}", new, old) for g in G}; rows.append((m, t, L, signal(c, "J"), "right" if new == ref else "wrong" if old == ref else "neither", new, old))
print(len(rows), "comparisons on tasks with known results")
for LEAD in (0.0, 0.1, 0.2, 0.3, 0.5):
    for JMIN in (-0.9, -0.5, 0.0):
        best = {}
        for m, t, L, j, kind, new, old in rows:
            if j is not None and j > JMIN and min(L.values()) > LEAD and sum(L.values()) > best.get((m, t), (-9,))[0]: best[m, t] = (sum(L.values()), kind)
        c = {x: sorted(t[5:] for (m, t), (_, k) in best.items() if k == x) for x in ("right", "wrong", "neither")}; r, w = len(c["right"]), len(c["wrong"]); print(f"every group > {LEAD:.1f}, J > {JMIN:+.1f}: right {r}, wrong {w}, neither {len(c['neither'])} | with the test's share {0.31 * r - w:+.2f} | right {' '.join(c['right'])} | wrong {' '.join(c['wrong'])}")
