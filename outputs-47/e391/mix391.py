"""E391: separation of the mean of several settings of the plain completions (shares389.json), against the present setting; with a bootstrap over tasks. FORMS=1 also puts each mean in the place of the own form in the mean of the six forms.
Usage: mix391.py NAME=set+set+... [...]. Written with Claude."""
import json, os, sys; ARGM = sys.argv[1:]; HM = os.path.dirname(os.path.abspath(__file__)); OM = os.path.dirname(HM)
src = open(f"{OM}/e389/score389.py").read().split("store = f")[0].replace("os.path.abspath(__file__)", repr(f"{OM}/e389/score389.py")); sys.argv = ["score389.py", "t10"]; exec(compile(src, "score389", "exec"), globals())
SH = json.load(open(f"{OM}/e389/shares389.json")); JOINF = {m: {f: {(k.split("|")[0], c["new"], c["old"]): c.get("ps") for k, c in json.load(open(f"{OM}/v89nb/cache/comp_{m}_w{f}.json")).items()} for f in ("page", "header", "recite", "middle", "cpp") if os.path.exists(f"{OM}/v89nb/cache/comp_{m}_w{f}.json")} for m in MODES}
def data(m, parts, forms):
    R = []
    for k, c in C[m].items():
        t = k.split("|")[0]
        if f"{m}|{t}" not in SH["k8"] or (m == "short2" and (t not in KEEP or t in DROP)) or (m == "orig" and t in BE): continue
        ref = V.K(L[m][t]["ref"]); a, b = V.K(json.loads(c["new"])), V.K(json.loads(c["old"]))
        if (a == ref) == (b == ref): continue
        s = c["plain"] if parts is None else sum(SH[p][f"{m}|{t}"].get(a, 0) - SH[p][f"{m}|{t}"].get(b, 0) for p in parts) / len(parts)
        if forms: o = [JOINF[m][f].get((t, c["new"], c["old"])) for f in JOINF[m]]; o = [x for x in o if x is not None]; s = (s + sum(o)) / (1 + len(o))
        R.append((t, a == ref, s))
    return R
def auc(R): p, q = np.array([s for _, y, s in R if y]), np.array([s for _, y, s in R if not y]); d = p[:, None] - q[None]; return ((d > 1e-9) + .5 * (abs(d) <= 1e-9)).mean() if len(p) and len(q) else np.nan
def boot(A, B, n=300):
    T = sorted({r[0] for r in A}); by = {t: [i for i, r in enumerate(A) if r[0] == t] for t in T}; rng = np.random.RandomState(0); d = []
    for _ in range(n): idx = [i for t in rng.choice(T, len(T)) for i in by[t]]; d.append(auc([B[i] for i in idx]) - auc([A[i] for i in idx]))
    return np.nanstd(d)
for forms in (False, True):
    base = {m: data(m, None, forms) for m in MODES}; base["both short"] = base["short2"] + base["orig"]; print("mean of six forms:" if forms else "own form alone:"); print(f"   {'now':22}", " | ".join(f"{m} {auc(base[m]):.3f}" for m in base))
    for a in ARGM:
        n, parts = a.split("=") if "=" in a else (a, a); X = {m: data(m, parts.split("+"), forms) for m in MODES}; X["both short"] = X["short2"] + X["orig"]
        print(f"   {n:22}", " | ".join(f"{m} {auc(X[m]):.3f} ({auc(X[m]) - auc(base[m]):+.3f} +- {boot(base[m], X[m]):.3f})" for m in base), flush=True)
