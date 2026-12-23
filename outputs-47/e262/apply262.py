"""E262: the learned vote on the test tasks whose description has the collection's own short wording (split by E247's classifier); every other task keeps V87's answer. Columns: shares of the 7B, Qwen3-8B after and before
self-repair and Qwen3.5-9B, one column per model with the shares of its plain continuations (square roots, L2 = 1.0), and the option letters after solved picks (MS, mean of the three models, L2 = 0.05). Weights from
all labelled train/dev tasks in both wordings; the rule was written before the test continuations existed. Usage: apply262.py OUT.csv [each|mean] [PLAIN MODELS, default 7b,q3,q35]. Written with Claude."""
import csv, json, os, sys; ARG = sys.argv[1:]; OUTF = os.path.abspath(ARG[0]); FORM = ARG[1] if len(ARG) > 1 else "each"; PLAIN = (ARG[2] if len(ARG) > 2 else "7b,q3,q35").split(","); sys.argv = sys.argv[:1]
H = os.path.dirname(os.path.abspath(__file__)); O1 = os.path.dirname(H); os.chdir(f"{O1}/e241"); sys.path[:0] = [f"{O1}/e241", f"{O1}/v87nb", f"{O1}/e235"]
import eval241 as E1; from eval241 import *
import apply241 as A1, apply235 as A5, compare_base87_lib as L
lm = json.load(open(f"{O1}/e247/split247lm.json")); OWN = {t for t, v in lm["test"].items() if v >= lm["cut"]}; FULL = ("7b", "q3", "q35")
def test_plain(m):
    """{task: results of the plain continuations, missing standard imports added} for every test task that has them."""
    src = O / f"e233/raw_test_{m}.jsonl"; D = [(r["id"].split("|")[-1], r["texts"]) for r in map(json.loads, open(src))]; store = P_ / f"plain_{m}_{len(D)}.json"
    if not store.exists():
        D = [(t, [F.add_imports(F.cut(x)) for x in X]) for t, X in D]; jobs = sorted({(t, x) for t, X in D for x in X if x}); outs = dict(zip(jobs, Q3.g["sandbox_pool"].map(lambda j: Q3.g["collect_outputs"](E.ROW[j[0]], j[1]), jobs))); json.dump({t: [outs.get((t, x), []) for x in X] for t, X in D}, open(store, "w"))
    return A5.small(json.load(open(store)))
from pathlib import Path; P_ = Path(H)
if __name__ == "__main__":
    for m in list(E1.RAWS):
        if m not in PLAIN: del E1.RAWS[m]
    E1.P88 = P88 = ("many_MS",); w, loss, ok, kn = cvset(FULL, form=FORM); T = total(ok); print("labelled, one task left out:", T, "| weights 7B, Qwen3-8B, before repair, Qwen3.5-9B, plain, letters:", w.round(2).tolist())
    TQ = json.load(open(O / "e214/tb.jsonl.options.json")); PL = {m: test_plain(m) for m in PLAIN}; LS = [A1.letters(O / f"e231/MS_test_{m}.jsonl", "many_MS", TQ) for m in FULL]; old = L.read(O / "submission-v87.csv"); ans, change, seen, rows_t = dict(old), [], 0, {}
    for t, q in TQ.items():
        if t not in OWN: continue
        assert all(t in PL[m] for m in PLAIN), f"{t} has no plain continuations"
        seen += 1; keys = [V.K(o) for o in q["options"]]; m = V.TEST[t]; B = [shares(m["c7"], max(len(m["c7"]), 1)), *(shares(m[n], 4) for n in ("q3", "q3first", "q35"))]; D = [shares(PL[n][t], max(len(PL[n][t]), 1)) for n in PLAIN]; B += [{k: sum(d.get(k, 0) for d in D) / len(D) for k in keys}] if FORM == "mean" else D
        d = {k: float(np.mean([s[t].get(k, -99) for s in LS])) for k in {k for s in LS for k in s[t]}}; top = max(d.values()); X = np.array([[b.get(k, 0) ** 0.5 for b in B] + [max(d.get(k, -99) - top, -5.0)] for k in keys]); z = X @ w; p = np.exp(z - z.max()); p /= p.sum(); i = int(np.argmax(z)); ko = V.K(old[t]); j = keys.index(ko) if ko in keys else None
        rows_t[t] = {"p": p.round(3).tolist(), "keys": keys, "old": j}
        if keys[i] != ko: ans[t] = q["options"][i]; change.append((float(p[i]), float(p[j]) if j is not None else 0.0, t))
    rows_ = list(csv.DictReader(open(O / "submission-v87.csv")))
    with open(OUTF, "w", newline="") as f: x = csv.DictWriter(f, ["task_id", "outputs"], lineterminator="\n"); x.writeheader(); x.writerows({"task_id": r["task_id"], "outputs": json.dumps(ans[r["task_id"]], ensure_ascii=False)} if ans[r["task_id"]] is not old[r["task_id"]] else r for r in rows_)
    json.dump(rows_t, open(P_ / f"scores_{FORM}_{'_'.join(PLAIN)}.json", "w")); kn_ = [t for t in E.KNOWN if t in OWN]; v85 = {t: V.K(V.V85[t]) for t in kn_}
    print(f"{seen} disputed tasks in the short wording of {len(OWN)};", len(change), "answers differ from V87 (task, probability new / old, surest first):", " ".join(f"{t[5:]}({p:.2f}/{q:.2f})" for p, q, t in sorted(change, reverse=True))); print(f"like V85 on the {len(kn_)} affected tasks in this wording:", sum(V.K(ans[t]) == v85[t] for t in kn_), f"(V87: {sum(V.K(old[t]) == v85[t] for t in kn_)})")
