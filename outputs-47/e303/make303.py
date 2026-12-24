"""E303: results worked out by hand as one more independent kind of evidence for the comparisons of version 89 (E270 had one answer per task and never got its larger run). A reasoning model reads the unchanged description and up to three calls
on which the compared results differ, and works out each return value without writing a program. The same text for every task; nothing is said about the results that are being compared. Labelled tasks in both wordings are asked too.
Usage: make303.py -> in303.jsonl (ids MODE|TASK) and calls303.jsonl (which calls were shown). Written with Claude."""
import json, os, re, sys, random
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(HERE); sys.argv = ["x"]; sys.path[:0] = [f"{O}/e213", f"{O}/e221"]; os.chdir(f"{O}/e244"); from common213 import *; os.chdir(HERE)
SYSTEM = ("You work out by hand exactly what a Python function described in words returns. For each call, first decide what every part of the description means for this input, then find the exact return value (type, order, formatting). "
          "Do not write a program. Answer with one line per call, in the given order, exactly in the form\nCall 1: VALUE\nwhere VALUE is a Python literal. Write nothing after these lines.")
rows = {"orig": ROW, "style": VAL, "test": ROW}; out, shown = [], []
for m in ("test", "orig", "style"):
    tasks = defaultdict(list)
    for k, c in json.load(open(f"{O}/v89nb/cache/comp_{m}_v.json")).items(): tasks[k.split("|")[0]].append(c)
    for t, L in tasks.items():
        row = rows[m][t]; old = json.loads(L[0]["old"]); N = len(row["inputs"]); pick = []
        if not isinstance(old, list): continue
        left = [d for c in L if isinstance(n := json.loads(c["new"]), list) and (d := {i for i in range(min(N, len(old), len(n))) if json.dumps(n[i], sort_keys=True) != json.dumps(old[i], sort_keys=True)})]
        size = lambda i: len(row["inputs"][i]) + len(json.dumps(old[i])) if i < len(old) else 10 ** 6
        every = set().union(*left) if left else set()
        while left and len(pick) < 3:  # calls that tell as many of the results apart as possible, short ones first
            i = min(every - set(pick), key=lambda i: (-sum(i in d for d in left), size(i), i)); pick.append(i); left = [d for d in left if i not in d]
        for i in sorted(every - set(pick), key=size)[:max(0, 3 - len(pick))]: pick.append(i)
        if not pick: continue
        pick.sort(); text = row["prompt"].split("\n\nIt will be called")[0].rstrip()
        call = lambda i: row["entry_point"] + re.sub(r",\s*\)$", ")", row["inputs"][i].strip())
        text += "\n\n" + "\n".join(f"Call {n}: {call(i)}" for n, i in enumerate(pick, 1))
        out.append({"id": f"{m}|{t}", "n": 4, "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}]}); shown.append({"id": f"{m}|{t}", "calls": pick})
random.Random(303).shuffle(out)
open("in303.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in out)); open("calls303.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in shown))
print(len(out), "tasks,", sum(len(r["messages"][1]["content"]) for r in out) // len(out), "characters on average, longest", max(len(r["messages"][1]["content"]) for r in out)); print(next(r for r in out if r["id"] == "test|MBPP/452")["messages"][1]["content"]); print("---"); print(out[5]["id"], out[5]["messages"][1]["content"])
