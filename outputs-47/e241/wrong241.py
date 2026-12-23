"""The labelled tasks that the V88 vote gets wrong although the right result is an option: description, calls, chosen and right results with their probabilities. Usage: wrong241.py. Written with Claude."""
from eval241 import *
import re
def short(x, n=160): s = json.dumps(x, ensure_ascii=False); return s if len(s) <= n else s[:n] + "…"
if __name__ == "__main__":
    models = ("7b", "q3", "q35"); R = {}
    LT = average([average([LET[m][p] for m in models]) for p in P88])
    for s in C.OPT:
        for t, q in C.OPT[s].items():
            keys = [V.K(o) for o in q["options"]]; b = list(base(s, t).values()); L_ = RAWS["7b"][s].get(t, []); d = shares(L_, max(len(L_), 1)); l = LT.get((s, t), {}); top = max(l.values(), default=0)
            R[s, t] = keys, np.array([[x.get(k, 0) ** 0.5 for x in b] + [d.get(k, 0) ** 0.5, max(l.get(k, -99) - top, -5.0)] for k in keys]), keys.index(C.RIGHT[s][t]) if C.RIGHT[s][t] in keys else None
    lab = {k: (X, y) for k, (_, X, y) in R.items() if k[0] != "known" and y is not None}; n = 0
    for t in sorted({t for _, t in lab}, key=lambda t: int(t[5:])):
        v, _ = fit2([d for k, d in lab.items() if k[1] != t], [1.0] * 5 + [0.05])
        for s in SETS:
            if (s, t) in lab:
                X, y = lab[s, t]; z = X @ v; p = np.exp(z - z.max()); p /= p.sum(); i = int(np.argmax(z))
                if i != y:
                    n += 1; q = C.OPT[s][t]; row = Q3.ROWS[s][t] if hasattr(Q3, "ROWS") else None; print(f"\n[{n}] {s} {t} chosen p={p[i]:.2f} right p={p[y]:.2f} | columns 7B,Q3,Q3first,Q35,plain,letters: chosen {X[i].round(2).tolist()} right {X[y].round(2).tolist()}")
                    print("  ", re.sub(r"\s+", " ", row["prompt"])[:420]); print("   calls:", short([row["entry_point"] + str(x) for x in row["inputs"]][:3], 260)); print("   chosen:", short(q["options"][i][:3] if isinstance(q["options"][i], list) else q["options"][i])); print("   right: ", short(q["options"][y][:3] if isinstance(q["options"][y], list) else q["options"][y]))
