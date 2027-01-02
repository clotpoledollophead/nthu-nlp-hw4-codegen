"""Reading only: for every right rival (practice, labelled) the signals J, J4, P, T and TP, and which rule stops it. Written with Claude."""
import os, sys, json; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
KEPT9 = set(json.load(open(f"{O7}/e308/kept308_form.json"))); DROP9 = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
load9 = lambda m, tag: {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{m}{tag}.json")).items()}; fmt = lambda x: "  -  " if x is None else f"{x:+.2f}"
for m in ("short2", "orig"):
    C4, CT = load9(m, "_c4"), load9(m, "_dy"); out = []; bad = []
    for t, k, y, J, P, T, tot in rows(m):
        if m == "short2" and (t not in KEPT9 or t in DROP9): continue
        i = (t, D[m][k]["new"], D[m][k]["old"]); j4 = signal(C4[i], "J"); th = [x for v in CT[i].get("think", {}).values() for x in v]; T9 = sum(th) / len(th) if th else None; tp = CT[i].get("tp")
        if y == "right": out.append((t[5:] + ("*" if m == "orig" and t in BE else ""), J, j4, P, T9, tp))
        elif j4 > 0 and P > 0: bad.append((t[5:], y, J, j4, P, T9, tp))
    print(m, "right rivals: task J J4 P T TP"); print("\n".join(f"  {a:6} {fmt(b)} {fmt(c)} {fmt(d)} {fmt(e)} {fmt(f)}" for a, b, c, d, e, f in sorted(out, key=lambda r: -(r[2] > 0) - (r[3] > 0)))); print("  not right, but J4 > 0 and P > 0:", [(a, b, round(c, 2), round(d, 2), round(e, 2), fmt(f), fmt(g)) for a, b, c, d, e, f, g in bad])
