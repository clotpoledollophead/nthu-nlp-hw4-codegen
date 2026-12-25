"""Test tasks with a short description whose winner in the three forms with solved tasks in front (E426) is not version 101's answer: margin and the other evidence. Only for seeing where the methods disagree. Generative AI usage: written with help from Claude."""
import csv, json, os, sys
HT = os.path.dirname(os.path.abspath(__file__)); OT = os.path.dirname(HT); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OT}/v89nb"); csv.field_size_limit(10**9)
from score89 import V, signal
OWT = json.load(open(f"{OT}/v89nb/own89.json")); KT = lambda v: V.K(json.loads(v) if isinstance(v, str) else v)
ST = [json.load(open(f"{OT}/e426/shares_{f}.json")) for f in ("header", "page", "middle")]; CT = json.load(open(f"{OT}/v89nb/cache/comp_test_v101.json"))
SUBT = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{OT}/submission-v101.csv"))}; rows = []; same = 0; total = 0; low = []
for t in sorted((t for t in OWT if OWT[t]), key=lambda t: int(t[5:])):
    M = {}
    for s in ST:
        for r, x in s.get(f"test|{t}", {}).items(): M[r] = M.get(r, 0) + x / 3
    if not M: print("no result:", t); continue
    total += 1; now = KT(SUBT[t]); top = max(M, key=M.get)
    if top == now:
        same += 1; second = sorted(M.values(), reverse=True)[1:2]; low.append((M[now], t[5:])) if M[now] < 0.35 else None; continue
    c = next((c for k, c in CT.items() if k.split("|")[0] == t and KT(c["new"]) == top), None); d = next((c for k, c in CT.items() if k.split("|")[0] == t and KT(c["new"]) == now), None)
    rows.append((round(M[top] - M.get(now, 0), 2), t[5:], None if c is None else (round(signal(c, "P") or 0, 2), round(signal(c, "J") or 0, 2), signal(c, "T")), "V101 changed it" if d else "", top[:70], now[:70]))
print(total, "tasks; the winner is version 101's answer:", same); [print("  ", *r) for r in sorted(rows, reverse=True)]; print("present answer wins, but with a share under 0.35:", [(round(x, 2), t) for x, t in sorted(low)])
