"""E457: like e452/dump452.py, for the precise descriptions: tasks_MODE.json {task: {"prompt", "calls", "program", "results", "known"}} with the shortest program behind the answer of step 6 and all results that were ever compared (version 101 and the second round of E442). Env SRC, TAG, NEW_RIVALS as for collect89.py. Usage: dump457.py test|style. Generative AI usage: written with help from Claude."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); f = os.path.join(os.path.dirname(H), "v89nb", "collect89.py"); mode = sys.argv[1]; space = {"__name__": "__main__", "__file__": f}; os.chdir(os.path.dirname(f))
exec(compile(open(f).read(), f, "exec"), space)
g, key = space["g"], space["key"]; own = g["OWN_WORDING"]; known, T = {}, {}
for k, p in g["PAIRS"].items(): known.setdefault(k.split("|")[0], set()).add(p["key"])
for row in g["TEST"]:
    t = row["task_id"]
    if t in own or not g["FINAL"][t][1]: continue
    answer = key(g["FINAL"][t][1]); codes = [c for x in (g["QWEN3_CODES"], g["QWEN35_CODES"], g["CODER_CODES"], g["QWEN3_FIRST"], g["NAME_CODES"]) for c in x.get(t, []) if c]; good = [c for c, o in zip(codes, g["run_codes"](row, codes)) if o and key(o) == answer]
    if not good: print("no program for", t); continue
    c = min(good, key=lambda c: (len(c), c)); T[t] = {"prompt": row["prompt"], "calls": g["shown_calls"](row), "program": c, "results": [g["python_form"](row, c, i) for i in range(len(row["inputs"]))], "known": sorted({answer} | known.get(t, set()))}
json.dump(T, open(f"{H}/tasks_{mode}.json", "w")); print("written:", mode, len(T), "tasks, compared results:", sum(len(x["known"]) - 1 for x in T.values()))
