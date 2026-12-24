"""E338: whole-method comparison on the 24 affected test tasks (yardstick: version 85's answers): how many of the ones in the short wording fit with each rule, and for the misses what every kind of evidence says about the fitting result. Usage: known338.py TAG RULE [RULE ...]. Written with Claude."""
import os, sys
K338 = sys.argv[1:]; os.environ["TAG"] = K338[0]; sys.argv = ["x"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../v89nb")
from score89 import *
v92, v80, v85 = (read(f"{O8}/submission-v{n}.csv") for n in (92, 80, 85)); own = {k.split("|")[0] for k, c in C["test"].items() if c["own"]}
T = [t for t in KN if t in own]; print("affected tasks in the short wording:", short(T), "| version 92 fits:", short(t for t in T if V.K(v92[t]) == V.K(v85[t])))
for rule in K338[1:]:
    A, _ = answers("test", rule.split(), True); fit = [t for t in T if V.K(A.get(t, old[t])) == V.K(v85[t])]; print(f"{rule:18} fits {len(fit)} of {len(T)}: + {short(t for t in fit if V.K(v92[t]) != V.K(v85[t]))} | - {short(t for t in T if t not in fit and V.K(v92[t]) == V.K(v85[t]))}")
for t in KN:
    if V.K(v92[t]) == V.K(v85[t]): continue
    G = {k: c for k, c in C["test"].items() if k.split("|")[0] == t}; right = [c for c in G.values() if V.K(json.loads(c["new"])) == V.K(v85[t])]
    print(f"{t[5:]:4} {'short' if t in own else 'exact'} rivals {len(G)}:", "the fitting result is not among the rivals" if not right else {k: round(s, 2) for k in ("J", "P", "C", "R", "T", "EP") if (s := signal(right[0], k)) is not None})
