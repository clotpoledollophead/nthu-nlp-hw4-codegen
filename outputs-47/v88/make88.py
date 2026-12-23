"""V88: the learned vote "votes + plain completions of the 7B + option letters after solved picks" (E238), applied to the 260 test tasks whose programs disagree; every other task keeps V87's answer.
  votes: shares of the 7B, Qwen3-8B before and after self-repair, Qwen3.5-9B (square roots, L2 = 1.0); plain: share of the 7B's 40 plain completions (square root, L2 = 1.0);
  letters: log-probability of the option letter, mean over the three models and the three prompts W, M and MS (4 similar, 31 and 31 + 4 similar solved picks), below the best option, at least -5 (L2 = 0.05).
The weights are fitted on all labelled train/dev tasks in both wordings. The same steps for every task. Usage: make88.py OUT.csv. Written with Claude."""
import csv, sys; OUT = sys.argv[1]; sys.path.insert(0, "../e233"); sys.path.insert(0, "../e235"); sys.path.insert(0, "../v87nb")
from simple238 import *
import apply235 as A5, compare_base87_lib as L
P88 = ("let_W", "many_M", "many_MS")
def letters(paths, prefix):
    """{(test, task): {result: log of the mean probability over the orders}} for one prompt from the files of one model."""
    S = {}
    for p in paths:
        for r in map(json.loads, open(p)):
            f = r["id"].split("|")
            if f"{f[0]}_{f[1]}" != prefix: continue
            t, q = f[3], TQ[f[3]]; o = r["order"] if "order" in r else q["orders"][int(f[4])]; ok = {c: v for c, v in r["p"].items() if "ABCDEF".index(c) < len(o)}; tot = sum(ok.values()) or 1; d = S.setdefault(("test", t), Counter()); d["n"] += 1
            for c, v in ok.items(): d[V.K(q["options"][o["ABCDEF".index(c)]])] += v / tot
    return {x: {k: float(np.log(max(v / d["n"], 1e-3))) for k, v in d.items() if k != "n"} for x, d in S.items()}
if __name__ == "__main__":
    M, RW = raws_of(); assert M[0] == "7b"; G, P = parts(); w, se, loss, ok, kn = cv6(RW[:1], [], [average([G[k] for k in P88])]); T = total(ok); print("labelled, one task left out:", T, "both", sum(T.values()), "| affected", len(kn), "| weights 7B, Qwen3-8B, before repair, Qwen3.5-9B, plain 7B, letters:", w.round(2).tolist())
    TQ = json.load(open(O / "e214/tb.jsonl.options.json")); S = [letters([O / f"e229/W_test_{m}.jsonl", O / f"e231/MMS_test_{m}.jsonl"], k) for k in P88 for m in ("q35", "q3", "7b")]; print("tasks per letter signal:", [len(s) for s in S]); assert all(set(s) == {("test", t) for t in TQ} for s in S)
    LT = average([average(S[i * 3:i * 3 + 3]) for i in range(3)]); PL = A5.results("raw7b"); old = L.read(O / "submission-v87.csv"); ans, change = dict(old), []
    for t, q in TQ.items():
        keys = [V.K(o) for o in q["options"]]; m = V.TEST[t]; B = [shares(m["c7"], max(len(m["c7"]), 1)), *(shares(m[n], 4) for n in ("q3", "q3first", "q35")), shares(PL[t], max(len(PL[t]), 1))]; d = LT["test", t]; top = max(d.values()); assert set(d) <= set(keys), t
        z = np.array([[b.get(k, 0) ** 0.5 for b in B] + [max(d.get(k, -99) - top, -5.0)] for k in keys]) @ w; p = np.exp(z - z.max()); p /= p.sum(); i = int(np.argmax(z)); ko = V.K(old[t])
        if keys[i] != ko: ans[t] = q["options"][i]; change.append((float(p[i]), float(p[keys.index(ko)]) if ko in keys else 0.0, t))
    rows_ = list(csv.DictReader(open(O / "submission-v87.csv")))
    with open(OUT, "w", newline="") as f: x = csv.DictWriter(f, ["task_id", "outputs"], lineterminator="\n"); x.writeheader(); x.writerows({"task_id": r["task_id"], "outputs": json.dumps(ans[r["task_id"]], ensure_ascii=False)} if ans[r["task_id"]] is not old[r["task_id"]] else r for r in rows_)
    kn = set(E.KNOWN); v85 = {t: V.K(V.V85[t]) for t in kn}; print(len(change), "answers differ from V87 (task, probability new / old, surest first):", " ".join(f"{t[5:]}({p:.2f}/{q:.2f})" for p, q, t in sorted(change, reverse=True))); print("like V85 on the 24 affected tasks:", sum(V.K(ans[t]) == v85[t] for t in kn), f"(V87: {sum(V.K(old[t]) == v85[t] for t in kn)})", "| changes outside of them:", sum(t not in kn for *_, t in change))
