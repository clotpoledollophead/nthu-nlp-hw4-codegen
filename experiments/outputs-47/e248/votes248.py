"""E248: variants of V87's vote on the rewritten disputed test tasks (blind reading) and on the labelled tasks (orig / style). q35 = Qwen3.5-9B's 4 programs. No model runs. Usage: votes248.py. Written with Claude."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from eval248 import *
sys.path.insert(0, "../e241"); from form241 import E, SETS, num, RAWS
def cnt(parts):
    c, f = Counter(), {}
    for L, w in parts:
        for o in L:
            if o and not V.none(o): k = V.K(o); c[k] += w; f.setdefault(k, o)
    return c, f
def top(parts): c, f = cnt(parts); return f[max(c, key=c.get)] if c else None
def agree(m, need=7):
    c, f = cnt([(m["q3first"], 1), (m["q35"], 1)]); k = max(c, key=c.get) if c else None; return f[k] if k and c[k] >= need else None
R_ = {"V87": lambda m, p: V.answer(m), "q35 counts for every answer (x10) + agreement rule": lambda m, p: agree(m) or top([(m["c7"], 1), (m["q3"], 10), (m["q35"], 10)]), "q35 x10, no agreement rule": lambda m, p: top([(m["c7"], 1), (m["q3"], 10), (m["q35"], 10)]),
      "q35 x5": lambda m, p: agree(m) or top([(m["c7"], 1), (m["q3"], 10), (m["q35"], 5)]), "q35 x15": lambda m, p: agree(m) or top([(m["c7"], 1), (m["q3"], 10), (m["q35"], 15)]), "all 12 reasoning programs x5": lambda m, p: top([(m["c7"], 1), (m["q3"], 5), (m["q3first"], 5), (m["q35"], 5)]), "all 12 x10": lambda m, p: top([(m["c7"], 1), (m["q3"], 10), (m["q3first"], 10), (m["q35"], 10)]),
      "all 12 x5 + plain x1": lambda m, p: top([(m["c7"], 1), (p, 1), (m["q3"], 5), (m["q3first"], 5), (m["q35"], 5)]), "all 12 x10 + plain x1": lambda m, p: top([(m["c7"], 1), (p, 1), (m["q3"], 10), (m["q3first"], 10), (m["q35"], 10)]), "q35 x10 + plain x1 + agreement rule": lambda m, p: agree(m) or top([(m["c7"], 1), (p, 1), (m["q3"], 10), (m["q35"], 10)])}
if __name__ == "__main__":
    PL = json.load(open("outs_imp_test_7b.json")); b = None
    for n, f in R_.items():
        r = right({t: f(V.TEST[t], PL[t]) for t in READ}); b = b or r; lab = {s: {t for t in E.M[s] if (lambda o: o is not None and V.K(o) == E.R[s][t])(f(E.M[s][t], RAWS["7b"][s].get(t, [])))} for s in SETS}; b2 = lab if n == "V87" else b2
        d = lambda x, y: " ".join(sorted((t[5:] for t in x - y), key=int)) or "-"; print(f"{n:52s} reading {len(r)} (+ {d(r, b)} | - {d(b, r)}) | orig {len(lab['orig'])} (+ {d(lab['orig'], b2['orig'])} | - {d(b2['orig'], lab['orig'])}) | style {len(lab['style'])} (+ {d(lab['style'], b2['style'])} | - {d(b2['style'], lab['style'])})")
