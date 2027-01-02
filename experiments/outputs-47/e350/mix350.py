"""E350, uses (a) and (a'): both judge texts averaged on the practice set for exact descriptions: _xfa = mean in the quick comparison only (slower look: old text), _xfm = mean in the quick comparison and both slower looks together. Written with Claude."""
import json, os, sys
C = os.path.dirname(os.path.abspath(__file__)) + "/../v89nb/cache/comp_%s%s.json"; m, a, b, fa, fm = (sys.argv[1:] or ["exact2", "_xe", "_xf", "_xfa", "_xfm"]); avg = lambda x, y: y if x is None else x if y is None else (x + y) / 2
g, f = json.load(open(C % (m, a))), json.load(open(C % (m, b))); by = {(k.split("|")[0], c["new"], c["old"]): c for k, c in f.items()}; A, M, miss = {}, {}, 0
for k, c in g.items():
    x = by.get((k.split("|")[0], c["new"], c["old"])); miss += x is None
    if x is None or c["own"]: A[k] = M[k] = c; continue
    d = {**c, "with": avg(c["with"], x["with"]), "without": avg(c["without"], x["without"])}; A[k] = d; M[k] = {**d, "think": {n: c["think"].get(n, []) + x["think"].get(n, []) for n in {**c["think"], **x["think"]}}}
json.dump(A, open(C % (m, fa), "w")); json.dump(M, open(C % (m, fm), "w")); print(m, len(g), "comparisons,", miss, "without a partner")
