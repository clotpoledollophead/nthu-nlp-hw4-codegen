"""E398, reading: the disputed short test tasks that have a sibling with the same function name in the collection: version 98's answer, the rivals and all signals. Written with Claude."""
import os, sys, json, csv; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); W9 = sys.argv[1:]; __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
A9 = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(f"{O7}/submission-v98.csv"))}; T9 = {r["task_id"]: r for r in map(json.loads, open(f"{O7}/../data/test.jsonl"))}
f = lambda x: "  -  " if x is None else f"{x:+.2f}"
for t in [f"MBPP/{x}" for x in W9]:
    print(f"## {t} {T9[t]['prompt'][:200]!r}\n   V98: {A9[t][:200]}")
    for k, c in D["test"].items():
        if k.split("|")[0] == t: print(f"   J{f(signal(c, 'J'))} P{f(plain(c, 'test', k, 1 / 6, 'own'))} EP{f(signal(c, 'EP'))} T{f(signal(c, 'T'))} rules {c['chosen']} other {json.dumps(json.loads(c['new']))[:150]}")
