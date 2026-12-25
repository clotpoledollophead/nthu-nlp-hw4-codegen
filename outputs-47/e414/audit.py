"""E414, reading only: how the judge did in the comparisons in which each of the 37 general rules was chosen (short descriptions; practice labels and
train/dev references, never the test). Then the open test comparisons (plain completions for the other result) with their rules. Written with Claude."""
import collections, json, math, os, sys
H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7)
SRC9 = open(f"{O7}/v100nb/nb100_src.py").read(); P9 = SRC9[SRC9.index("RULES = ["):]; P9 = P9[:P9.index("\n]\n") + 3]; SC9 = {}; exec(P9, SC9); RUL9 = SC9["RULES"]
__file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\"")[0], __file__, "exec"), globals())
KEPT9 = set(json.load(open(f"{O7}/e308/kept308_form.json"))); DROP9 = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
load9 = lambda m, tag: {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{m}{tag}.json")).items()}
got9 = collections.defaultdict(lambda: {"right": [], "wrong": []}); none9 = {"right": [], "wrong": []}; seen9 = collections.Counter()
for m in ("short2", "orig"):
    C4 = load9(m, "_c4")
    for t, k, y, J, P, T, tot in rows(m):
        if m == "short2" and (t not in KEPT9 or t in DROP9) or m == "orig" and t in BE: continue
        c = C4[(t, D[m][k]["new"], D[m][k]["old"])]; j = signal(c, "J"); seen9[y] += 1
        if y not in ("right", "wrong") or j is None: continue
        for r in c["chosen"] or []: got9[r][y].append((j, t[5:] + ("*" if m == "orig" else "")))
        if not c["chosen"]: none9[y].append((j, t[5:]))
print(seen9); mean9 = lambda v: f"{sum(x for x, _ in v) / len(v):+.2f}" if v else "  -  "
print("rule | right rivals: n, mean J, with J<=0 | wrong rivals: n, mean J, with J>0")
for r in sorted(got9, key=lambda r: -len(got9[r]["right"]) - len(got9[r]["wrong"])):
    a, b = got9[r]["right"], got9[r]["wrong"]
    print(f"{r:3} {RUL9[r][0][:26]:26} | {len(a):3} {mean9(a)} {sum(x <= 0 for x, _ in a):3} | {len(b):3} {mean9(b)} {sum(x > 0 for x, _ in b):3} | missed: {' '.join(sorted({t for x, t in a if x <= 0}))[:60]} | fooled: {' '.join(sorted({t for x, t in b if x > 0}))[:60]}")
print("none", len(none9["right"]), mean9(none9["right"]), len(none9["wrong"]), mean9(none9["wrong"]))
