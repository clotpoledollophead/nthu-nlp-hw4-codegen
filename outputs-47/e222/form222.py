"""E224: do the results themselves say which reading is right? Test authors choose calls that show something, so a right result may more often have different, non-trivial values. General features of
a candidate's outputs (never of the description), added to the learned vote of learn222.py and scored the same way (leave one task out, L2 = 1.0). Written with Claude."""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from learn222 import *
def trivial(v): return v is None or v is False or v == 0 or v == -1 or v == "" or v == [] or v == {}
def size(v): return sum(map(size, v)) + 1 if isinstance(v, list) else sum(size(x) for x in v.values()) + 1 if isinstance(v, dict) else len(v) / 8 + 1 if isinstance(v, str) else 1
def depth(v): return 1 + max(map(depth, v), default=0) if isinstance(v, list) else 0
def feats(k):
    o = json.loads(k); n = len(o); return {"different": len({json.dumps(x) for x in o}) / n, "trivial": sum(map(trivial, o)) / n, "none": sum(x is None for x in o) / n, "size": np.log(sum(map(size, o)) / n), "depth": max(map(depth, o)), "text": sum(isinstance(x, str) for x in o) / n, "list": sum(isinstance(x, list) for x in o) / n}
NAMES = ["different", "trivial", "none", "size", "depth", "text", "list"]
def table2(which, use):
    T = {}
    for t, (keys, X) in table(which, [], False).items():
        F = [feats(k) for k in keys]; T[t] = keys, np.hstack([X, np.array([[f[u] for u in use] for f in F]).reshape(len(keys), len(use))])
    return T
if __name__ == "__main__":
    base = {w: {t for t in E.M[w] if V.K(V.answer(E.M[w][t])) == E.R[w][t]} for w in SETS}
    from multiprocessing import get_context
    def job(use):
        tabs = {w: table2(w, use) for w in SETS}; r = cv(tabs, 1.0); data = [(tabs[w][t][1], tabs[w][t][0].index(E.R[w][t])) for w in SETS for t in tabs[w] if E.R[w][t] in tabs[w][t][0] and len(tabs[w][t][0]) > 1]; w = fit(data, 1.0)
        return use, {s: (len(r[s]), sorted((t[5:] for t in r[s] - base[s]), key=int), sorted((t[5:] for t in base[s] - r[s]), key=int)) for s in SETS}, w[4:].round(2).tolist()
    J = [[]] + [[n] for n in NAMES] + [["different", "trivial"], ["different", "trivial", "none"], ["size", "depth"], NAMES]
    with get_context("fork").Pool(8) as p:
        for use, s, w in p.imap(job, J): print(f"{'+'.join(use) or 'votes only':34s} " + " | ".join(f"{x} {s[x][0]} (+{' '.join(s[x][1]) or '-'} -{' '.join(s[x][2]) or '-'})" for x in SETS), "| both", sum(s[x][0] for x in SETS), "| weights", w)
