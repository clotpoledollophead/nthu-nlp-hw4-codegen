"""How many labelled tasks have a pair of one right and one wrong result, and in what do the two differ? Written with Claude."""
import os, sys, json; from collections import Counter; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
C = json.load(open(f"{O7}/v89nb/cache/comp_orig_dj.json")); T = {}
for k, c in C.items():
    t = k.split("|")[0]; ref = V.K(L["orig"][t]["ref"]); a, b = V.K(json.loads(c["new"])) == ref, V.K(json.loads(c["old"])) == ref
    if a != b: T.setdefault(t, []).append((k, a))
print(len(C), "comparisons,", len({k.split('|')[0] for k in C}), "tasks;", sum(map(len, T.values())), "with exactly one right in", len(T), "tasks; right is the rival:", sum(any(a for _, a in v) for v in T.values()))
print(type(L["orig"]), len(L["orig"]), list(next(iter(L["orig"].values())).keys())[:12])
