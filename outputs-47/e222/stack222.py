"""E222, general tool: the learned vote with any set of extra signals, all of them together (no picking), one task left out at a time, L2 = 1.0, with the shuffle test.
Signals: es3 es35 = second look of each model; kb W K KW = picks of Qwen3.5-9B with that prompt; twil = TwIL-8B's own programs; NAME+NAME = the mean of several (for example kb+K);
NAME~ = the letter probabilities of the picks instead of the written letters (worker226.py).
Usage: stack222.py [quick] SIGNAL ... ; a signal whose answers are missing on one set stops the run. Written with Claude."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1")
import signals222 as S2
from signals222 import *
F = {"kb": {"orig": ("e221/kb.jsonl", "e221/kb_q35.jsonl"), "style": ("e214/vb.jsonl", "e214/vb_q35.jsonl")}, **{k: {"orig": (f"e226/o_{k}.jsonl", f"e226/o_{k}_q35.jsonl"), "style": (f"e226/s_{k}.jsonl", f"e226/s_{k}_q35.jsonl")} for k in ("W", "K", "KW")}}
def soft(q, a):
    """Mean probability of every option over the orders, from the third phase of worker226.py."""
    Q = json.load(open(str(q) + ".options.json")); D = {}
    for r in map(json.loads, open(a)):
        _, t, k = r["id"].split("|"); o = Q[t]["orders"][int(k)]; ok = {c: v for c, v in r["p"][0].items() if "ABCDEF".index(c) < len(o)}; tot = sum(ok.values()) or 1; d = D.setdefault(t, Counter())
        for c, v in ok.items(): d[V.K(Q[t]["options"][o["ABCDEF".index(c)]])] += v / tot / len(Q[t]["orders"])
    return D
def twil(w):
    p = O / ("e225/outs225.json" if w == "orig" else "e225/twil_style.json"); return {t: shares([E.un(o) if isinstance(o, str) else o for o in L], max(len(L), 1)) for t, L in json.load(open(p)).items()}
def one(name, w):
    if name in ("es3", "es35"): return {t: shares(E.N[w][t].get("q" + name[2:], []), 4) for t in E.N[w]}
    if name == "twil": return twil(w)
    pick = soft if name.endswith("~") else choices; name = name.rstrip("~"); q, a = F[name][w]; n = len(json.load(open(O / (q + ".options.json")))) * 4; got = sum(1 for _ in open(O / a)); assert got == n, f"{name} {w}: {got} of {n} answers"
    return pick(O / q, O / a)
def signal(spec, w):
    D = [one(n, w) for n in spec.split("+")]; return {t: {k: sum(d.get(t, {}).get(k, 0.0) for d in D) / len(D) for k in {k for d in D for k in d.get(t, {})}} for t in {t for d in D for t in d}}
if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "quick"]; base = {w: {t for t in E.M[w] if V.K(V.answer(E.M[w][t])) == E.R[w][t]} for w in SETS}; S2.S = S = {w: {a: signal(a, w) for a in args} for w in SETS}
    d = lambda a, b: " ".join(sorted((t[5:] for t in a - b), key=int)) or "-"; T = tables(S); total = {}
    for l2 in (1.0, 3.0, 0.3):
        r = cv(T, l2); total[l2] = sum(map(len, r.values())); print(("RULE " if l2 == 1.0 else "     ") + f"l2 {l2}: " + " | ".join(f"{w} {len(r[w])} (+{d(r[w], base[w])} | -{d(base[w], r[w])})" for w in SETS), "| both", total[l2], "(now 219)")
    data = [(T[w][t][1], T[w][t][0].index(E.R[w][t])) for w in SETS for t in T[w] if E.R[w][t] in T[w][t][0] and len(T[w][t][0]) > 1]; print("weights:", {n: round(float(x), 1) for n, x in zip(["c7", "q3", "q3first", "q35", *args], fit(data, 1.0))})
    if "quick" not in sys.argv:
        with get_context("fork").Pool(8) as pool: runs = pool.map(shuffled, range(2026, 2066))
        print("shuffled signals: highest five", sorted(runs)[-5:], "|", sum(x >= total[1.0] for x in runs), "of 40 reach", total[1.0])
