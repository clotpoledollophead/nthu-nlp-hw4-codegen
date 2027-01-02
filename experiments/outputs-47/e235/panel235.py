"""E235: older saved answers of other code models (labelled train/dev tasks, original descriptions) as the third model of the learned vote: 7B + Qwen3-8B + X instead of Qwen3.5-9B. Right answers and
log-loss with one task left out at a time, on the original wording only (no answers for the other wording are stored). Exploration on the CPU; a good X must be confirmed on the test-style
wording before it is used. Usage: panel235.py. Written with Claude."""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("OMP_NUM_THREADS", "1"); sys.path.insert(0, "../e222")
from learn222 import *
P = json.load(open("../v78/panel_lab.json")); M = E.M["orig"]; R = E.R["orig"]
def key(k):
    try: return V.K(json.loads(k))
    except Exception: return None
some = next(iter(P.values())); print("models:", {m: len(v) for m, v in some.items() if m != "right"}, "| example key", str(next(v for v in some.values() if v)[0])[:100])
ids = [t for t in M if t in P]; models = [m for m in some if m != "right"]; ok = sum(any(key(k) == R[t] for k in P[t]["right"]) for t in ids); print(len(ids), "tasks in both,", ok, "with the same right answer in both files")
def sh(L): c = Counter(x for x in map(key, L) if x and not V.none(json.loads(x))); return {k: v / max(len(L), 1) for k, v in c.items()}
ALLK = {}
def union(t):
    """Every result that any model returned: the same candidates for every combination, so that the losses can be compared."""
    if t not in ALLK: m = M[t]; ALLK[t] = sorted({k for L in (m['c7'], m['q3'], m['q3first'], m['q35']) for k in shares(L, 1)} | {k for x in P[t] if x != 'right' for k in sh(P[t][x])})
    return ALLK[t]
def T(kind):
    out = {}
    for t in ids:
        m = M[t]; S = [shares(m["c7"], max(len(m["c7"]), 1)), shares(m["q3"], 4), shares(m["q3first"], 4)]
        for x in kind: S.append(shares(m["q35"], 4) if x == "q35" else sh(P[t].get(x, [])))
        keys = union(t)
        if keys: out[t] = keys, np.array([[s.get(k, 0.0) for s in S] for k in keys])
    return out
def run(kind, l2=1.0):
    A = T(kind); data = {t: (X, k.index(R[t])) for t, (k, X) in A.items() if R[t] in k and len(k) > 1}; right, loss = set(), {}
    for t in A:
        w = fit([d for u, d in data.items() if u != t], l2); k, X = A[t]; z = X @ w
        if k[int(np.argmax(z))] == R[t]: right.add(t)
        if t in data: y = data[t][1]; loss[t] = float(np.log(np.exp(z - z.max()).sum()) - z[y] + z.max())
    return right, loss, fit(list(data.values()), l2)
b = run([]); q = run(["q35"]); print(f"7B + Qwen3-8B: right {len(b[0])}, loss {np.mean(list(b[1].values())):.3f} | + Qwen3.5-9B: right {len(q[0])}, weights {q[2].round(1).tolist()}")
def compare(name, r, ref): c = [t for t in r[1] if t in ref[1]]; x = [r[1][t] - ref[1][t] for t in c]; d = lambda a, e: " ".join(sorted((t[5:] for t in a - e), key=int)) or "-"; print(f"  {name:28s} right {len(r[0])} (+{d(r[0], ref[0])} -{d(ref[0], r[0])}) | loss difference {np.mean(x):+.3f} +- {np.std(x) / len(x) ** .5:.3f} on {len(c)} | weights {r[2].round(1).tolist()}")
alone = {m: sum(max(s, key=s.get) == R[t] if (s := sh(P[t].get(m, []))) else False for t in ids) for m in models}; print("alone:", alone, "| 7B", sum(max(s, key=s.get) == R[t] if (s := shares(M[t]["c7"], 40)) else False for t in ids))
print("against 7B + Qwen3-8B:"); compare("+ q35", q, b)
for m in models: compare("+ " + m, run([m]), b)
print("against 7B + Qwen3-8B + Qwen3.5-9B (4 models, only to see what each one knows):")
for m in models: compare("+ q35 + " + m, run(["q35", m]), q)
