"""E427: how often is the rival right when the sum of J, P and T lies in a given range? T from the slower looks that step 11 does not ask (tag _m16: every comparison of a short description with J > 0 or P > 0 and J + P >= log(1/9)); practice set (filtered, without the doubtful labels) and labelled tasks without the rule tasks.
Test: J and T from 16 answers. Generative AI usage: written with help from Claude."""
import json, math, os, sys
HC = os.path.dirname(os.path.abspath(__file__)); OC = os.path.dirname(HC); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OC}/v89nb")
from score89 import BE, V, signal, lo, SAME
LABC = json.load(open(f"{OC}/v89nb/cache/lab89.json")); KEEPC = set(json.load(open(f"{OC}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
total = lambda j, p, t: (lo(p) + SAME * (lo(j) + lo(t))) * 3 / (1 + 2 * SAME); mean9 = lambda v: sum(v) / len(v)
rows = []
for m in ("orig", "short2"):
    C1 = json.load(open(f"{OC}/v89nb/cache/comp_{m}_m16.json")); M = json.load(open(f"{OC}/v89nb/tmp89_{m}_m16/many.json"))
    for k, x in M.items():
        t = k.split("|")[0]
        if m == "short2" and t not in KEEPC or m == "orig" and t in BE or not x["votes"] or k not in C1: continue
        c = C1[k]; ref = V.K(LABC[m][t]["ref"]); n, o = V.K(json.loads(c["new"])) == ref, V.K(json.loads(c["old"])) == ref; rows.append((total(x["J"], x["P"], mean9(x["votes"])), n, o, m, k, min(x["J"], x["P"], mean9(x["votes"]))))
print(len(rows), "comparisons"); edges = [-99, -4, -2, -1, 0, 0.5, 1.1, 2, 99]
for a, b in zip(edges, edges[1:]):
    g = [r for r in rows if a <= r[0] < b]; print(f"sum {a:5} to {b:5}: {len(g):3} comparisons, rival right {sum(r[1] for r in g):2}, present right {sum(r[2] for r in g):3}, neither {sum(not r[1] and not r[2] for r in g):3} | all three for the rival: right {sum(r[1] for r in g if r[5] > 0)}, present {sum(r[2] for r in g if r[5] > 0)}, neither {sum(not r[1] and not r[2] for r in g if r[5] > 0)}")
J16 = {}
for r in map(json.loads, open(f"{OC}/e427/out_j.jsonl")):
    k, order, rep = r["id"].split("|", 1)[1].rsplit("|", 2); J16.setdefault(k, []).extend((p["b"] - p["a"]) * (1 if order == "old first" else -1) for p in r["p"])
D9 = json.load(open(f"{OC}/v89nb/tmp89_test_m16/many.json")); now = set("26 104 106 387 951".split())
L = sorted(((total(mean9(J16[k]), x["P"], mean9(x["votes"])), k, mean9(J16[k]), x["P"], mean9(x["votes"])) for k, x in D9.items()), reverse=True)
print("test, sum >= -1, not changed by version 101:", "; ".join(f"{k[5:]} {s:+.2f} (J {j:+.2f} P {p:+.2f} T {t:+.2f})" for s, k, j, p, t in L if s >= -1 and k[5:].split("|")[0] not in now))
