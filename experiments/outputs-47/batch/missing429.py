"""For the labelled and practice tasks that version 101 gets wrong: how often do the program forms (six of version 101, three of E426) return the right result, and what do the judge and the slower look say about it?
Generative AI usage: written with help from Claude."""
import json, os, sys
HM = os.path.dirname(os.path.abspath(__file__)); OM = os.path.dirname(HM); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OM}/v89nb")
from score89 import BE, V, signal
LABM = json.load(open(f"{OM}/v89nb/cache/lab89.json")); KEEPM = set(json.load(open(f"{OM}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KM = lambda v: V.K(json.loads(v) if isinstance(v, str) else v)
SM = [json.load(open(f"{OM}/e426/shares_{f}.json")) for f in ("header", "page", "middle")]; Q = {m: json.load(open(f"{OM}/e424/shares_quick_{m}.json")) for m in ("7b", "q35", "q3")}
for m, tag in (("orig", "_v101"), ("short2", "_ek")):
    CM = json.load(open(f"{OM}/v89nb/cache/comp_{m}{tag}.json")); print("==", m)
    for t in sorted(LABM[m], key=lambda t: int(t[5:])):
        if m == "short2" and t not in KEEPM: continue
        a, ref = LABM[m][t]["answer"], KM(LABM[m][t]["ref"]); now = KM(a) if a else None
        if now == ref: continue
        row = [(round(signal(c, "P") or 0, 2), round(c.get("plain") or 0, 2), signal(c, "J"), signal(c, "T")) for k, c in CM.items() if k.split("|")[0] == t and KM(c["new"]) == ref]
        d = [s.get(f"{m}|{t}", {}) for s in SM]; q = [Q[x].get(f"{m}|{t}", {}) for x in Q]
        print(t[5:], "rule" if t in BE and m == "orig" else "", "| rival:", [tuple(None if x is None else round(x, 2) for x in r) for r in row] or "none", "| E426 right", [round(x.get(ref, 0), 2) for x in d], "present", [round(x.get(now, 0), 2) for x in d], "| quick chat right", [round(x.get(ref, 0), 2) for x in q], "|", str(ref)[:50], "vs", str(now)[:50])
