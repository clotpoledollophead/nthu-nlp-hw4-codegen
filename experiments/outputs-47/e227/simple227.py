"""E227: is the program behind the right result usually the simpler one? General features of the programs (never of the description) added to the learned vote of learn222.py: size of the smallest and
of the median program of each result, number of conditions, loops and imports, unused parameters. Scored like E222 (one task left out at a time, L2 = 1.0). Written with Claude."""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import ast, sys
from pathlib import Path
sys.path.insert(0, "../e222"); from learn222 import *
H = Path(__file__).resolve().parent; G = {}
def shape(code):
    try: T = ast.parse(code)
    except SyntaxError: return None
    N = list(ast.walk(T)); f = [n for n in N if isinstance(n, ast.FunctionDef)]; body = [n for n in N if not isinstance(n, (ast.expr_context, ast.operator, ast.boolop, ast.unaryop, ast.cmpop, ast.Load, ast.Store))]
    doc = sum(isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str) for n in N); used = {n.id for n in N if isinstance(n, ast.Name)}; args = [a.arg for x in f[-1:] for a in x.args.args]
    return dict(nodes=len(body) - 2 * doc, conds=sum(isinstance(n, (ast.If, ast.IfExp, ast.comprehension)) and (not isinstance(n, ast.comprehension) or bool(n.ifs)) for n in N), loops=sum(isinstance(n, (ast.For, ast.While)) for n in N),
                imports=sum(isinstance(n, (ast.Import, ast.ImportFrom)) for n in N), unused=sum(a not in used for a in args), typecheck=sum(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "isinstance" for n in N))
for s, t, c, k in json.load(open(H / "all227.json")):
    x = shape(c)
    if x: G.setdefault((s, t), {}).setdefault(k, []).append(x)
def feats(which, t, keys):
    d = G.get((which, t), {}); F = {k: {n: (min if n == "nodes" else np.median)([x[n] for x in d[k]]) for n in d[k][0]} | {"mid": np.median([x["nodes"] for x in d[k]])} if k in d else None for k in keys}; ok = [f for f in F.values() if f]
    lo = {n: min(f[n] for f in ok) for n in ok[0]} if ok else {}
    return {k: {"smallest": np.log(f["nodes"] / lo["nodes"]), "median": np.log(f["mid"] / lo["mid"]), **{n: min(f[n] - lo[n], 3) for n in ("conds", "loops", "imports", "unused", "typecheck")}} if f else {} for k, f in F.items()}
NAMES = ["smallest", "median", "conds", "loops", "imports", "unused", "typecheck"]
def table3(which, use):
    T = {}
    for t, (keys, X) in table(which, [], False).items(): F = feats(which, t, keys); T[t] = keys, np.hstack([X, np.array([[F[k].get(u, 0.0) for u in use] for k in keys]).reshape(len(keys), len(use))])
    return T
if __name__ == "__main__":
    base = {w: {t for t in E.M[w] if V.K(V.answer(E.M[w][t])) == E.R[w][t]} for w in SETS}
    for w in SETS:  # plain facts first: how often is the right result's smallest program the smallest of all?
        T = table3(w, ["smallest", "median"]); D = [t for t in T if len(T[t][0]) > 1 and E.R[w][t] in T[t][0]]; first = sum(T[t][1][T[t][0].index(E.R[w][t]), 4] == 0 for t in D); med = sum(T[t][1][T[t][0].index(E.R[w][t]), 5] == 0 for t in D)
        wrong = [t for t in D if t not in base[w]]; print(f"{w}: {len(D)} disputed tasks with a right result; right one has the smallest program {first}, smallest median {med}; by chance {sum(1 / len(T[t][0]) for t in D):.0f}; on the {len(wrong)} the vote gets wrong: {sum(T[t][1][T[t][0].index(E.R[w][t]), 4] == 0 for t in wrong)}, {sum(T[t][1][T[t][0].index(E.R[w][t]), 5] == 0 for t in wrong)}")
    from multiprocessing import get_context
    def job(use):
        tabs = {w: table3(w, use) for w in SETS}; r = cv(tabs, 1.0); data = [(tabs[w][t][1], tabs[w][t][0].index(E.R[w][t])) for w in SETS for t in tabs[w] if E.R[w][t] in tabs[w][t][0] and len(tabs[w][t][0]) > 1]; w = fit(data, 1.0)
        return use, {s: (len(r[s]), sorted((t[5:] for t in r[s] - base[s]), key=int), sorted((t[5:] for t in base[s] - r[s]), key=int)) for s in SETS}, w[4:].round(2).tolist()
    J = [[]] + [[n] for n in NAMES] + [["smallest", "median"], ["median", "conds"], ["median", "typecheck"], NAMES]
    with get_context("fork").Pool(8) as p:
        for use, s, w in p.imap(job, J): print(f"{'+'.join(use) if len(use) < 7 else 'all' or 'votes only':22s} " + " | ".join(f"{x} {s[x][0]} (+{' '.join(s[x][1]) or '-'} -{' '.join(s[x][2]) or '-'})" for x in SETS), "| both", sum(s[x][0] for x in SETS), "| weights", w)
