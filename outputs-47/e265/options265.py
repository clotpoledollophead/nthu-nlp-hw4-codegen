"""E265, step 1: for every disputed task in the short wording (test, E247's classifier) and every disputed labelled task (both wordings): the results that the learned vote of E262 finds most likely, each with its vote
probability (labelled tasks: weights fitted without this task), the shortest program behind it and what that program returns in true Python form. Writes options265.json {"set|task": [{"o", "p", "code", "typed"}]}.
Labels are only used for the weights and, in the printout, to count how often the right result is among the first one, two and three. Usage: options265.py [PLAIN MODELS, default 7b,q3,q35]. Written with Claude."""
import os; os.environ["CUDA_VISIBLE_DEVICES"] = ""; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys; PLAIN5 = (sys.argv[1] if len(sys.argv) > 1 else "7b,q3,q35").split(","); sys.argv = ["x", "/dev/null", "each", ",".join(PLAIN5)]; HERE5 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE5, "../e262")); os.chdir(os.path.join(HERE5, "../e262"))
from apply262 import *
import re
from multiprocessing import get_context
O5 = Path(HERE5).parent; g5 = Q3.g; D5 = O5 / "v85nb/run_gen4"; W5 = {r["task_id"]: r for r in g5["TASKS"]}; J5 = lambda p: [json.loads(l) for l in open(p)]; cut5 = lambda x: re.split(r"\n(?:# (?:Task|Function|Call):|```)", x)[0].strip("\n"); MS_ = average([LET[m]["many_MS"] for m in FULL]); PEN5 = [1.0] * (4 + len(PLAIN5)) + [0.05]; SURE5 = 0.1
def table(s, t, q, pool, plain, let):
    keys = [V.K(o) for o in q["options"]]; B = [shares(pool["c7"], max(len(pool["c7"]), 1)), *(shares(pool[n], 4) for n in ("q3", "q3first", "q35"))] + [shares(plain[n], max(len(plain[n]), 1)) for n in PLAIN5]; top = max(let.values(), default=0); return keys, np.array([[b.get(k, 0) ** 0.5 for b in B] + [max(let.get(k, -99) - top, -5.0)] for k in keys])
def soft(X, w): z = X @ w; p = np.exp(z - z.max()); return p / p.sum()
def loo(a): t, data = a; return t, fit2([d for (s, u), d in data if u != t], PEN5)[0]
def programs(need):
    """{(set, task): {result: shortest program}} from the stored programs of V87's pools, the labelled pools and the plain continuations."""
    B = {k: {} for k in need}
    def add(s, t, code, out):
        if (s, t) in B and code and out and not V.none(out): k = V.K(out); b = B[s, t]; b[k] = min(b.get(k, code), code, key=lambda c: (len(c), c))
    P = {t: {} for t in W5}; cc = lambda s, t: g5["clean_code"](s, W5[t])
    for f in ("coder_2026.jsonl", "coder_2027.jsonl"):
        for r in J5(D5 / f): P[r["task_id"]].setdefault("c7", []).extend(cc(s, r["task_id"]) for s in r["samples"])
    for f, n in (("qwen3_out.jsonl", "q3first"), ("qwen35_out.jsonl", "q35")):
        for r in J5(D5 / f): P[r["id"]][n] = [cc(s, r["id"]) for s in r["texts"]]
    fix = {r["id"]: r["texts"][0] for f in ("repair1_out.jsonl", "repair2_out.jsonl") for r in J5(D5 / f)}
    for t in W5: P[t]["q3"] = [cc(fix[f"{t}|{j}"], t) if f"{t}|{j}" in fix and cc(fix[f"{t}|{j}"], t) else c for j, c in enumerate(P[t].get("q3first", []))]
    sys.path[:0] = [str(O5 / "v85nb"), str(O5 / "e213")]; import orig87
    for t, m in orig87.old.items(): P[t] = dict(m)
    for s, t in need:
        if s == "test":
            for n in ("c7", "q3first", "q3", "q35"):
                if len(P[t].get(n, [])) == len(V.TEST[t][n]): [add(s, t, c, o) for c, o in zip(P[t][n], V.TEST[t][n])]
    for m in PLAIN5:
        X = json.load(open(max(P_.glob(f"plain_{m}_*.json"), key=lambda p: int(p.stem.split("_")[-1]))))
        for r in J5(O5 / f"e233/raw_test_{m}.jsonl"):
            t = r["id"].split("|")[-1]; [add("test", t, F.add_imports(cut5(x)), o) for x, o in zip(r["texts"], X.get(t, []))]
        X = json.load(open(O5 / f"e241/outs_imp_{m}.json"))
        for r in J5(O5 / f"e233/raw_{m}.jsonl"):
            k = r["id"].split("|"); [add(k[-2], k[-1], F.add_imports(cut5(x)), o) for x, o in zip(r["texts"], X.get(k[-2], {}).get(k[-1], []))]
    C5 = json.load(open(O5 / "e226/codes226.json"))
    for s, t in need:
        for k, c in C5.get(s, {}).get(t, {}).items(): B[s, t][k] = min(B[s, t].get(k, c), c, key=lambda c: (len(c), c))
    return B
def typed(j):
    row, code, i = j
    try: return json.loads((g5["run_in_sandbox"](["-c", g5["CALL_RUNNER"], json.dumps([code, row["entry_point"], [row["inputs"][i]]])], **g5["LARGE_LIMITS"]).stdout or "{}").splitlines()[0] or "{}").get("ok")
    except Exception: return None
if __name__ == "__main__":
    T5 = {(s, t): table(s, t, q, dict(zip(("c7", "q3", "q3first", "q35"), ())) or {n: E.M[s][t][n] for n in ("c7", "q3", "q3first", "q35")}, {m: RAWS[m][s].get(t, []) for m in PLAIN5}, MS_.get((s, t), {})) for s in SETS for t, q in C.OPT[s].items()}; right = {(s, t): (keys.index(C.RIGHT[s][t]) if C.RIGHT[s][t] in keys else None) for (s, t), (keys, X) in T5.items()}; data = [(k, (X, right[k])) for k, (_, X) in T5.items() if right[k] is not None]
    with get_context("fork").Pool(12) as p: W_ = dict(p.map(loo, [(t, data) for t in sorted({t for _, t in T5})]))
    TQ5 = {t: q for t, q in json.load(open(O5 / "e214/tb.jsonl.options.json")).items() if t in OWN}; PL5 = {m: test_plain(m) for m in PLAIN5}; LS5 = [A1.letters(O5 / f"e231/MS_test_{m}.jsonl", "many_MS", TQ5) if False else A1.letters(O5 / f"e231/MS_test_{m}.jsonl", "many_MS", json.load(open(O5 / "e214/tb.jsonl.options.json"))) for m in FULL]; w5 = fit2([d for _, d in data], PEN5)[0]; OUT5, rank = {}, Counter()
    for (s, t), (keys, X) in T5.items():
        p = soft(X, W_[t]); order = np.argsort(-p); OUT5[f"{s}|{t}"] = [{"o": C.OPT[s][t]["options"][i], "p": float(p[i])} for i in order[:4]]; rank[s, order.tolist().index(right[s, t]) + 1 if right[s, t] is not None else "never"] += 1
    for t, q in TQ5.items():
        keys, X = table("test", t, q, V.TEST[t], {m: PL5[m][t] for m in PLAIN5}, {k: float(np.mean([s[t].get(k, -99) for s in LS5])) for k in {k for s in LS5 for k in s[t]}}); p = soft(X, w5); OUT5[f"test|{t}"] = [{"o": q["options"][i], "p": float(p[i])} for i in np.argsort(-p)[:4]]
    # E279: test tasks in the short wording on which the programs of V87 agree (no options) but the plain continuations of a model give another result in at least a tenth of the cases: V87's answer first, then these results
    old5 = L.read(O5 / "submission-v87.csv"); extra = 0
    for t in sorted(OWN):
        if t in TQ5: continue
        ka = V.K(old5[t]); obj, sh = {}, {m: Counter() for m in PLAIN5}
        for m in PLAIN5:
            for o in PL5[m].get(t, []):
                if o and not V.none(o): k = V.K(o); obj.setdefault(k, o); sh[m][k] += 1
        f = {k: [sh[m][k] / max(len(PL5[m].get(t, [])), 1) for m in PLAIN5] for k in list(obj) + [ka]}; cand = sorted((k for k in obj if k != ka and max(f[k]) >= SURE5), key=lambda k: (-sum(f[k]), k))[:2]
        if cand: extra += 1; OUT5[f"test|{t}"] = [{"o": old5[t], "p": sum(f[ka]) / len(PLAIN5), "sure": f[ka]}] + [{"o": obj[k], "p": sum(f[k]) / len(PLAIN5), "sure": f[k]} for k in cand]
    print("sure test tasks in the short wording that the plain continuations question:", extra)
    print("rank of the right result in the vote (labelled, weights without the task):", {f"{s} {r}": n for (s, r), n in sorted(rank.items(), key=str)}); B5 = programs({tuple(k.split("|")) for k in OUT5}); jobs, lost = [], Counter()
    for k, L in OUT5.items():
        s, t = k.split("|"); row = V.VAL_ROWS[t] if s == "style" and hasattr(V, "VAL_ROWS") else E.ROW[t]
        for j, r in enumerate(L):
            r["code"] = B5[s, t].get(V.K(r["o"]))
            if r["code"] is None: lost[s] += 1; r["typed"] = None; continue
            jobs += [(k, j, i, (row, r["code"], i)) for i in range(len(row["inputs"]))]
    outs = list(g5["sandbox_pool"].map(typed, [j[3] for j in jobs])); [OUT5[k][j].setdefault("typed", [None] * len(E.ROW[k.split("|")[1]]["inputs"])).__setitem__(i, o) for (k, j, i, _), o in zip(jobs, outs)]
    json.dump(OUT5, open(Path(HERE5) / "options265.json", "w")); print(len(OUT5), "tasks", dict(Counter(k.split("|")[0] for k in OUT5)), "| results without a program", dict(lost), "| calls without a result", sum(o is None for o in outs), "of", len(outs)); print("tasks where the first two are close (second >= 0.15):", dict(Counter(k.split("|")[0] for k, L in OUT5.items() if len(L) > 1 and L[1]["p"] >= .15)))
