"""E405, rules 1 and 2: does the share of identical programs (D, S, K from dup405.py) add anything to the comparison with four calls (J4) and the share of programs (P)? Practice set (filtered, without the five doubtful labels) and labelled short descriptions (without the rule tasks); bootstrap over tasks. "random" is a control: 20 random signals with the spread of D.
Then the present decision rule (J4, P and the slower look T all favour the other result, weighted odds 3:1) with one more kind of evidence. Usage: DROP=... eval405.py. Written with Claude."""
import os, sys, json, math; H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); __file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\":")[0], "count396", "exec"), globals())
import numpy as np
mean9 = lambda v: sum(v) / len(v); DROP9 = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}; KEPT9 = set(json.load(open(f"{O7}/e308/kept308_form.json"))); R9, n9 = {}, 0
load9 = lambda f: {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f)).items()}
for m in ("short2", "orig"):
    C4, CT, DU = load9(f"{O7}/v89nb/cache/comp_{m}_c4.json"), load9(f"{O7}/v89nb/cache/comp_{m}_dy.json"), load9(f"{H7}/dup_{m}.json"); R9[m] = {}
    for t, k, y, J, P, T, tot in rows(m):
        i = (t, D[m][k]["new"], D[m][k]["old"]); c = C4.get(i); j4 = signal(c, "J") if c else None; d = DU.get(i); th = [x for C in (C4, CT) for v in C.get(i, {}).get("think", {}).values() for x in v][:8]
        if j4 is None or d is None: n9 += 1; continue
        R9[m].setdefault(t, []).append({"y": y, "J": j4, "P": P, "T": mean9(th) if th else None, **{x: d[x] for x in "DSK"}, "counts": (d["n_new"], d["top_new"], d["n_old"], d["top_old"])})
print("comparisons left out:", n9); tasks9 = [("short2", t) for t in R9["short2"] if t in KEPT9 and t not in DROP9] + [("orig", t) for t in R9["orig"] if t not in BE]
Z = [(m, t, r) for m, t in tasks9 for r in R9[m][t] if r["y"] != "neither"]; y9 = np.array([r["y"] == "right" for _, _, r in Z]); w9 = np.array([m == "orig" for m, _, _ in Z]); rng = np.random.default_rng(405)
col = lambda x: np.array([0 if r[x] is None else lo(r[x]) for _, _, r in Z]); J_, P_ = col("J"), col("P"); base = SAME * J_ + P_; sig = {x: col(x) for x in "DSK"}
def fast(y, s): p, q = s[y], s[~y]; d = p[:, None] - q[None]; return ((d > 1e-9) + .5 * (abs(d) <= 1e-9)).mean()
def both(s): return fast(y9, s), fast(y9[~w9], s[~w9]), fast(y9[w9], s[w9])
ts = sorted({(m, t) for m, t, _ in Z}); ix = {u: [j for j, (m, t, _) in enumerate(Z) if (m, t) == u] for u in ts}; f = lambda v: " ".join(f"{x:.3f}" for x in v)
print(f"{y9.sum()} right, {(~y9).sum()} wrong; separation: both sets, practice, labelled"); print("J4 alone", f(both(J_)), "| P alone", f(both(P_)), "| J4 + P", f(both(base)))
for x in "DSK":
    new = base + SAME * sig[x]; a, b = both(base), both(new); B = []
    for _ in range(500):
        j = np.concatenate([ix[ts[h]] for h in rng.integers(0, len(ts), len(ts))])
        if y9[j].any() and not y9[j].all(): B.append(fast(y9[j], new[j]) - fast(y9[j], base[j]))
    se = np.std(B); ok = b[0] - a[0] >= .015 and b[0] - a[0] > se and min(b[1] - a[1], b[2] - a[2]) >= -.01; print(f"{x}: alone {f(both(sig[x]))} | J4 + P + {x} {f(b)} | gain {b[0] - a[0]:+.3f} +- {se:.3f} | rule 1 {'passed' if ok else 'not passed'}")
c = [both(base + SAME * rng.permutation(sig["D"]))[0] - both(base)[0] for _ in range(20)]; print(f"control, 20 shuffled signals: gain {np.mean(c):+.3f}, best {max(c):+.3f}")
def choose9(m, t, x):
    best = None
    for r in R9[m][t]:
        if r["J"] <= 0 or r["P"] <= 0 or r["T"] is None or r["T"] <= 0: continue
        ks = [("P", 1), ("J", SAME), ("T", SAME)] + ([(x, SAME)] if x and r[x] is not None else []); s = sum(w * lo(r[k]) for k, w in ks) * len(ks) / sum(w for _, w in ks)
        if s >= math.log(3) and (best is None or s > best[0]): best = (s, r)
    return best and best[1]
val = lambda r: 0 if r is None or r["y"] == "neither" else 1 if r["y"] == "right" else -1
for x in ("", "D", "S", "K"): v = {u: val(choose9(*u, x)) for u in tasks9}; print(f"rule with {x or 'nothing more':12} score {sum(.31 if q > 0 else -1 if q < 0 else 0 for q in v.values()):+.2f} | right", " ".join(u[1][5:] + ("o" if u[0] == "orig" else "") for u in v if v[u] > 0), "| wrong", " ".join(u[1][5:] + ("o" if u[0] == "orig" else "") for u in v if v[u] < 0) or "-")
print("right results with their counts (programs with it, largest identical group, the same for the present answer):"); print("; ".join(f"{t[5:]}{'o' if m == 'orig' else ''} J{r['J']:+.1f} P{r['P']:+.1f} D{r['D']:+.2f} {r['counts']}" for m, t, r in Z if r["y"] == "right"))
