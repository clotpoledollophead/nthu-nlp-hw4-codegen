"""Programs, V87's answer and the reference result of the 128 labelled train/dev tasks in two wordings (orig = the collection's own sentence, style = the exact sentence that Qwen3-8B wrote for the validation set in E198), so that
collect89.py can run the notebook's new steps on them. The reference is only used to count. Output: cache/lab89.json. Written with Claude."""
import os; os.environ["CUDA_VISIBLE_DEVICES"] = ""; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys; HM = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x", "/dev/null", "each", "7b"]; sys.path.insert(0, os.path.join(HM, "../e262")); os.chdir(os.path.join(HM, "../e262"))
from apply262 import *
OM = Path(HM).parent; JM = lambda p: [json.loads(l) for l in open(OM / p)]; gm = Q3.g; VALM = __import__("common216").VAL; ROWS = {"orig": E.ROW, "style": VALM}; cc = lambda s, w, t: gm["clean_code"](s, ROWS[w][t]); S = {w: {t: {"c7": [], "q3first": [], "q35": []} for t in E.M[w]} for w in ("orig", "style")}
fix = {"orig": {}, "style": {}}
for f, n in (("a7", "c7"), ("a3", "q3first"), ("a35", "q35")):  # train tasks with their own sentences (E209)
    for r in JM(f"e209/{f}.jsonl"):
        k, t = r["id"].split("|")
        if k == "L0" and t in S["orig"]: S["orig"][t][n] += [cc(s, "orig", t) for s in r["texts"]]
train = {r["task_id"] for r in gm["TRAIN"]}; [S["orig"][t][n].clear() for t in S["orig"] if t not in train for n in ("c7", "q3first", "q35")]; D = "v85nb/run_gen4"
for f in ("coder_2026", "coder_2027"):  # dev tasks (V85's run)
    for r in JM(f"{D}/{f}.jsonl"):
        if (t := r["task_id"]) in S["orig"] and t not in train: S["orig"][t]["c7"] += [cc(s, "orig", t) for s in r["samples"]]
for f, n in (("qwen3_out", "q3first"), ("qwen35_out", "q35")):
    for r in JM(f"{D}/{f}.jsonl"):
        if (t := r["id"]) in S["orig"] and t not in train: S["orig"][t][n] += [cc(s, "orig", t) for s in r["texts"]]
for f in ("repair1_out", "repair2_out"): fix["orig"].update({r["id"]: r["texts"][0] for r in JM(f"{D}/{f}.jsonl") if r["id"].split("|")[0] not in train})
for f in ("2026", "2027"):  # the exact sentences
    for r in JM(f"val63/s2_{f}.jsonl"):
        if (t := r["task_id"]) in S["style"]: S["style"][t]["c7"] += [cc(s, "style", t) for s in r["samples"]]
routed = {r["id"]: r for r in JM("val63/q4_out.jsonl")}
for r in [*routed.values(), *({**r, "id": r["id"][2:]} for r in JM("p65/q3.jsonl") if r["id"].startswith("V|") and r["id"][2:] not in routed)]:
    if (t := r["id"]) in S["style"]: S["style"][t]["q3first"] += [cc(s, "style", t) for s in r["texts"]]
fix["style"] = {r["id"]: r["texts"][0] for r in JM("val63/q5_out.jsonl")}
for r in JM("p65/q35.jsonl"):
    if r["id"].startswith("V|") and (t := r["id"][2:]) in S["style"]: S["style"][t]["q35"] += [cc(s, "style", t) for s in r["texts"]]
for w in S:
    for t, m in S[w].items():
        m["q3"] = [cc(fix[w][f"{t}|{j}"], w, t) or c if f"{t}|{j}" in fix[w] else c for j, c in enumerate(m["q3first"])]
        m["prompt"] = ROWS[w][t]["prompt"]; m["answer"] = V.answer(E.M[w][t]); m["ref"] = json.loads(E.R[w][t]) if isinstance(E.R[w][t], str) else E.R[w][t]
    print(w, len(S[w]), "tasks; programs", {n: sorted(Counter(len(m[n]) for m in S[w].values()).items()) for n in ("c7", "q3first", "q3", "q35")}, "| V87 right", sum(V.K(m["answer"]) == V.K(m["ref"]) for m in S[w].values()), "| repaired", sum(a != b for m in S[w].values() for a, b in zip(m["q3"], m["q3first"])))
    # the stored results of the pools must come out again
jobs = [(w, t, n, i, c) for w in S for t, m in S[w].items() for n in ("c7", "q3", "q35") for i, c in enumerate(m[n])]; outs = list(gm["sandbox_pool"].map(lambda j: gm["collect_outputs"](ROWS[j[0]][j[1]], j[4]) if j[4] else [], jobs)); same = Counter(); runs = {}
R_ = {}
for (w, t, n, i, c), o in zip(jobs, outs): R_.setdefault((w, t, n), []).append(V.K(o) if o else None); runs[f"{t}\0{c}"] = o
for (w, t, n), L in R_.items():
    old = Counter(V.K(o) if o else None for o in E.M[w][t][n]); new = Counter(L); new = {k: v * (2 if n == "c7" and len(L) == 20 else 1) for k, v in new.items()}; same[w, n, dict(old) == dict(new)] += 1
print("same results as in the stored pools:", dict(same)); json.dump(S, open(f"{HM}/cache/lab89.json", "w")); json.dump(runs, open(f"{HM}/cache/lab_runs.json", "w"))
