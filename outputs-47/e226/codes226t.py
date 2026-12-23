"""E226/E229 for the test tasks: the saved programs behind every different result of the disputed test tasks (original descriptions) -> codes226t.json {task: {result: shortest program}} and
all227t.json [["test", task, program, result]]. The programs and results are those of pool_orig.json; 300 of them are run again as a check. No labels exist here. Written with Claude."""
import os; os.environ["CUDA_VISIBLE_DEVICES"] = ""
import random, sys; sys.path.insert(0, "../e213"); sys.path.insert(0, "../v85nb"); from common213 import *; import schemes213 as V
H = Path(__file__).resolve().parent; J = lambda p: [json.loads(l) for l in open(p)]; D = O / "v85nb/run_gen4"; W = {r["task_id"]: r for r in g["TASKS"]}; P = {t: dict(c7=[], q3first=[], q35=[], q3=[]) for t in W}; cc = lambda s, t: g["clean_code"](s, W[t])
for f in ("coder_2026.jsonl", "coder_2027.jsonl"):
    for r in J(D / f): P[r["task_id"]]["c7"] += [cc(s, r["task_id"]) for s in r["samples"]]
for f, n in (("qwen3_out.jsonl", "q3first"), ("qwen35_out.jsonl", "q35")):
    for r in J(D / f): P[r["id"]][n] = [cc(s, r["id"]) for s in r["texts"]]
fix = {r["id"]: r["texts"][0] for f in ("repair1_out.jsonl", "repair2_out.jsonl") for r in J(D / f)}
for t in W: P[t]["q3"] = [cc(fix[f"{t}|{j}"], t) if f"{t}|{j}" in fix and cc(fix[f"{t}|{j}"], t) else c for j, c in enumerate(P[t]["q3first"])]
import orig87
for t, m in orig87.old.items(): P[t] = dict(m)
Q = json.load(open("../e214/tb.jsonl.options.json")); A, B, bad = [], {t: {} for t in Q}, []
for t in Q:
    for n in ("c7", "q3first", "q3", "q35"):
        if len(P[t][n]) != len(V.TEST[t][n]): bad.append((t, n)); continue
        for c, o in zip(P[t][n], V.TEST[t][n]):
            if c and o and not V.none(o):
                k = V.K(o); A.append(("test", t, c, k)); b = B[t]
                if k not in b or (len(c), c) < (len(b[k]), b[k]): b[k] = c
A = sorted(set(A)); probe = random.Random(1).sample(A, 300); new = list(g["sandbox_pool"].map(lambda a: g["collect_outputs"](W[a[1]], a[2]), probe)); diff = [a[1] for a, o in zip(probe, new) if V.K(o) != a[3]]
json.dump(A, open(H.parent / "e227/all227t.json", "w")); json.dump(B, open(H / "codes226t.json", "w")); miss = [(t, i) for t, q in Q.items() for i, o in enumerate(q["options"]) if V.K(o) not in B[t]]
print(len(Q), "disputed test tasks,", len(A), "programs, lists of other length", bad, "| run again 300, different", diff, "| options without a program", miss)
