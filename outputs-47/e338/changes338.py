"""E338: which answers of the test's short descriptions would other decision rules change, compared with version 92 (rule U)? Usage: changes338.py TAG RULE [RULE ...]; writes the union as a list for the blind reading (e338/read/union_TAG.json). Written with Claude."""
import json, math, os, sys
A338 = sys.argv[1:]; os.environ["TAG"] = A338[0]; sys.argv = ["x"]; H38 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H38 + "/../v89nb")
from score89 import *
v92 = read(f"{O8}/submission-v92.csv"); U = {}
for rule in A338[1:]:
    A, best = answers("test", rule.split(), True); ch = {t: a for t in {k.split("|")[0] for k, c in C["test"].items() if c["own"]} if V.K(a := A.get(t, old[t])) != V.K(v92[t])}
    print(f"{rule:18} changes {len(ch)}:", " ".join(f"{t[5:]}({best[t][0]:.1f}{' back' if t not in A else ''})" for t in sorted(ch, key=lambda t: int(t[5:]))))
    for t, a in ch.items(): U.setdefault(t, {}).setdefault(V.K(a), (a, []))[1].append(rule)
    for lim in (2, 1.5, 1.0):
        B, _ = answers("test", rule.split(), True, math.log(lim)); print(f"    from odds {lim}:", " ".join(sorted((t[5:] for t in B if V.K(B[t]) != V.K(v92[t]) and t not in ch), key=int)) or "-")
json.dump({t: [(a, r) for a, r in v.values()] for t, v in U.items()}, open(f"{H38}/read/union{A338[0]}.json", "w"))
