"""How reliable is a clear winner of the three forms with solved tasks in front (E426)? For every labelled / practice task whose winner is not version 101's (practice: version 94's) answer: margin, right or not, the six old forms, judge. Test: only the number of tasks per margin class.
Generative AI usage: written with help from Claude."""
import json, os, sys
HW = os.path.dirname(os.path.abspath(__file__)); OW = os.path.dirname(HW); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OW}/v89nb")
from score89 import BE, V, signal
LABW = json.load(open(f"{OW}/v89nb/cache/lab89.json")); KEEPW = set(json.load(open(f"{OW}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KW = lambda v: V.K(json.loads(v) if isinstance(v, str) else v)
SW = [json.load(open(f"{OW}/e426/shares_{f}.json")) for f in ("header", "page", "middle")]
def mean(i):
    M = {}
    for s in SW:
        for r, x in s.get(i, {}).items(): M[r] = M.get(r, 0) + x / 3
    return M
for m, tag in (("orig", "_v101"), ("short2", "_ek")):
    CW = json.load(open(f"{OW}/v89nb/cache/comp_{m}{tag}.json")); rows = []; same = [0, 0]
    # the answer after version 101's own decisions
    for t in sorted(LABW[m], key=lambda t: int(t[5:])):
        if m == "short2" and t not in KEEPW: continue
        a, ref = LABW[m][t]["answer"], KW(LABW[m][t]["ref"]); now = KW(a) if a else None; M = mean(f"{m}|{t}")
        if not M: continue
        top = max(M, key=M.get)
        if top == now: same[now == ref] += 1; continue
        c = next((c for k, c in CW.items() if k.split("|")[0] == t and KW(c["new"]) == top), None); gap = M[top] - M.get(now, 0)
        rows.append((round(gap, 2), t[5:], "RIGHT" if top == ref else "loses" if now == ref else "neither", "rule" if m == "orig" and t in BE else "", None if c is None else (round(signal(c, "P") or 0, 2), round(signal(c, "J") or 0, 2), signal(c, "T")), top[:44], (now or "")[:44], ref[:44]))
    print(f"== {m}: winner = present answer {sum(same)} times (right {same[1]}); another winner:"); [print("  ", *r) for r in sorted(rows, reverse=True)]
    for lo_, hi in ((0.7, 9), (0.5, 0.7), (0.3, 0.5), (0.1, 0.3), (0, 0.1)): x = [r[2] for r in rows if lo_ <= r[0] < hi]; print(f"   margin {lo_}-{hi}: right {x.count('RIGHT')}, loses {x.count('loses')}, neither {x.count('neither')}")
