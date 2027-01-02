"""E229: how good are the cheap signals alone, and what do they add to the learned vote? Rule (written before any result): all of them at once, no picking, together with the second look and the
picks kb: original descriptions >= 108, both sets >= 223, at most 5% of 40 shuffles reach the total. Usage: eval229.py [stack SIGNAL ...]. Written with Claude."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path.insert(0, "../e222")
import signals222 as S2, stack222 as K2
from signals222 import *
from pathlib import Path
H = Path(__file__).resolve().parent; QF = {"orig": O / "e221/kb.jsonl.options.json", "style": O / "e214/vb.jsonl.options.json", "known": O / "e214/k.jsonl.options.json"}; OPT = {s: json.load(open(p)) for s, p in QF.items()}
KN = {t: V.K(V.V85[t]) for t in OPT["known"]}; RIGHT = {"orig": E.R["orig"], "style": E.R["style"], "known": KN}
def load(model):
    """-> let[kind][set][task] = {result: probability}, rev[set][task] = {result: 0..1, 1 = the program that explains the description best}"""
    let, rv = {}, {}
    for r in map(json.loads, open(H / f"probe_{model}.jsonl")):
        p = r["id"].split("|")
        if p[0] == "let":
            _, kind, s, t, k = p; q = OPT[s][t]; o = q["orders"][int(k)]; tot = sum(v for c, v in r["p"].items() if "ABCDEF".index(c) < len(o)) or 1
            for c, v in r["p"].items():
                if "ABCDEF".index(c) < len(o): d = let.setdefault(kind, {}).setdefault(s, {}).setdefault(t, Counter()); d[V.K(q["options"][o["ABCDEF".index(c)]])] += v / tot / len(q["orders"])
        else: _, s, t, i, j = p; rv.setdefault(s, {}).setdefault(t, {}).setdefault(V.K(OPT[s][t]["options"][int(i)]), []).append(r["lp"])
    rev = {s: {t: {k: 1 + max((np.mean(x) - max(np.mean(y) for y in d.values())) / 10, -1) for k, x in d.items()} for t, d in D.items()} for s, D in rv.items()}
    return let, rev
def mean(Ds): return {t: {k: sum(d.get(t, {}).get(k, 0) for d in Ds) / len(Ds) for k in {k for d in Ds for k in d.get(t, {})}} for t in {t for d in Ds for t in d}}
def acc(D, s): can = [t for t in OPT[s] if RIGHT[s][t] in map(V.K, OPT[s][t]["options"])]; return f"{sum(max(D[t], key=D[t].get) == RIGHT[s][t] for t in can)}/{len(can)}"
if __name__ == "__main__":
    M = [m for m in ("q35", "q3", "7b") if (H / f"probe_{m}.jsonl").exists()]; SIG = {}
    votes = {s: sum(V.K(V.answer(E.M["affected" if s == "known" else s][t])) == RIGHT[s][t] for t in OPT[s] if RIGHT[s][t] in map(V.K, OPT[s][t]["options"])) for s in OPT}; print("right option chosen, among disputed tasks that have one | the vote:", votes)
    for m in M:
        let, rev = load(m); al = {s: mean([let[k][s] for k in let]) for s in OPT}; SIG["let_" + m] = al; SIG["rev_" + m] = rev
        for s in OPT: print(f"  {m:3s} {s:5s} letters: " + " ".join(f"{k} {acc(let[k][s], s)}" for k in ("kb", "W", "K", "KW")) + f" | all {acc(al[s], s)} | description from program {acc(rev[s], s)}")
    extra = sys.argv[2:] if sys.argv[1:2] == ["stack"] else []
    S2.S = S = {w: {**{a: K2.signal(a, w) for a in extra}, **{n: SIG[n][w] for n in SIG}} for w in SETS}; base = {w: {t for t in E.M[w] if V.K(V.answer(E.M[w][t])) == E.R[w][t]} for w in SETS}; T = tables(S); d = lambda a, b: " ".join(sorted((t[5:] for t in a - b), key=int)) or "-"; total = {}
    for l2 in (1.0, 3.0, 0.3):
        r = cv(T, l2); total[l2] = sum(map(len, r.values())); print(("RULE " if l2 == 1.0 else "     ") + f"l2 {l2}: " + " | ".join(f"{w} {len(r[w])} (+{d(r[w], base[w])} | -{d(base[w], r[w])})" for w in SETS), "| both", total[l2], "(now 219)", "PASSES 1" if l2 == 1.0 and len(r["orig"]) >= 108 and total[l2] >= 223 else "")
    data = [(T[w][t][1], T[w][t][0].index(E.R[w][t])) for w in SETS for t in T[w] if E.R[w][t] in T[w][t][0] and len(T[w][t][0]) > 1]; print("weights:", {n: round(float(x), 1) for n, x in zip(["c7", "q3", "q3first", "q35", *S["orig"]], fit(data, 1.0))})
    with get_context("fork").Pool(8) as pool: runs = pool.map(shuffled, range(2026, 2066))
    print("shuffled signals: highest five", sorted(runs)[-5:], "|", sum(x >= total[1.0] for x in runs), "of 40 reach", total[1.0])
