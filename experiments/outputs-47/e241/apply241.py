"""Applies a learned vote of eval241.py with the three models of V87 to the 260 test tasks whose programs disagree; every other task keeps V87's answer. The same steps for every task.
  votes: shares of the 7B, Qwen3-8B after and before self-repair, Qwen3.5-9B; plain: shares of the plain completions (one column per model or their mean) (square roots, L2 = 1.0);
  letters: log-probability of the option letter after solved picks, mean over the models and prompts, below the best option, at least -5 (L2 = 0.05).
The weights are fitted on all labelled train/dev tasks in both wordings. Usage: apply241.py OUT.csv each|mean|7b PLAIN,PLAIN,... [LETTERS: W | W,M,MS | none]. Written with Claude."""
import csv, sys; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, "../e235"); sys.path.insert(0, "../v87nb")
import eval241 as E1; from eval241 import *
import apply235 as A5, compare_base87_lib as L
KIND = {"W": ("let_W", "e229/W_test"), "M": ("many_M", "e231/MMS_test"), "MS": ("many_MS", "e231/MS_test")}
def letters(path, prefix, TQ):
    """{task: {result: log of the mean probability over the orders}} for one prompt and one model."""
    S = {}
    for r in map(json.loads, open(path)):
        f = r["id"].split("|")
        if f[0] != "let" or f[1] != prefix.split("_")[1]: continue
        t, q = f[3], TQ[f[3]]; o = r["order"] if "order" in r else q["orders"][int(f[4])]; ok = {c: v for c, v in r["p"].items() if "ABCDEF".index(c) < len(o)}; tot = sum(ok.values()) or 1; d = S.setdefault(t, Counter()); d["n"] += 1
        for c, v in ok.items(): d[V.K(q["options"][o["ABCDEF".index(c)]])] += v / tot
    return {x: {k: float(np.log(max(v / d["n"], 1e-3))) for k, v in d.items() if k != "n"} for x, d in S.items()}
def test_plain(m):
    """{task: results of the plain completions with missing standard imports added} for the 600 test tasks."""
    store = HX / f"outs_imp_test_{m}.json"; src = O / f"e233/raw_test_{m}.jsonl"
    if not store.exists():
        D = [(r["id"].split("|")[-1], [F.add_imports(F.cut(x)) for x in r["texts"]]) for r in map(json.loads, open(src))]; assert len(D) == 600; jobs = sorted({(t, x) for t, X in D for x in X if x}); outs = dict(zip(jobs, Q3.g["sandbox_pool"].map(lambda j: Q3.g["collect_outputs"](E.ROW[j[0]], j[1]), jobs))); json.dump({t: [outs.get((t, x), []) for x in X] for t, X in D}, open(store, "w"))
    return A5.small(json.load(open(store)))
if __name__ == "__main__":
    out, form, plain, let = ARG[0], ARG[1], ARG[2].split(","), [] if ARG[3:] == ["none"] else (ARG[3] if len(ARG) > 3 else "W,M,MS").split(","); full = ("7b", "q3", "q35")
    for m in list(E1.RAWS):
        if m not in plain: del E1.RAWS[m]
    E1.P88 = P88 = tuple(KIND[k][0] for k in let); w, loss, ok, kn = cvset(full, form=form) if let else (_ for _ in ()).throw(SystemExit("letters are needed")); T = total(ok); print("labelled, one task left out:", T, "both", sum(T.values()), "| loss", round(float(np.mean(list(loss.values()))), 3), "| affected", len(kn), "| weights 7B, Qwen3-8B, before repair, Qwen3.5-9B, plain, letters:", w.round(2).tolist())
    TQ = json.load(open(O / "e214/tb.jsonl.options.json")); w = w.round(2); S = [[letters(O / f"{KIND[k][1]}_{m}.jsonl", KIND[k][0], TQ) for m in full] for k in let]; assert all(set(s) == set(TQ) for k in S for s in k)
    LT = {t: {k: float(np.mean([np.mean([s[t].get(k, -99) for s in kind]) for kind in S])) for k in {k for kind in S for s in kind for k in s[t]}} for t in TQ}; PL = {m: test_plain(m) for m in plain}; old = L.read(O / "submission-v87.csv"); ans, change = dict(old), []
    for t, q in TQ.items():
        keys = [V.K(o) for o in q["options"]]; m = V.TEST[t]; B = [shares(m["c7"], max(len(m["c7"]), 1)), *(shares(m[n], 4) for n in ("q3", "q3first", "q35"))]; D = [shares(PL[n][t], max(len(PL[n][t]), 1)) for n in plain]; B += [{k: sum(d.get(k, 0) for d in D) / len(D) for k in keys}] if form == "mean" else D; d = LT[t]; top = max(d.values())
        z = np.array([[b.get(k, 0) ** 0.5 for b in B] + [max(d.get(k, -99) - top, -5.0)] for k in keys]) @ w; p = np.exp(z - z.max()); p /= p.sum(); i = int(np.argmax(z)); ko = V.K(old[t])
        if keys[i] != ko: ans[t] = q["options"][i]; change.append((float(p[i]), float(p[keys.index(ko)]) if ko in keys else 0.0, t))
    rows_ = list(csv.DictReader(open(O / "submission-v87.csv")))
    with open(out, "w", newline="") as f: x = csv.DictWriter(f, ["task_id", "outputs"], lineterminator="\n"); x.writeheader(); x.writerows({"task_id": r["task_id"], "outputs": json.dumps(ans[r["task_id"]], ensure_ascii=False)} if ans[r["task_id"]] is not old[r["task_id"]] else r for r in rows_)
    kn = set(E.KNOWN); v85 = {t: V.K(V.V85[t]) for t in kn}; print(len(change), "answers differ from V87 (task, probability new / old, surest first):", " ".join(f"{t[5:]}({p:.2f}/{q:.2f})" for p, q, t in sorted(change, reverse=True))); print("like V85 on the 24 affected tasks:", sum(V.K(ans[t]) == v85[t] for t in kn), f"(V87: {sum(V.K(old[t]) == v85[t] for t in kn)})", "| changes outside of them:", sum(t not in kn for *_, t in change))
