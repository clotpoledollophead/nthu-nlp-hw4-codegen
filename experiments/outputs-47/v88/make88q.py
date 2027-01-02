"""V88 from the quick signals: the learned vote of group231.py (weights fitted on all labelled train/dev tasks) applied to the 260 disputed test tasks; every other task keeps V87's answer. Uses only
the signals of the three models that also exist for the labelled tasks. Usage: make88q.py OUT.csv. Written with Claude."""
import csv, sys; sys.path.insert(0, "../e231"); sys.path.insert(0, "../v87nb"); from group231 import *
import compare_base87_lib as L
def signals_of(prefix):
    """The three groups, from the files of the labelled tasks (prefix "") or of the test tasks (prefix "test_")."""
    G = {"rev": [], "let": [], "many": []}; used = []
    for m in ("q35", "q3", "7b"):
        if (C.H / f"probe_{m}.jsonl").exists() and sum(1 for _ in open(C.H / f"probe_{m}.jsonl")) == 3657: S = raw(prefix + m); G["rev"].append(S["rev"]); G["let"] += [S[k] for k in S if k.startswith("let") and k != "let all"]; used.append(f"probe {m}")
        if (D / f"many_{m}.jsonl").exists() and sum(1 for _ in open(D / f"many_{m}.jsonl")) == 3696: G["many"] += list(many(prefix + m).values()); used.append(f"many {m}")
        if (R2 / f"rev_{m}.jsonl").exists() and sum(1 for _ in open(R2 / f"rev_{m}.jsonl")) == 2109: G["rev"] += list(many_rev(prefix + m).values()); used.append(f"rev {m}")
    print(prefix or "labelled", "signals:", ", ".join(used)); return [average(v) for v in G.values() if v]
if __name__ == "__main__":
    lab = signals_of(""); w, se, loss, ok, kn = test(lab); print("weights: votes", np.round(w[:4], 2).tolist(), "signals", np.round(w[4:], 2).tolist(), "| labelled", total(ok), "| affected solved by the labelled run", len(kn)); TQ = json.load(open(O / "e214/tb.jsonl.options.json"))
    C.OPT["test"] = TQ; new = signals_of("test_"); del C.OPT["test"]; old = L.read(O / "submission-v87.csv"); ans, change = dict(old), []
    for t, q in TQ.items():
        keys = [V.K(o) for o in q["options"]]; m = V.TEST[t]; b = [shares(m["c7"], max(len(m["c7"]), 1)), *(shares(m[n], 4) for n in ("q3", "q3first", "q35"))]; F = [[x.get(k, 0) for x in b] for k in keys]
        for sg in new: d = sg.get(("test", t), {}); top = max(d.values(), default=0); assert set(d) == set(keys), t; [f.append(max(d[k] - top, -5.0)) for f, k in zip(F, keys)]
        z = np.array(F) @ w; p = np.exp(z - z.max()); p /= p.sum(); i = int(np.argmax(z))
        if keys[i] != V.K(old[t]): ans[t] = q["options"][i]; change.append((float(p[i]), t))
    rows_ = list(csv.DictReader(open(O / "submission-v87.csv")))
    with open(sys.argv[1], "w", newline="") as f: x = csv.DictWriter(f, ["task_id", "outputs"], lineterminator="\n"); x.writeheader(); x.writerows({"task_id": r["task_id"], "outputs": json.dumps(ans[r["task_id"]], ensure_ascii=False)} if ans[r["task_id"]] is not old[r["task_id"]] else r for r in rows_)
    kn = set(E.KNOWN); v85 = {t: V.K(V.V85[t]) for t in kn}; print(len(change), "answers differ from V87 (surest first):", " ".join(f"{t[5:]}({p:.2f})" for p, t in sorted(change, reverse=True))); print("like V85 on the 24 affected tasks:", sum(V.K(ans[t]) == v85[t] for t in kn), "(V87: " + str(sum(V.K(old[t]) == v85[t] for t in kn)) + ")", "| changes outside of them:", sum(t not in kn for _, t in change))
