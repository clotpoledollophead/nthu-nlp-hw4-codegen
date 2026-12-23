"""E243 (user's idea, 12-23): the small model with LoRA again, now as a judge between two results, in the place of Qwen3.5-9B. Training pairs = the reference program's results against wrong results that
the 7B and Qwen3-8B produced (normal programs + plain completions) on the homework's train/dev tasks, in both wordings; nothing from Qwen3.5-9B, because it would be a fourth model. The question shows three
similar solved tasks with results, the description, and up to two calls on which the results differ. Writes data243.json: tasks (text, similar solved tasks, fold), training pairs, options to judge.
Usage: prep243.py. Written with Claude."""
import os, sys; sys.argv = sys.argv[:1]; OUT243 = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(OUT243, "../e241")); sys.path[:0] = [os.getcwd(), "../e216"]
from form241 import *
import common216 as C6, random
from pathlib import Path as _P
cutx = lambda s, n=240: s if len(s) <= n else s[:n * 2 // 3] + " ... " + s[-n // 3:]
def calls(row, a, b):
    d = [i for i, (x, y) in enumerate(zip(a, b)) if V.K([x]) != V.K([y])]; js = lambda v: cutx(repr(v)); d = sorted(sorted(d, key=lambda i: len(row["inputs"][i]) + len(js(a[i])) + len(js(b[i])))[:2])
    return [(cutx(row["entry_point"] + re.sub(r",\s*\)$", ")", row["inputs"][i].strip())), js(a[i]), js(b[i])) for i in d]
def results(s, t):
    """{key: [outputs, weight]} of the two large models; the weight is the sum of the shares in the five kinds of programs."""
    m = E.M[s][t]; R = {}
    for L_ in (m["c7"], m["q3"], m["q3first"], RAWS["7b"][s].get(t, []), RAWS["q3"][s].get(t, [])):
        for o in L_:
            if o and not V.none(o): R.setdefault(V.K(o), [o, 0.0])[1] += 1 / len(L_)
    return R
if __name__ == "__main__":
    REF = {t: json.loads(v) if isinstance(v, str) else v for t, v in json.load(open(O / "e209/ref.json")).items()}; tasks, pairs, opts = {}, [], {}; ids = sorted(E.M["orig"]); assert ids == sorted(E.M["style"]); order = ids[:]; random.Random(2026).shuffle(order); fold = {t: i % 5 for i, t in enumerate(order)}; solved = {}
    for t in ids:
        c = C6.solved_calls(E.ROW[t]) if "test_list" in E.ROW[t] else []; d = re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", " ".join(C6.RAW[t]["prompt"].split("\n\nImplement")[0].split())); solved[t] = d + "\n   " + "\n   ".join(c) if c else ""
    for s in SETS:
        for t in ids:
            row = Q3.ROWS[s][t]; key = f"{s}|{t}"; sim = [e["task_id"] for e in E.g["similar_examples"](row, 60) if solved.get(e["task_id"]) and e["task_id"] != t]; tasks[key] = {"text": row["prompt"].split("\n\nIt will be called")[0].rstrip(), "similar": sim, "fold": fold[t]}
            R = results(s, t); y = V.K(REF[t]); wrong = sorted(((w, k) for k, (o, w) in R.items() if k != y and len(o) == len(REF[t])), reverse=True)[:8]
            for w, k in wrong: pairs.append({"task": key, "calls": calls(row, REF[t], R[k][0]), "weight": round(w, 4)})  # result 1 = right
            top = sorted(((w, k) for k, (o, w) in R.items() if len(o) == len(REF[t])), reverse=True); keep = [k for w, k in top if w >= 0.1][:6]
            if len(keep) > 1: opts[key] = {"keys": keep, "right": keep.index(y) if y in keep else None, "number": num(R[keep[0]][0]), "pairs": [[i, j, calls(row, R[keep[i]][0], R[keep[j]][0])] for i in range(len(keep)) for j in range(i)]}
    json.dump({"tasks": tasks, "solved": solved, "pairs": pairs, "options": opts}, open(os.path.join(OUT243, "data243.json"), "w")); print(len(pairs), "training pairs from", len({p["task"] for p in pairs}), "of", len(tasks), "task versions |", sum(num(json.loads(o["keys"][0])) for o in opts.values()), "of", len(opts), "disputed versions are about numbers | pairs to judge", sum(len(o["pairs"]) for o in opts.values()), "| right result among the options", sum(o["right"] is not None for o in opts.values()), "| folds", Counter(fold.values()))
    p = pairs[len(pairs) // 3]; print(json.dumps(p, ensure_ascii=False)[:700]); print(tasks[p["task"]]["text"][:300]); print("\n".join(solved[x] for x in tasks[p["task"]]["similar"][:3]))
