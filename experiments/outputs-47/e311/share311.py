"""E311: how often do the 7B's programs give the right result when they are written for the exact sentences of the rewording model, compared with programs for the short sentence itself (same model, same prompt, 40 programs)?
Mean over tasks of the share of right programs, with the standard error of the paired difference. orig = disputed labelled tasks (reference results), short2 = really shortened practice sentences (version 89's answers for the exact
sentences). Usage: share311.py [SOLVED.jsonl]. Written with Claude."""
import json, os, sys; ARG = sys.argv[1:]; sys.argv = ["x"]; MINE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.abspath(ARG[0]) if ARG else f"{MINE}/solved.jsonl"; sys.path.insert(0, MINE); os.chdir(MINE)
from make311 import *
from collections import defaultdict
sys.path.insert(0, "../e248"); from eval248 import V
L = json.load(open("../v89nb/cache/lab89.json")); BE = {"MBPP/" + t for t in re.search(r'BEHIND = \{"MBPP/" \+ t for t in "([\d ]+)"', open("../e257/make257.py").read())[1].split()}
def share(P):
    """{(set, task): share of programs with the right result}"""
    items = [(m, t, x) for (m, t), X in P.items() for x in X]
    def run(it):
        m, t, x = it
        try: c = g["clean_code"](x, ROW[t]); o = g["collect_outputs"](ROW[t], c) if c else []; return bool(o) and V.K(o) == V.K(L[m][t]["ref"])
        except Exception: return False
    n, r = Counter(), Counter()
    for (m, t, _), y in zip(items, g["sandbox_pool"].map(run, items)): n[m, t] += 1; r[m, t] += y
    return {k: r[k] / n[k] for k in n}
if __name__ == "__main__":
    NEW, OLD = defaultdict(list), defaultdict(list)
    for r in map(json.loads, open(FILE)):
        m, t, _ = r["id"].split("|")
        if m in ("orig", "short2"): NEW[m, t] += r["texts"]
    p = Path(f"{MINE}/../e308/coder_out.jsonl")
    if p.exists(): [OLD["short2", r["id"]].extend(r["texts"]) for r in map(json.loads, open(p)) if ("short2", r["id"]) in NEW]
    A = share(NEW); B = share(OLD); B.update({("orig", t): sum(V.K(o) == V.K(L["orig"][t]["ref"]) for c in L["orig"][t]["c7"] if (o := g["collect_outputs"](ROW[t], c))) / max(1, len(L["orig"][t]["c7"])) for m, t in NEW if m == "orig"})
    json.dump({"|".join(k): [v, B.get(k)] for k, v in A.items()}, open(f"{MINE}/share_{Path(FILE).stem}.json", "w"))
    for m in ("orig", "short2"):
        for name, T in ((m, [k for k in A if k[0] == m]), (m + " without the rule tasks", [k for k in A if k[0] == m and k[1] not in BE])) if m == "orig" else ((m, [k for k in A if k[0] == m]),):
            both = [(A[k], B[k]) for k in T if k in B]
            if not both: print(f"{name}: {len(T)} tasks, reworded {sum(A[k] for k in T) / max(1, len(T)):.3f}, no programs for the short sentence yet"); continue
            d = [a - b for a, b in both]; mean = sum(d) / len(d); se = (sum((x - mean) ** 2 for x in d) / (len(d) - 1) / len(d)) ** .5
            print(f"{name}: {len(both)} tasks, share of right programs: reworded {sum(a for a, _ in both) / len(both):.3f}, short sentence {sum(b for _, b in both) / len(both):.3f}, difference {mean:+.3f} +- {se:.3f} | clearly better (+0.3) {sum(x > .3 for x in d)}, clearly worse {sum(x < -.3 for x in d)}")
