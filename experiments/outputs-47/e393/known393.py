"""Which of the 24 known tasks version 98 still answers differently from the reading, with all rivals and their evidence (only for finding errors, never for changing an answer). Written with Claude."""
import csv, json, os, sys; HK = os.path.dirname(os.path.abspath(__file__)); OK_ = os.path.dirname(HK); sys.argv = ["x"]; os.environ["TAG"] = "_v98"; sys.path.insert(0, f"{OK_}/v89nb"); csv.field_size_limit(10 ** 9)
from score89 import *
rd = lambda v: {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{OK_}/submission-v{v}.csv"))}; A, B = rd(98), rd(80); rows_ = {r["task_id"]: r for r in map(json.loads, open(f"{OK_}/../data/test.jsonl", encoding="utf-8-sig"))}
comp = json.load(open(f"{OK_}/v89nb/cache/comp_test_v98.json")); K24 = "106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243 652 218 899 838 907 128 241 452".split()
r2 = lambda x: "None" if x is None else f"{x:+.2f}"
for t in K24:
    t = "MBPP/" + t
    if V.K(A[t]) == V.K(B[t]): continue
    r = rows_[t]; print("##", t[5:], r["prompt"].split("\n\nImplement")[0][:420].replace("\n", " ")); print("   calls:", [s.strip()[:120] for s in r["inputs"][:3]]); print("   98 :", json.dumps(A[t])[:230]); print("   V80:", json.dumps(B[t])[:230])
    for k, c in comp.items():
        if k.split("|")[0] == t: print(f"     J {r2(signal(c, 'J'))} P {r2(signal(c, 'P'))} R {r2(signal(c, 'R'))} T {r2(signal(c, 'T'))} C {r2(signal(c, 'C'))} | now {json.dumps(json.loads(c['old']))[:70]} | other {json.dumps(json.loads(c['new']))[:110]}{'  <- V80' if V.K(json.loads(c['new'])) == V.K(B[t]) else ''}")
