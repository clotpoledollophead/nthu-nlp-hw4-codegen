"""Why does a decision of version 94 differ from the most likely result of hedge2.py? Prints the evidence of the comparisons of some tasks (no answers). Usage: why372.py TAG TASK ... Written with Claude."""
import csv, json, os, sys; os.environ["TAG"] = sys.argv[1]; T = ["MBPP/" + x for x in sys.argv[2:]]; sys.argv = ["x"]; O = "/home/S115065538/nthu-nlp-hw4-codegen/outputs-47"; sys.path.insert(0, f"{O}/v89nb")
from score89 import *
csv.field_size_limit(10 ** 9); sub = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{O}/submission-v94.csv"))}; A, best = answers("test", "J P R T U G".split())
for t in T:
    print(t, "short" if next(c for k, c in C["test"].items() if k.startswith(t + "|"))["own"] else "precise", "| replaced here:", t in A, "| same as version 94:", V.K(A.get(t, json.loads(next(c for k, c in C["test"].items() if k.startswith(t + "|"))["old"]))) == V.K(sub[t]))
    for k, c in C["test"].items():
        if k.split("|")[0] != t: continue
        print("   ", k, "in V94" if V.K(json.loads(c["new"])) == V.K(sub[t]) else "old in V94" if V.K(json.loads(c["old"])) == V.K(sub[t]) else "", {x: None if (s := signal(c, x)) is None else round(s, 2) for x in "JPRT"}, "agreed" if c.get("agreed") else "", "sum", round(total(c, "J P R T G".split()), 2))
