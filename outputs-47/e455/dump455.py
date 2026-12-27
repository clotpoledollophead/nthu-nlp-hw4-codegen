"""Writes the comparison texts of the new results of the second round (e452/heads2_MODE.json, same format as dump452.py, numbers n0, n1, ...) for the advocates of E453 and the slower judge of E456. Env SRC, TAG, NEW_RIVALS as for collect89.py. Usage: dump455.py MODE. Generative AI usage: written with help from Claude."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); f = os.path.join(O, "v89nb", "collect89.py"); mode = sys.argv[1]; space = {"__name__": "__main__", "__file__": f}; os.chdir(os.path.dirname(f))
exec(compile(open(f).read(), f, "exec"), space)
g, key = space["g"], space["key"]; own, C, fresh, N, count = g["OWN_WORDING"], g["CHOSEN"], g["FRESH"], {}, {}
for k, p in g["PAIRS"].items():
    t = k.split("|")[0]
    if t not in own or p["key"] not in fresh.get(t, ()): continue
    count[t] = count.get(t, -1) + 1; N[f"{t}|n{count[t]}"] = {"task": t, "new": p["key"], "old": key(g["FINAL"][t][1]), "rules": bool(C.get(k)), "heads": {o: g["compare_head"](p, o, C.get(k) or [], 4) for o in g["ORDERS2"]}}
json.dump(N, open(f"{O}/e452/heads2_{mode}.json", "w")); print("written:", mode, len(count), "tasks,", len(N), "new comparisons")
