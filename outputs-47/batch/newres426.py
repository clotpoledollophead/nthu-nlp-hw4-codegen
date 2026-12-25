"""E426: results of the three prompt forms with solved tasks in front that are no rivals yet. Labelled and practice tasks: is a right one among them? Test: which new results have a mean share (three forms) above the present answer's or at least a tenth?
Generative AI usage: written with help from Claude."""
import csv, json, os, sys
HN = os.path.dirname(os.path.abspath(__file__)); ON = os.path.dirname(HN); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{ON}/v89nb"); csv.field_size_limit(10**9)
from score89 import BE, V
LABN = json.load(open(f"{ON}/v89nb/cache/lab89.json")); KEEPN = set(json.load(open(f"{ON}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; OWNN = json.load(open(f"{ON}/v89nb/own89.json"))
S9 = [json.load(open(f"{ON}/e426/shares_{f}.json")) for f in ("header", "page", "middle")]; K9 = lambda v: V.K(json.loads(v) if isinstance(v, str) else v)
SUBN = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{ON}/submission-v101.csv"))}
for m, tag in (("orig", "_v101"), ("short2", "_ek"), ("test", "_v101")):
    C1 = json.load(open(f"{ON}/v89nb/cache/comp_{m}{tag}.json")); known = {}
    for k, c in C1.items(): known.setdefault(k.split("|")[0], set()).update({K9(c["new"]), K9(c["old"])})
    tasks = [t for t in (LABN[m] if m != "test" else OWNN) if (m == "orig" or m == "short2" and t in KEEPN or m == "test" and OWNN[t])]; n = right = more = 0; out = []
    for t in tasks:
        D = [s.get(f"{m}|{t}", {}) for s in S9]; mean = {}
        for d in D:
            for r, x in d.items(): mean[r] = mean.get(r, 0) + x / 3
        now = K9(SUBN[t]) if m == "test" else K9(LABN[m][t]["answer"] or "[]") if LABN[m][t]["answer"] else None
        ref = None if m == "test" else K9(LABN[m][t]["ref"])
        for r, x in sorted(mean.items(), key=lambda y: -y[1]):
            if r in known.get(t, {now}) or r == now: continue
            if x >= 0.1 or x > mean.get(now, 0): n += 1; right += r == ref; out.append((t[5:], round(x, 2), round(mean.get(now, 0), 2), "RIGHT" if r == ref else "", r[:90], str(now)[:60]))
    print(f"== {m}: {len(tasks)} tasks, {n} new results, right {right}")
    for o in out if m == "test" else [o for o in out if o[3]]: print("  ", o)
