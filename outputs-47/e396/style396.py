"""Which precise labelled tasks ("style") does version 98 answer wrongly, and what do the plain programs written from the short original sentence say there (the author's own sentence may recall the author's program better than the precise one)? For every rival of the precise wording: J and P of the precise wording and the share difference of the same two results
among the six plain forms of the short wording. Analysis only, no answer is changed. Written with Claude."""
import os, sys, json; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{H7}/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
S9 = json.load(open(f"{O7}/v89nb/cache/comp_style_v98.json")); O9 = D["orig"]; new9 = {}
for k, c in S9.items(): new9.setdefault(k.split("|")[0], []).append(c)
print(len(new9), "precise tasks with rivals", sorted(next(iter(S9.values()))))
sig = lambda c: ((c["with"] if c["with"] is not None else c["without"]), c["plain"], c.get("reverse"), [round(sum(v) / len(v), 2) for v in c["think"].values() if v])
wrong = [t for t in L["style"] if t in new9 and V.K(json.loads(new9[t][0]["old"])) != V.K(L["style"][t]["ref"])]
print("present step-6 answer wrong in", len(wrong), "tasks with rivals:", " ".join(t[5:] for t in wrong))
for t in wrong:
    ref = V.K(L["style"][t]["ref"])
    for c in new9[t]:
        y = V.K(json.loads(c["new"])) == ref
        if y: print(t, "right rival: J %.2f P %.2f R %s T %s chosen %s evidence %s" % (*[x if x is not None else 9 for x in sig(c)[:2]], sig(c)[2], sig(c)[3], c["chosen"], c["evidence"]))
