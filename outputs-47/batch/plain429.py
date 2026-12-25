"""Writes comp files whose plain evidence is only the mean of the three forms with solved tasks in front (P3) or half the six old forms and half these three (P33), for the nested check choose369.py. Generative AI usage: written with help from Claude."""
import json, os, sys
HP = os.path.dirname(os.path.abspath(__file__)); OP = os.path.dirname(HP); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OP}/v89nb")
from score89 import V
SP = [json.load(open(f"{OP}/e426/shares_{f}.json")) for f in ("header", "page", "middle")]; KP = lambda v: V.K(json.loads(v) if isinstance(v, str) else v)
for m, tag in (("test", "_v101"), ("orig", "_v101"), ("short2", "_ek")):
    D = json.load(open(f"{OP}/v89nb/cache/comp_{m}{tag}.json")); out = {"P3": {}, "P33": {}}
    for k, c in D.items():
        i = f"{m}|{k.split('|')[0]}"; d = [s[i] for s in SP if i in s]
        if len(d) == 3 and c.get("plain") is not None:
            x = sum(s.get(KP(c["new"]), 0) - s.get(KP(c["old"]), 0) for s in d) / 3; out["P3"][k] = {**c, "plain": x}; out["P33"][k] = {**c, "plain": (x + c["plain"]) / 2}
        else: out["P3"][k] = out["P33"][k] = c
    for n, d in out.items(): json.dump(d, open(f"{OP}/v89nb/cache/comp_{m}_b{n}.json", "w"))
print("written")
