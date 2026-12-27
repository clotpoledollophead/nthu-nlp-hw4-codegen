"""E449: the comparisons of short descriptions that are close once the likelihood L of Coder-7B (E432) counts, and that have no slower look yet (neither in version 101 nor in E396). Writes ask449.json. Usage: ask449.py. Generative AI usage: written with help from Claude."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); sys.path.insert(0, f"{O}/night"); from eval441 import BE, KEEP1, L3, SAME, lo, signal
A = {}
for m in ("test", "orig", "short2"):
    A[m], n = [], 0
    for k, c in json.load(open(f"{O}/v89nb/cache/comp_{m}_ek.json")).items():
        t = k.split("|")[0]
        if not c["own"] or m == "short2" and t not in KEEP1 or m == "orig" and t in BE: continue
        s = lo(signal(c, "P") or 0) + SAME * (lo(signal(c, "J") or 0) + lo(L3(m, k, c, ("7b",)) or 0)); n += 1
        if s >= -1.38 and not any(c["think"].values()): A[m].append([t, c["new"]])
    print(m, n, "comparisons,", len(A[m]), "slower looks to ask")
json.dump(A, open(f"{H}/ask449.json", "w"))
