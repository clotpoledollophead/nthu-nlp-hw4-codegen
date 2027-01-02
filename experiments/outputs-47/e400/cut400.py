"""E400 a: is the quick comparison (J) more reliable when the judge finished its text than when the text was cut at 900 tokens, and do other ways of reading the same four answers separate right from wrong results better? Uses only the stored answers. Written with Claude."""
import os, sys, json, math, random
H8 = os.path.dirname(os.path.abspath(__file__)); O8 = os.path.dirname(H8); sys.argv = ["auc393.py"]
exec(compile(open(f"{O8}/e393/auc393.py").read().replace("os.path.abspath(__file__)", repr(f"{O8}/e393/auc393.py")).split("ROWSX = []")[0], "auc393", "exec"), globals())
def label(m, c):
    ref = V.K(L[m][c["t"]]["ref"]); a, b = V.K(json.loads(c["new"])) == ref, V.K(json.loads(c["old"])) == ref
    return "right" if a else "wrong" if b else "neither"
def auc(X, f):
    R = [f(x) for x in X if x["y"] == "right"]; W = [f(x) for x in X if x["y"] == "wrong"]
    return sum((a > b) + 0.5 * (a == b) for a in R for b in W) / max(1, len(R) * len(W)), len(R), len(W)
ROWS = {}
for m in ("short2", "orig"):
    C = json.load(open(f"{O8}/v89nb/cache/comp_{m}_dj.json")); X = {}
    for kind in ("with_rules", "without_rules"):
        for l in open(f"{O8}/v89nb/cache/dump_{kind}_{m}_dj.jsonl"):
            r = json.loads(l); k, order = r["key"].rsplit("|", 1)
            if k not in C or k not in D[m] or D[m][k]["new"] != C[k]["new"]: continue
            c = C[k]
            if (kind == "with_rules") != (c["with"] is not None): continue
            t = k.split("|")[0]
            if t not in L[m]: continue
            x = X.setdefault(k, {"t": t, "k": k, "J": c["with"] if c["with"] is not None else c["without"], "ans": []}); c["t"] = t; x["y"] = label(m, c)
            sign = 1 if order == "new first" else -1
            for s, p in zip(r["texts"], r["p"]):
                low = s.lower(); x["ans"].append({"d": sign * (p["a"] - p["b"]), "same": p["a"] + p["b"], "neither": p["neither"], "both": p["both"], "done": "correct:" in low[-200:] or "**correct" in low[-200:], "n": len(s)})
    ROWS[m] = [x for x in X.values() if x["y"] in ("right", "wrong") and not (m == "orig" and x["t"] in BE)]
if __name__ == "__main__":
    for m, X in ROWS.items():
        A = [a for x in X for a in x["ans"]]; print(m, len(X), "comparisons", len(A), "answers, finished", round(sum(a["done"] for a in A) / len(A), 3), "characters", sum(a["n"] for a in A) // len(A))
        mean = lambda v: sum(v) / len(v) if v else 0.0
        print("   J stored", *auc(X, lambda x: x["J"]), "| recomputed", *auc(X, lambda x: mean([a["d"] for a in x["ans"]])))
        for name, f in (("finished answers only", lambda x: mean([a["d"] for a in x["ans"] if a["done"]])), ("cut answers only", lambda x: mean([a["d"] for a in x["ans"] if not a["done"]])),
                        ("weighted by a+b", lambda x: sum(a["d"] for a in x["ans"]) / (sum(a["same"] for a in x["ans"]) + 1e-9)), ("finished count double", lambda x: sum(a["d"] * (1 + a["done"]) for a in x["ans"]) / sum(1 + a["done"] for a in x["ans"])),
                        ("sign votes", lambda x: mean([(a["d"] > 0) - (a["d"] < 0) for a in x["ans"]])), ("minus neither", lambda x: mean([a["d"] * (1 - a["neither"]) for a in x["ans"]])), ("smallest of four", lambda x: min(a["d"] for a in x["ans"])), ("two orders: smaller", lambda x: min(mean([a["d"] for a in x["ans"][:2]]), mean([a["d"] for a in x["ans"][2:]])))):
            print(f"   {name:24}", "%.3f right %d wrong %d" % auc(X, f))
        for name, g in (("all four finished", lambda x: all(a["done"] for a in x["ans"])), ("some cut", lambda x: not all(a["done"] for a in x["ans"])), ("half or more cut", lambda x: sum(not a["done"] for a in x["ans"]) >= 2)):
            Z = [x for x in X if g(x)]; print(f"   only comparisons with {name:20}", "%.3f right %d wrong %d" % auc(Z, lambda x: x["J"]))
