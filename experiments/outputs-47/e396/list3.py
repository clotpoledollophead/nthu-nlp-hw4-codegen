"""E396 + E399 together: the comparisons that need a slower look (T and TP) if the quick comparison sees up to four calls (J4): every close comparison of the short descriptions under J4, in tasks whose score can change (skip396.json) and in all test tasks. Writes ask3.json (with the list of the second stage of E396 included). Usage: list3.py TAG (comp files with J4). Written with Claude."""
import os, sys, json; TAG9 = sys.argv[1] if len(sys.argv) > 1 else "_ej"; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{H7}/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
skip = json.load(open(f"{H7}/skip396.json")); two = json.load(open(f"{H7}/ask2.json")); three = {}
for m in ("short2", "orig", "test"):
    if not os.path.exists(f"{O7}/v89nb/cache/comp_{m}{TAG9}.json"): print(m, "not collected yet"); three[m] = two[m]; continue
    C9 = {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{m}{TAG9}.json")).items() if c["own"]}; have = {tuple(x) for x in two[m]}; more, up, none = [], 0, 0
    for t, k, y, J, P, T, tot in rows(m):
        c = C9.get((t, D[m][k]["new"], D[m][k]["old"])); j4 = signal(c, "J") if c else None
        if j4 is None: none += 1; continue
        if t in skip.get(m, []) or lo(j4) + lo(P) < math.log(1 / 9) - 1e-9: continue
        up += 1
        if (t, D[m][k]["new"]) not in have: more.append([t, D[m][k]["new"]])
    three[m] = two[m] + more; print(m, "close with J4:", up, "| not on the list so far:", len(more), "| without J4:", none, "|", " ".join(x[0][5:] for x in more)[:300])
json.dump(three, open(f"{H7}/ask3.json", "w"))
