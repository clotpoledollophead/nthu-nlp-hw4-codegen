"""E238d: do the weights of V88's vote depend on which labelled wording they are fitted on? Fits on both, on the original and on the test-style wording; every fit is scored on the other wording (never
the same task: one task left out). Usage: fitsets238.py. Written with Claude."""
from simple238 import *
def fits(tr, te, sg, RW1):
    R = table6(RW1, [], sg); lab = {k: (X, y) for k, (_, X, y) in R.items() if k[0] != "known" and y is not None}; pen = [1.0] * 5 + [0.05] * len(sg); ok = {}
    for t in {t for s, t in lab if s in te}:
        v, _ = fit2([d for k, d in lab.items() if k[0] in tr and k[1] != t], pen)
        for s in te:
            if (s, t) in lab: ok[s, t] = int(np.argmax(lab[s, t][0] @ v)) == lab[s, t][1]
    w, _ = fit2([d for k, d in lab.items() if k[0] in tr], pen); kn = sum(1 for (s, t), (_, X, y) in R.items() if s == "known" and y is not None and int(np.argmax(X @ w)) == y); return ok, w, kn
if __name__ == "__main__":
    M, RW = raws_of(); G, P = parts(); PX = average([G["let_W"], G["many_M"], G["many_MS"]])
    for name, sg in (("W, M, MS", [PX]), ("W only", [G["let_W"]])):
        for tr in (("orig", "style"), ("orig",), ("style",)):
            ok, w, kn = fits(tr, ("orig", "style"), sg, RW[:1]); T = total(ok); print(f"{name:9s} fitted on {'+'.join(tr):11s}: {T} both {sum(T.values())} | affected {kn} | weights {w.round(2).tolist()}")
