"""E245: more training material for the small judge without any gold label: test tasks on which the 7B (normal programs and plain completions) and Qwen3-8B (before and after self-repair) all prefer the same result
(shares >= 0.5 / 0.3 / 0.75). That result is taken as right (on the labelled tasks such an agreement is right on 98% of the style wordings and 95% of the original ones), the results of the minority programs as wrong.
Nothing from Qwen3.5-9B (the judge would take its place), no test answer, the same steps for every task. Writes data245.json: tasks and pairs in the format of data243.json. Usage: prep245.py. Written with Claude."""
import os, sys; sys.argv = sys.argv[:1]; H245 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H245, os.path.join(H245, "../e243")]
from pseudo245 import *
import prep243 as P243
if __name__ == "__main__":
    D = json.load(open(os.path.join(H245, "../e243/data243.json"))); S = sources(); tasks, pairs, many = {}, [], []
    for (s, t), m in S.items():
        if s != "test": continue
        k = consensus(m, 0.5, 0.3, 0.75)
        if not k: continue
        right = next(o for c in KEY4 for o in m[c] if o and V.K(o) == k); W = sorted(((w, q, o) for q, (o, w) in wrongs(m, k).items() if len(o) == len(right)), key=lambda x: (-x[0], x[1]))[:8]
        if not W: continue
        row = E.ROW[t]; key = f"test|{t}"; tasks[key] = {"text": row["prompt"].split("\n\nIt will be called")[0].rstrip(), "similar": [e["task_id"] for e in E.g["similar_examples"](row, 60) if D["solved"].get(e["task_id"])], "fold": -1}
        for w, q, o in W: pairs.append({"task": key, "calls": P243.calls(row, right, o), "weight": round(w, 4)})
        many.append(len(W))
    assert not {k.split("|")[1] for k in tasks} & {k.split("|")[1] for k in D["tasks"]}; json.dump({"tasks": tasks, "pairs": pairs}, open(os.path.join(H245, "data245.json"), "w")); print(len(pairs), "pairs from", len(tasks), "test tasks; wrong results per task", Counter(many)); print("pairs with 2 or fewer wrong results per task:", sum(min(2, n) for n in many), "| with share >= 0.05:", sum(p["weight"] >= 0.05 for p in pairs))
    for p in (pairs[5], pairs[len(pairs) // 2]): print(json.dumps(p, ensure_ascii=False)[:500]); print(tasks[p["task"]]["text"][:260])
