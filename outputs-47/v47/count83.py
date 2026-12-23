"""Descriptions that ask to 'count' something: is the expected answer a single number? Evidence from the labelled train/dev tasks, then the test tasks (V80's answers). Written with Claude."""
import csv, json, re, sys, collections
import style79 as S
J = lambda p: [json.loads(l) for l in open(p)]
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
kind = lambda v: "bool" if isinstance(v, bool) else "number" if isinstance(v, (int, float)) else type(v).__name__
lab = J("../../data/train.jsonl") + J("../../data/dev.jsonl"); print(len(lab), {k: str(v)[:80] for k, v in lab[0].items()})
rx = re.compile(r"\bcount\b(?! of\b| occurrences? of [^.]*\bgiven\b)|\bfrequency\b", re.I)
for r in lab:
    d = (r.get("prompt") or r.get("text") or "").split("\n\nImplement")[0]
    if rx.search(d): print("LAB", r.get("task_id"), " ".join(d.split())[17:170], "|", str(r.get("test_list") or r.get("tests") or r.get("test") or "")[:150])
n = collections.Counter()
for t, r in S.test.items():
    d = " ".join(S.D(r).split())
    if rx.search(d):
        k = {kind(v) for v in F[t]}; n[str(sorted(k))] += 1
        if k != {"number"}: print("TEST", t, d[17:170], "|", json.dumps(F[t])[:110])
print(n)
