"""E404: the comparisons that get the slower looks with up to four calls: close under J4, the plain programs favour the other result (every rule that can pass asks for this), at least three differing calls, and (practice, labelled) tasks whose score can change. Writes ask404.json. Usage: list404.py TAG (comp files with J4). Written with Claude."""
import os, sys, json; TAG9 = sys.argv[1] if len(sys.argv) > 1 else "_ej"; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
skip = json.load(open(f"{O7}/e396/skip396.json")); out = {}
for m in ("short2", "orig", "test"):
    C9 = {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{m}{'_c4b' if m == 'test' else TAG9}.json")).items() if c["own"]}; out[m] = []; ys = []
    for t, k, y, J, P, T, tot in rows(m):
        c = C9.get((t, D[m][k]["new"], D[m][k]["old"])); j4 = signal(c, "J") if c else None; n = sum(a != b for a, b in zip(json.loads(D[m][k]["old"]), json.loads(D[m][k]["new"])))
        if j4 is None or P <= 0 or n < 3 or t in skip.get(m, []) or lo(j4) + lo(P) < math.log(1 / 9) - 1e-9: continue
        out[m].append([t, D[m][k]["new"]]); ys.append(y)
    print(m, len(out[m]), "comparisons", {y: ys.count(y) for y in set(map(str, ys))} if m != "test" else "in " + " ".join(sorted({x[0][5:] for x in out[m]}, key=int)))
json.dump(out, open(f"{H7}/ask404.json", "w"))
