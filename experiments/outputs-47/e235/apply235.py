"""Applies a learned vote of stack235.py to all 600 test tasks: weights fitted on every labelled train/dev task (both wordings), square roots of the shares, L2 = 1.0, no hand-set weight and no rule.
Test columns: the current pool (c7 q3 q3first q35), raw_test_*.jsonl (plain completions), V37's saved samples (seed) or test_NAME.jsonl. Usage: apply235.py OUT.csv COLUMN+COLUMN+... Written with Claude."""
import csv, sys
from stack235 import *
sys.path.insert(0, "../v87nb"); import compare_base87_lib as L
TROWS = {r["task_id"]: r for r in map(json.loads, open("../../data/test.jsonl"))}
def results(c):
    """{task: list of results} of one column for the test tasks."""
    if c in ("c7", "q3", "q3first", "q35"): return {t: V.TEST[t][c] for t in TROWS}
    if c == "seed": return saved_test()
    d, f = ("../e233", f"raw_test_{c[3:]}") if c.startswith("raw") else (".", f"test_{c}"); store = Path(d) / f"outs_{f}.json"
    if not store.exists():
        import re
        D = [(r["id"].split("|")[-1], r["texts"]) for r in map(json.loads, open(Path(d) / f"{f}.jsonl"))]; cut = (lambda t, x: re.split(r"\n(?:# (?:Task|Function|Call):|```)", x)[0].strip("\n")) if c.startswith("raw") else (lambda t, x: g["clean_code"](x, E.ROW[t]))
        D = [(t, [cut(t, x) for x in X]) for t, X in D]; jobs = sorted({(t, x) for t, X in D for x in X if x}); outs = dict(zip(jobs, g["sandbox_pool"].map(lambda j: g["collect_outputs"](E.ROW[j[0]], j[1]), jobs))); json.dump({t: [outs.get((t, x), []) for x in X] for t, X in D}, open(store, "w"))
    return small(json.load(open(store)))
def fitted(cols):
    COLS = {c: column(c) for c in cols}; X = {x for c in cols for x in COLS[c] if x[0] in SETS and x[1] in POOL[x[0]]}; data = []
    for x in sorted(X):
        keys = sorted({k for c in cols for k in COLS[c].get(x, {})}); r = RIGHT[x[0]][x[1]]
        if r in keys and len(keys) > 1: data.append((np.array([[COLS[c].get(x, {}).get(k, 0.0) for c in cols] for k in keys]) ** 0.5, keys.index(r)))
    return fit(data, 1.0), len(data)
if __name__ == "__main__":
    out, cols = sys.argv[1], sys.argv[2].split("+"); w, n = fitted(cols); D = {c: results(c) for c in cols}; print("weights from", n, "labelled tasks:", dict(zip(cols, w.round(2).tolist())), "| test tasks per column", {c: len(D[c]) for c in cols})
    old = L.read("../submission-v87.csv"); v80 = L.read("../submission-v80.csv"); ans, change, empty = dict(old), [], []
    for t in old:
        S, first = [], {}
        for c in cols:
            X = D[c].get(t, []); S.append(shares(X, max(len(X), 1) if c in ("c7", "seed") or c not in ("q3", "q3first", "q35") else 4)); [first.setdefault(V.K(o), o) for o in X if o and not V.none(o)]
        keys = sorted({k for d_ in S for k in d_})
        if not keys: empty.append(t); continue
        z = np.array([[d_.get(k, 0.0) for d_ in S] for k in keys]) ** 0.5 @ w; p = np.exp(z - z.max()); p /= p.sum(); i = int(np.argmax(z)); ko = V.K(old[t])
        if keys[i] != ko: ans[t] = first[keys[i]]; change.append((float(p[i]), float(p[keys.index(ko)]) if ko in keys else 0.0, t))
    rows_ = list(csv.DictReader(open("../submission-v87.csv")))
    with open(out, "w", newline="") as f: x = csv.DictWriter(f, ["task_id", "outputs"], lineterminator="\n"); x.writeheader(); x.writerows({"task_id": r["task_id"], "outputs": json.dumps(ans[r["task_id"]], ensure_ascii=False)} if ans[r["task_id"]] is not old[r["task_id"]] else r for r in rows_)
    kn = set(E.KNOWN); v85 = {t: V.K(V.V85[t]) for t in kn}; print(len(change), "answers differ from V87 (task, probability new / old):", " ".join(f"{t[5:]}({p:.2f}/{q:.2f})" for p, q, t in sorted(change, reverse=True))); print("like V85 on the 24 affected tasks:", sum(V.K(ans[t]) == v85[t] for t in kn), f"(V87: {sum(V.K(old[t]) == v85[t] for t in kn)})", "| changes outside of them:", sum(t not in kn for *_, t in change), "| no result:", empty)
