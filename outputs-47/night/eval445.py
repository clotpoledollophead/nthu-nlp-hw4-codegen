"""E445: the four rules for the short descriptions, fixed before the outputs (EXPERIMENTS.md, 12-26 17:37 and 17:5x). M = mean of six equal groups (old six forms; Coder-7B similar, other, names; Qwen3.5-9B; Qwen3-8B; e448/groups448.json), L3 = night/eval441.py.
R0 version 101's rule; R1 = P -> M; R2 = R1 + L3 (weight 0.54, no veto); R3 = logistic regression on the log-odds of J, M, L3, T (L2, C = 0.3, right changes weighted 0.31).   Value = 0.31 x right - wrong (labelled tasks without the rule tasks + practice set). R3 is always scored on tasks it was not fitted on (5 parts, 20 shuffles).
Main file: value at least R0 + 1 and right >= 2 x wrong. Second file: threshold 1 : 1, value >= 0 and right >= 2. Comparisons: the second round of E448 (tag _m448) if it is there, otherwise version 101's.
Usage: eval445.py. Writes changes445_main.json / changes445_second.json if a rule passes. Generative AI usage: written with help from Claude."""
import json, math, os, sys
import numpy as np
class LogisticRegression:
    """L2 logistic regression with a free intercept: minimum of |w|^2 / 2 + C * (weighted sum of the log losses), by Newton steps."""
    def __init__(self, C, max_iter): self.C, self.n = C, max_iter
    def fit(self, X, y, sample_weight):
        X, y, u = np.c_[np.array(X, float), np.ones(len(X))], np.array(y, float), np.array(sample_weight, float); w, P = np.zeros(X.shape[1]), np.diag([1.0] * (X.shape[1] - 1) + [0.0])
        for _ in range(self.n):
            q = 1 / (1 + np.exp(-X @ w)); g = P @ w + self.C * X.T @ (u * (q - y)); step = np.linalg.solve(P + self.C * (X.T * (u * q * (1 - q))) @ X + 1e-9 * np.eye(len(w)), g); w -= step
            if abs(step).max() < 1e-9: break
        self.coef_, self.intercept_ = w[None, :-1], w[-1:]; return self
    def decision_function(self, X): return np.array(X, float) @ self.coef_[0] + self.intercept_[0]
H2_ = os.path.dirname(os.path.abspath(__file__)); O2_ = os.path.dirname(H2_); sys.path.insert(0, H2_); from eval441 import BE, KEEP1, L, L3, SAME, V, key_, lo, signal
has = lambda f: os.path.exists(f"{O2_}/{f}"); CACHE = "v89nb/cache/comp_"; NEWC = all(has(f"{CACHE}{m}_m448.json") for m in ("test", "orig", "short2")); GR = json.load(open(f"{O2_}/e448/groups448.json")) if has("e448/groups448.json") else None
print("comparisons:", "second round (E448)" if NEWC else "version 101 (no second round)", "| groups:", "all" if GR else "MISSING: M = the old six forms")
load = lambda tags: {m: {k: c for k, c in json.load(open(f"{O2_}/{CACHE}{m}{t}.json")).items() if (m != "short2" or k.split("|")[0] in KEEP1) and (m != "test" or c["own"])} for m, t in tags}
OLD = load((("test", "_v101"), ("orig", "_v101"), ("short2", "_ek"))); NEW_ = load((("test", "_m448"), ("orig", "_m448"), ("short2", "_m448"))) if NEWC else OLD
LOOKS = {}  # slower looks of E396 (_ek) and E449 (_l449) for comparisons that the second round did not ask
for tag in ("_l449", "_ek"):
    for m in ("test", "orig", "short2"):
        for k, c in (json.load(open(f"{O2_}/{CACHE}{m}{tag}.json")) if has(f"{CACHE}{m}{tag}.json") else {}).items():
            if (v := signal(c, "T")) is not None: LOOKS[m, k.split("|")[0], c["new"]] = v
def features(m, k, c):
    t = k.split("|")[0]; g = [x.get(c["new"], 0) - x.get(c["old"], 0) for x in GR.get(f"{m}|{t}", [])] if GR else []; p = signal(c, "P"); M = None if p is None else (p + sum(g)) / (1 + len(g)); return {"J": signal(c, "J"), "P": p, "M": M, "L": L3(m, k, c), "T": signal(c, "T") if signal(c, "T") is not None else LOOKS.get((m, t, c["new"]))}
F_old, F_new = ({m: {k: features(m, k, c) for k, c in D.items()} for m, D in X.items()} for X in (OLD, NEW_))
def score(f, rule, fit=None):
    """Log-odds for the other result, None if the rule forbids the change."""
    if rule == "R3": return float(fit.decision_function([vec(f)])[0]) if f["J"] is not None and f["M"] is not None else None
    p = f["P" if rule == "R0" else "M"]
    if any(x is None or x <= 0 for x in (f["J"], p, f["T"])): return None
    same = [lo(f["J"]), lo(f["T"])] + ([lo(f["L"])] if rule == "R2" and f["L"] is not None else []); n = 1 + len(same); return (lo(p) + SAME * sum(same)) * n / (1 + SAME * len(same))
vec = lambda f: [lo(f["J"]), lo(f["M"]), lo(f["L"] or 0), lo(f["T"] or 0)]
def changes(X, F, m, rule, lim, fit=None, tasks=None):
    best = {}
    for k, c in X[m].items():
        t = k.split("|")[0]
        if tasks is not None and (m, t) not in tasks: continue
        s = score(F[m][k], rule, fit)
        if s is not None and s >= lim - 1e-9 and s > best.get(t, (-99,))[0]: best[t] = (s, c)
    return best
TASKS = [("orig", t) for t in sorted(L["orig"]) if t not in BE] + [("short2", t) for t in sorted(KEEP1)]
def outcome(m, t, c): ref = V.K(L[m][t]["ref"]); return "right" if key_(c["new"]) == ref else "wrong" if key_(c["old"]) == ref else "neither"
def fitted(tasks):
    X, y = [], []
    for m in ("orig", "short2"):
        for k, c in NEW_[m].items():
            t = k.split("|")[0]; f = F_new[m][k]
            if (m, t) in tasks and f["J"] is not None and f["M"] is not None and (o := outcome(m, t, c)) != "neither": X.append(vec(f)); y.append(o == "right")
    return LogisticRegression(C=0.3, max_iter=1000).fit(X, y, sample_weight=np.where(y, 0.31, 1.0))
def tally(rule, lim, tasks, fit=None):
    X, F = (OLD, F_old) if rule == "R0" else (NEW_, F_new); r = {"right": [], "wrong": [], "neither": []}
    for m in ("orig", "short2"):
        for t, (s, c) in changes(X, F, m, rule, lim, fit, tasks).items(): r[outcome(m, t, c)].append(("" if m == "orig" else "p") + t[5:])
    return r
value = lambda r: 0.31 * len(r["right"]) - len(r["wrong"]); everything = set(TASKS); RESULT = {}
for name, lim in (("main 3:1", math.log(3)), ("second 1:1", 0.0)):
    print("=====", name); RESULT[name] = {}
    for rule in ("R0", "R1", "R2"): r = tally(rule, lim, everything); RESULT[name][rule] = (value(r), len(r["right"]), len(r["wrong"])); print(f"{rule}: right {len(r['right'])} ({' '.join(r['right'])}), wrong {len(r['wrong'])} ({' '.join(r['wrong'])}), neither {len(r['neither'])}, value {value(r):+.2f}")
    v, a, b = [], [], []
    for s in range(20):
        parts = np.random.RandomState(s).permutation(len(TASKS)) % 5; total = [0, 0]
        for p in range(5):
            fit = fitted({x for x, q in zip(TASKS, parts) if q != p}); r = tally("R3", lim, {x for x, q in zip(TASKS, parts) if q == p}, fit); total[0] += len(r["right"]); total[1] += len(r["wrong"])
        v.append(0.31 * total[0] - total[1]); a.append(total[0]); b.append(total[1])
    RESULT[name]["R3"] = (float(np.mean(v)), float(np.mean(a)), float(np.mean(b))); print(f"R3 (left-out tasks): right {np.mean(a):.1f}, wrong {np.mean(b):.1f}, value {np.mean(v):+.2f} (sd {np.std(v):.2f})")
full = fitted(everything); print("R3 weights J M L3 T:", np.round(full.coef_[0], 2), "intercept", round(float(full.intercept_[0]), 2)); R0 = RESULT["main 3:1"]["R0"][0]
def new_answers(rule, lim):
    A, B = changes(OLD, F_old, "test", "R0", math.log(3)), changes(NEW_, F_new, "test", rule, lim, full if rule == "R3" else None); out = {}
    for t in set(A) | set(B):
        a, b = json.loads(A[t][1]["new"]) if t in A else None, json.loads(B[t][1]["new"]) if t in B else None; base = json.loads((A.get(t) or B.get(t))[1]["old"])
        if V.K(a or base) != V.K(b or base): out[t] = b or base
    return out
for name, file, passed in (("main 3:1", "main", lambda x: x[0] >= R0 + 1 and x[1] >= 2 * x[2]), ("second 1:1", "second", lambda x: x[0] >= 0 and x[1] >= 2)):
    good = [r for r in ("R1", "R2", "R3") if passed(RESULT[name][r])]; n = {r: len(new_answers(r, math.log(3) if file == "main" else 0.0)) for r in ("R1", "R2", "R3")}; print(f"{name}: passed {good or 'none'} | number of short test answers that would differ from version 101: {n}")
    if good: best = max(good, key=lambda r: RESULT[name][r][0]); ch = new_answers(best, math.log(3) if file == "main" else 0.0); json.dump(ch, open(f"{H2_}/changes445_{file}.json", "w")); print(f"   best: {best}; read blind: {' '.join(sorted((t[5:] for t in ch), key=int))}")
