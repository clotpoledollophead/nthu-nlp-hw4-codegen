"""E254: verdicts of E242c read in the positive form. Answers that wrote their own verdict keep it (force_*.jsonl reads the same verdict in all 1,933 cases); answers that were cut take the positive continuation
(cut_*.jsonl: "In short, the result that agrees with the description is Result ..."). Writes pos_test.jsonl and pos_lab.jsonl for eval254.py. Written with Claude."""
import json, sys
for part in ("test", "lab"):
    new = {r["id"]: r["p"] for r in map(json.loads, open(f"cut_{part}.jsonl"))}; n = m = 0
    with open(f"pos_{part}.jsonl", "w") as f:
        for r in map(json.loads, open(f"force_{part}.jsonl")):
            p = [q or old for q, old in zip(new.get(r["id"], [None] * len(r["p"])), r["p"])]; n += len(p); m += sum(a is not b for a, b in zip(p, r["p"])); f.write(json.dumps({"id": r["id"], "p": p}) + "\n")
    print(part, n, "answers,", m, "read again in the positive form")
