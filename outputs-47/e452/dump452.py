"""E452/E453: runs v89nb/collect89.py for one task set (version 101 with the new results of E448, src448.py) and writes what the next two experiments need: tasks_MODE.json {task: {"prompt", "calls", "program": the shortest program behind the answer of step 6, "results": what it returns for every call in Python form, "known": all results that were ever compared}}
and heads_MODE.json {comparison: {"task", "new", "old", "heads": {order: description + both results + chosen rules, exactly as the quick comparison of step 9 shows them}, "rules": true if rules were chosen}}. Env SRC, TAG, NEW_RIVALS as for collect89.py. Usage: dump452.py MODE. Generative AI usage: written with help from Claude."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); f = os.path.join(os.path.dirname(H), "v89nb", "collect89.py"); mode = sys.argv[1]; space = {"__name__": "__main__", "__file__": f}; os.chdir(os.path.dirname(f))
exec(compile(open(f).read(), f, "exec"), space)
g, key = space["g"], space["key"]; own = g["OWN_WORDING"]; P = {k: p for k, p in g["PAIRS"].items() if k.split("|")[0] in own}; C, H8 = g["CHOSEN"], {}
for k, p in P.items(): H8[k] = {"task": k.split("|")[0], "new": p["key"], "old": key(g["FINAL"][k.split("|")[0]][1]), "rules": bool(C.get(k)), "heads": {o: g["compare_head"](p, o, C.get(k) or [], 4) for o in g["ORDERS2"]}}
T = {}
for row in g["TEST"]:
    t = row["task_id"]
    if t not in own or not g["FINAL"][t][1]: continue
    answer = key(g["FINAL"][t][1]); codes = [c for x in (g["QWEN3_CODES"], g["QWEN35_CODES"], g["CODER_CODES"], g["QWEN3_FIRST"]) for c in x.get(t, []) if c]; good = [c for c, o in zip(codes, g["run_codes"](row, codes)) if o and key(o) == answer]
    if not good: print("no program for", t); continue
    c = min(good, key=lambda c: (len(c), c)); T[t] = {"prompt": row["prompt"], "calls": g["shown_calls"](row), "program": c, "results": [g["python_form"](row, c, i) for i in range(len(row["inputs"]))], "known": sorted({answer} | {p["key"] for k, p in P.items() if k.split("|")[0] == t})}
json.dump(H8, open(f"{H}/heads_{mode}.json", "w")); json.dump(T, open(f"{H}/tasks_{mode}.json", "w")); print("written:", mode, len(T), "tasks,", len(H8), "comparisons")
