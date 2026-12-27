"""E458, scored by the rule in EXPERIMENTS.md (12-27): one logistic regression on the log-odds of J, M (six groups), T, D (mean of the quick judges after two advocates, E453, and after neutral descriptions, E459) and H (slower judges after two advocates, E456); same settings as R3 of E445 (C = 0.3, right changes weighted 0.31), always scored on tasks it was not fitted on (5 parts, 20 shuffles), threshold 3 : 1.
Passed: mean value at least 0.5 above the present rule and mean right >= 2 x mean wrong. Only then the test changes are written (changes458.json, {task: [old, new]}), without showing them.
Usage: eval458.py [D_FILE H_FILE] (default e453/d453.json,e459/s459.json e456/h456.json). Generative AI usage: written with help from Claude."""
import io, contextlib, json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); args = sys.argv[1:] or [f"{O}/e453/d453.json,{O}/e459/s459.json", f"{O}/e456/h456.json"]; sys.path.insert(0, f"{O}/night"); buf = io.StringIO()
with contextlib.redirect_stdout(buf): import eval445 as E
mean = lambda v: sum(x for x in v if x is not None) / sum(x is not None for x in v) if v and any(x is not None for x in v) else None
def read(files):
    out = {}
    for f in filter(os.path.exists, files.split(",")):
        for k, v in json.load(open(f)).items(): out.setdefault(tuple(k.split("|")[:2]) + ("|".join(k.split("|")[2:]),), []).extend(v)
    return {k: mean(v) for k, v in out.items()}
D, S = map(read, args); lo = E.lo; print("comparisons with D:", len(D), "| with H:", len(S))
NAMES = ("J", "M", "T", "D", "H")
def vec(m, k, c, use=NAMES):
    f = dict(E.F_new[m][k]); i = (m, k.split("|")[0], c["new"]); f["D"], f["H"] = D.get(i), S.get(i); return [lo(f[x] or 0) for x in use]
ROWS = [(m, k.split("|")[0], k, c, E.F_new[m][k], E.outcome(m, k.split("|")[0], c)) for m in ("orig", "short2") for k, c in E.NEW_[m].items() if (m, k.split("|")[0]) in E.TASKS and E.F_new[m][k]["J"] is not None and E.F_new[m][k]["M"] is not None]
def fit(tasks, use):
    A = [(vec(m, k, c, use), o == "right") for m, t, k, c, f, o in ROWS if (m, t) in tasks and o != "neither"]; y = np.array([b for a, b in A]); return E.LogisticRegression(C=0.3, max_iter=1000).fit([a for a, b in A], y, sample_weight=np.where(y, 0.31, 1.0))
def best(rows, model, use):
    out = {}
    for m, t, k, c, f, o in rows:
        s = float(model.decision_function([vec(m, k, c, use)])[0])
        if s >= math.log(3) - 1e-9 and s > out.get((m, t), (-99,))[0]: out[m, t] = (s, o, c)
    return out
R0 = E.value(E.tally("R0", math.log(3), set(E.TASKS))); print(f"present rule: value {R0:+.2f}"); keep = {}
for use in (NAMES, ("J", "M", "T"), ("J", "M", "T", "D"), ("J", "M", "T", "H")):  # only the first one counts, the others show what D and H add
    v, a, b = [], [], []
    for s in range(20):
        parts = dict(zip(E.TASKS, np.random.RandomState(s).permutation(len(E.TASKS)) % 5)); r = w = 0
        for p in range(5):
            got = best([x for x in ROWS if parts[x[0], x[1]] == p], fit({x for x, q in parts.items() if q != p}, use), use); r += sum(o == "right" for _, o, _ in got.values()); w += sum(o == "wrong" for _, o, _ in got.values())
        v.append(0.31 * r - w); a.append(r); b.append(w)
    keep[use] = (np.mean(v), np.mean(a), np.mean(b)); print(f"{' '.join(use):10} left-out tasks: right {np.mean(a):.1f}, wrong {np.mean(b):.1f}, value {np.mean(v):+.2f} (sd {np.std(v):.2f})")
v, a, b = keep[NAMES]; ok = v >= R0 + 0.5 and a >= 2 * b; full = fit(set(E.TASKS), NAMES); print("weights", dict(zip(NAMES, np.round(full.coef_[0], 2).tolist())), "intercept", round(float(full.intercept_[0]), 2)); print("->", "PASSED" if ok else "failed")
if ok:
    rows = [("test", k.split("|")[0], k, c, E.F_new["test"][k], None) for k, c in E.NEW_["test"].items() if E.F_new["test"][k]["J"] is not None and E.F_new["test"][k]["M"] is not None]; now = E.changes(E.OLD, E.F_old, "test", "R0", math.log(3)); new = best(rows, full, NAMES); out = {}
    for t in {t for _, t in new} | set(now):
        base = json.loads((now[t][1] if t in now else new["test", t][2])["old"]); x = json.loads(now[t][1]["new"]) if t in now else base; y = json.loads(new["test", t][2]["new"]) if ("test", t) in new else base
        if E.V.K(x) != E.V.K(y): out[t] = [x, y]
    json.dump(out, open(f"{H}/changes458.json", "w")); print("test answers that would change:", len(out))
