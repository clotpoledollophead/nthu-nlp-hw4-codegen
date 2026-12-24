"""E352, first question: does the judge (signal J) do worse on comparisons with longer calls? Stored comparisons of version 92 only, no GPU. Written with Claude."""
import json, os, sys, statistics as st
os.environ["TAG"] = "_n92"; sys.argv = ["x"]; sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47/v89nb")
from score89 import *
R = "/home/S115065538/nthu-nlp-hw4-codegen"
row = {r["task_id"]: r for f in ("train", "dev", "test") for r in map(json.loads, open(f"{R}/data/{f}.jsonl"))}
print({k: type(v).__name__ for k, v in row["MBPP/143"].items()}, row["MBPP/143"]["inputs"][:2])
def right(m, k, c):
    """1: the other result is right, 0: the answer of step 6 is right, None: neither or both."""
    t = k.split("|")[0]
    if m == "test":
        if c["own"] or t not in READ: return None
        a, b = c["new"] in OK[t], c["old"] in OK[t]
    else: ref = V.K(L[m][t]["ref"]); a, b = c["new"] == ref, c["old"] == ref
    return None if a == b else int(a)
for m in ("test", "style", "orig"):
    rows = []
    for k, c in C[m].items():
        y = right(m, k, c); s = signal(c, "J")
        if y is None or s is None: continue
        t = k.split("|")[0]; inp = row[t].get("inputs") or []
        shown = sum(len(a) + len(b) for a, b in c["show"]); rows.append((shown, y, s, k, min(map(len, inp)) if inp else 0))
    rows.sort(); n = len(rows)
    for name, key in (("length of the shown results", 0), ("shortest call of the task", 4)):
        R2 = sorted(rows, key=lambda r: r[key]); parts = [R2[:n // 3], R2[n // 3:2 * n // 3], R2[2 * n // 3:]]
        for p in parts:
            good = sum((r[2] > 0) == (r[1] == 1) for r in p); a = [r[2] for r in p if r[1] == 1]; b = [r[2] for r in p if r[1] == 0]
            auc = sum((x > y) + (x == y) / 2 for x in a for y in b) / (len(a) * len(b)) if a and b else float("nan")
            print(f"{m:6}{name:30} {p[0][key]:4}-{p[-1][key]:4} n {len(p):3} J on the right side {good / len(p):.3f}  separation {auc:.3f} ({len(a)} right others)")
