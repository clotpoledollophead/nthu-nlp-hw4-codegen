"""E396: tasks of the practice set and of the labelled tasks for which no answer of the slower look can change a score: neither the present answer nor any rival is right, or (practice) the task is not in the filtered set or its label is doubtful. They are not asked; test tasks are never skipped. Writes skip396.json (a list for each set). Written with Claude."""
import os, sys, json; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); sys.argv = ["count396.py"]; __file__ = f"{H7}/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
DROP7 = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KEPT7 = set(json.load(open(f"{O7}/e308/kept308_form.json"))); out = {}
for m in ("short2", "orig"):
    comp = json.load(open(f"{O7}/v89nb/cache/comp_{m}_dz.json")) if os.path.exists(f"{O7}/v89nb/cache/comp_{m}_dz.json") else D[m]
    T7 = {}
    for k, c in comp.items(): T7.setdefault(k.split("|")[0], []).append(c)
    skip = set()
    for t, cs in T7.items():
        if m == "short2" and (t in DROP7 or t not in KEPT7): skip.add(t); continue
        if t not in L[m]: skip.add(t); continue
        ref = V.K(L[m][t]["ref"])
        if V.K(json.loads(cs[0]["old"])) != ref and all(V.K(json.loads(c["new"])) != ref for c in cs): skip.add(t)
    out[m] = sorted(skip); print(m, len(T7), "tasks with rivals,", len(skip), "skipped,", sum(len(cs) for t, cs in T7.items() if t not in skip), "comparisons left")
json.dump(out, open(f"{H7}/skip396.json", "w"))
