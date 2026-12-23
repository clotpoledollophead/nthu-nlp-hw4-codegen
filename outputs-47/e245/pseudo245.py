"""E245, first question: when the 7B (normal programs and plain completions) and Qwen3-8B (before and after self-repair) all prefer the same result, how often is it right on the labelled tasks, and how many
test tasks and wrong minority results would that give as extra training material for the small judge? Only descriptions, inputs and the models' own programs are used; no test answer. Usage: pseudo245.py. Written with Claude."""
import os, sys; sys.argv = sys.argv[:1]; OUT245 = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(OUT245, "../e241")); sys.path[:0] = [os.getcwd(), "../e216", "../e235"]
from form241 import *
import apply235 as A5
KEY4 = ("c7", "raw", "q3", "q3first")
def small_outs(x): return x
def sources():
    """{(set, task): {column: list of results}} for the labelled tasks (both wordings) and the test tasks."""
    S = {(s, t): {"c7": E.M[s][t]["c7"], "raw": RAWS["7b"][s].get(t, []), "q3": E.M[s][t]["q3"], "q3first": E.M[s][t]["q3first"]} for s in SETS for t in E.M[s]}
    PL = A5.small(json.load(open("outs_imp_test_7b.json"))); S.update({("test", t): {"c7": m["c7"], "raw": PL[t], "q3": m["q3"], "q3first": m["q3first"]} for t, m in V.TEST.items()}); return S
def consensus(m, chat, plain, think):
    """The common favourite result (key) of all four columns, or None."""
    F = {c: favourite(m[c]) for c in KEY4}; ks = {V.K(o) for o, _ in F.values() if o is not None}
    return next(iter(ks)) if len(ks) == 1 and all(o is not None for o, _ in F.values()) and F["c7"][1] >= chat and F["raw"][1] >= plain and min(F["q3"][1], F["q3first"][1]) >= think else None
def wrongs(m, k):
    """{other result: [outputs, summed share]} of the four columns."""
    R = {}
    for c in KEY4:
        for o in m[c]:
            if o and not V.none(o) and V.K(o) != k: R.setdefault(V.K(o), [o, 0.0])[1] += 1 / len(m[c])
    return R
if __name__ == "__main__":
    S = sources(); print({s: sum(x[0] == s for x in S) for s in (*SETS, "test")})
    for chat, plain, think in ((0, 0, 0), (0.3, 0.3, 0.5), (0.5, 0.3, 0.75), (0.5, 0.5, 0.75), (0.5, 0.5, 1.0), (0.7, 0.5, 1.0), (0.8, 0.7, 1.0)):
        line = f"shares >= {chat}/{plain}/{think}:"
        for s in SETS:
            K_ = {t: consensus(m, chat, plain, think) for (q, t), m in S.items() if q == s}; n = [t for t, k in K_.items() if k]; bad = [t[5:] for t in n if K_[t] != E.R[s][t]]; line += f" {s} {len(n)} tasks, wrong {len(bad)} ({' '.join(bad)}) |"
        T = {t: consensus(m, chat, plain, think) for (q, t), m in S.items() if q == "test"}; n = [t for t, k in T.items() if k]; W = {t: wrongs(S["test", t], T[t]) for t in n}; print(line, f"test {len(n)} tasks, with at least one wrong result {sum(bool(w) for w in W.values())}, wrong results {sum(map(len, W.values()))}, of these seen in >= 2 programs or share >= 0.05: {sum(v[1] >= 0.05 for w in W.values() for v in w.values())}, affected tasks inside: {sum(t in E.KNOWN for t in n)}")
