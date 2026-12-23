"""V88 candidate from E235: the learned vote 7B + Qwen3-8B + another code model X (weights fitted on all labelled train/dev tasks in both wordings), applied to all 600 test tasks. No hand-set
weights and no rules. Usage: make88s.py OUT.csv [NAME] [c7,q3,x]. Written with Claude."""
import csv, sys; sys.path.insert(0, "../e235"); sys.path.insert(0, "../v87nb"); from eval235 import *; O = H.parent
import compare_base87_lib as L
def test_table(use, new, tasks):
    T = {}
    for t in tasks:
        m = V.TEST[t]; x = new.get(t, []); C = {"c7": [shares(m["c7"], max(len(m["c7"]), 1))], "q3": [shares(m["q3"], 4), shares(m["q3first"], 4)], "q35": [shares(m["q35"], 4)], "x": [shares(x, max(len(x), 1))]}; first = {}
        for L_ in (m["c7"], m["q3"], m["q3first"], m["q35"], x):
            for o in L_:
                if o and not V.none(o): first.setdefault(V.K(o), o)
        keys = sorted({k for n in use for d in C[n] for k in d}); T[t] = keys, np.array([[d.get(k, 0.0) for n in use for d in C[n]] for k in keys]) if keys else None, first
    return T
if __name__ == "__main__":
    out, name = sys.argv[1], (sys.argv[2:] or ["seed"])[0]; use = (sys.argv[3] if len(sys.argv) > 3 else "c7,q3,x").split(","); NEW = outputs(name); w = run(use, NEW)[2]; test_new = outputs(name, "test")["test"] if (H / f"test_{name}.jsonl").exists() else saved_test(); print("weights", dict(zip([c for n in use for c in ((n, n + "first") if n == "q3" else (n,))], w.round(2).tolist())), "| test tasks with answers of", name, len(test_new))
    old = L.read(O / "submission-v87.csv"); T = test_table(use, test_new, list(old)); ans, change = dict(old), []
    for t, (keys, X, first) in T.items():
        if not keys: continue
        z = X @ w; p = np.exp(z - z.max()); p /= p.sum(); i = int(np.argmax(z)); ko = V.K(old[t])
        if keys[i] != ko: ans[t] = first[keys[i]]; change.append((float(p[i]), float(p[keys.index(ko)]) if ko in keys else 0.0, t))
    rows_ = list(csv.DictReader(open(O / "submission-v87.csv")))
    with open(out, "w", newline="") as f: x = csv.DictWriter(f, ["task_id", "outputs"], lineterminator="\n"); x.writeheader(); x.writerows({"task_id": r["task_id"], "outputs": json.dumps(ans[r["task_id"]], ensure_ascii=False)} if ans[r["task_id"]] is not old[r["task_id"]] else r for r in rows_)
    kn = set(E.KNOWN); v85 = {t: V.K(V.V85[t]) for t in kn}; print(len(change), "answers differ from V87 (task, probability new / old):", " ".join(f"{t[5:]}({p:.2f}/{q:.2f})" for p, q, t in sorted(change, reverse=True))); print("like V85 on the 24 affected tasks:", sum(V.K(ans[t]) == v85[t] for t in kn), f"(V87: {sum(V.K(old[t]) == v85[t] for t in kn)})", "| changes outside of them:", sum(t not in kn for *_, t in change))
