"""Follow-up to E426 (exploratory): rivals that the nine prompt forms prefer although the comparison is against them. Generative AI usage: written with help from Claude."""
import json, os, sys
HS2 = os.path.dirname(os.path.abspath(__file__)); OS2 = os.path.dirname(HS2); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{OS2}/v89nb")
from score89 import BE, V, signal
LABS = json.load(open(f"{OS2}/v89nb/cache/lab89.json")); KEEPS = set(json.load(open(f"{OS2}/e308/kept308_form.json"))) - {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
for tag, name in (("_bQ", "six forms"), ("_bP9", "nine forms")):
    print("==", name)
    for th in (0.05, 0.1, 0.2, 0.3, 0.4, 0.5):
        out = []
        for m in ("short2", "orig"):
            best = {}
            for k, c in json.load(open(f"{OS2}/v89nb/cache/comp_{m}{tag}.json")).items():
                t = k.split("|")[0]
                if m == "short2" and t not in KEEPS: continue
                j, p = signal(c, "J"), c["plain"]
                if j is None or p is None or j > 0 or p < th: continue
                if p > best.get(t, (-9,))[0]: ref = V.K(LABS[m][t]["ref"]); best[t] = (p, "+" if V.K(json.loads(c["new"])) == ref else "-" if V.K(json.loads(c["old"])) == ref else "o")
            out.append(f"{m}: " + " ".join(x + t[5:] + ("r" if m == "orig" and t in BE else "") for t, (p, x) in sorted(best.items(), key=lambda y: "+-o".index(y[1][1]))))
        T = {}
        for k, c in json.load(open(f"{OS2}/v89nb/cache/comp_test{tag}.json")).items():
            if (signal(c, "J") or 0) <= 0 and c["plain"] >= th: T.setdefault(k.split("|")[0][5:], k)
        print(f"P >= {th}, comparison against it | " + " | ".join(out) + " | test: " + " ".join(sorted(T, key=int)))
