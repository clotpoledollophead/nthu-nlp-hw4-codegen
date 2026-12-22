"""Compare two submission files and check the new one's format. Usage: diff78.py OLD.csv NEW.csv. Written with Claude."""
import csv, json, sys
R = lambda p: {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(p))}
a, b = R(sys.argv[1]), R(sys.argv[2]); T = [json.loads(l) for l in open("../data/test.jsonl", encoding="utf-8-sig") if l.strip()]; T = {r["task_id"]: r for r in T}
order = [r["task_id"] for r in csv.DictReader(open("../data/sample_submission.csv", encoding="utf-8-sig"))]
print("rows", len(b), "| ids in template order", list(b) == order, "| answers per call right", all(len(b[t]) == len(T[t]["inputs"]) for t in b), "| empty", sum(not o for o in b.values()))
d = [t for t in a if a[t] != b[t]]; print("changed:", len(d))
for t in d: print(t, "|", T[t]["prompt"].split("\n\nImplement")[0], "|", T[t]["inputs"], "\n    old", json.dumps(a[t]), "\n    new", json.dumps(b[t]))
