"""Reworded test descriptions with their calls and V77's answers, for reading: does every phrase matter? Written with Claude."""
import csv, json, sys
import style79 as S
F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v77.csv"))}
rows = [(t, r) for t, r in S.test.items() if S.original(S.D(r)) <= 0]
a, b = int(sys.argv[1]), int(sys.argv[2]); print(len(rows), "reworded")
for t, r in rows[a:b]:
    d = S.D(r); d = d.replace("Write a function to ", "").replace("Write a python function to ", "")
    calls = r.get("inputs") or r.get("test_inputs") or []
    print(f"{t[5:]}| {d} || {' ; '.join(str(c)[:75] for c in calls[:4])} => {F[t][:150]}")
