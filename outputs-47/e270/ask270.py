"""E270, more answers: every disputed task (rewritten test descriptions, labelled descriptions in both wordings) is worked out by hand by a model, without writing a program: description, header, and up to three calls on which
the candidates' results differ (the shortest ones). Two versions of the same question, so that the use of the rule cards can be measured: "a" without them, "b" with the cards that E268 chose for this task's pairs
(at most three, the most often chosen first); tasks without a chosen card get only "a" (with all the answers). Thinking mode, two answers per version and model. The same text for every task.
Usage: ask270.py -> hand_in.jsonl (ids set|task|version). Written with Claude."""
import os, sys; sys.argv = [sys.argv[0], "none"]; HQ = os.path.dirname(os.path.abspath(__file__)); H8Q = os.path.join(HQ, "../e268"); os.chdir(H8Q); sys.path.insert(0, H8Q)
from ask268 import *
from collections import defaultdict
SYSTEM = "You work out exactly what a Python function described in words returns. For each call, reason about the exact return value (type, order, formatting). Then answer with one line per call, in the given order, exactly in the form: assert CALL == VALUE   where VALUE is a Python literal. Write nothing else after the assert lines."
if __name__ == "__main__":
    CH8, tasks, rows = json.load(open(f"{H8Q}/cards268.json")), defaultdict(list), []
    for k in P9:
        w, t, _ = k.split("|")
        if k in T9 and not (w == "test" and LM9["test"][t] >= LM9["cut"]): tasks[w, t].append(k)
    for (w, t), L in tasks.items():
        row = row_of(w, t); size = lambda i: len(row["inputs"][int(i)]) + max(len(T9[k][s].get(i, "")) for k in L for s in ("v87", "other")); left = {k: set(T9[k]["v87"]) for k in L}; calls = []
        while left and len(calls) < 3:  # calls that separate as many pairs as possible, short ones first
            i = min({i for v in left.values() for i in v} - set(calls), key=lambda i: (-sum(i in v for v in left.values()), size(i), int(i)), default=None)
            if i is None: break
            calls.append(i); left = {k: v for k, v in left.items() if i not in v}
        for i in sorted({i for k in L for i in T9[k]["v87"]} - set(calls), key=size)[:max(0, 2 - len(calls))]: calls.append(i)
        n = Counter(c for k in L for c in CH8.get(k, [])); ids = [c for c, _ in n.most_common(3)]
        text = row["prompt"].split("\n\nIt will be called")[0].rstrip() + "{rules}\n\nCalls:\n" + "\n".join(row["entry_point"] + re.sub(r",\s*\)$", ")", row["inputs"][int(i)].strip()) for i in sorted(calls, key=int))
        for v, r in (("a", ""), ("b", "\n\n" + block6(ids, C6))) if ids else (("a", ""),): rows.append({"id": f"{w}|{t}|{v}", "calls": sorted(map(int, calls)), "n": 2 if ids else 4, "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text.replace("{rules}", r)}]})
    import random; random.Random(270).shuffle(rows); open(f"{HQ}/hand_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(tasks), "tasks,", len(rows), "questions,", sum(r["n"] for r in rows), "answers per model;", sum(r["id"].endswith("|b") for r in rows), "tasks with rules"); print(next(r for r in rows if r["id"].endswith("|b"))["messages"][1]["content"])
