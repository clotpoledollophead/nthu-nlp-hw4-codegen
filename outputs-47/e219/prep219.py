"""E219 (12-23, user's idea): can the small model (Qwen2.5-Coder-1.5B-Instruct with LoRA) check the results after every step and take the place of one of the three larger models?
Collects the saved programs of the three models with their results -> check219.json: for every task the result groups of each step, and up to 4 programs per group as questions for the checker.
Labels exist only for the homework's train and dev tasks (results equal to the reference program's). The test tasks get no label. Written with Claude."""
import os; os.environ["CUDA_VISIBLE_DEVICES"] = ""
import random, sys
sys.path.insert(0, "../e213"); sys.path.insert(0, "../v85nb"); from common213 import *; import schemes213 as V
H = Path(__file__).resolve().parent; J = lambda p: [json.loads(l) for l in open(p)]; KEY = V.K; D = O / "v85nb/run_gen4"; P = {"T": {}, "L": {}}; OUT = {"T": {}, "L": {}}
# test tasks, original descriptions (the same programs as pool_orig.json, in the same order)
W = {r["task_id"]: r for r in g["TASKS"]}; cc = lambda s, t: g["clean_code"](s, W[t])
for t in W: P["T"][t] = dict(c7=[], q3first=[], q35=[], q3=[])
for f in ("coder_2026.jsonl", "coder_2027.jsonl"):
    for r in J(D / f): P["T"][r["task_id"]]["c7"] += [cc(s, r["task_id"]) for s in r["samples"]]
for f, n in (("qwen3_out.jsonl", "q3first"), ("qwen35_out.jsonl", "q35")):
    for r in J(D / f): P["T"][r["id"]][n] = [cc(s, r["id"]) for s in r["texts"]]
fix = {r["id"]: r["texts"][0] for f in ("repair1_out.jsonl", "repair2_out.jsonl") for r in J(D / f)}
for t in W: P["T"][t]["q3"] = [cc(fix[f"{t}|{j}"], t) if f"{t}|{j}" in fix and cc(fix[f"{t}|{j}"], t) else c for j, c in enumerate(P["T"][t]["q3first"])]
import orig87
for t, m in orig87.old.items(): P["T"][t] = dict(m)
OUT["T"] = json.load(open(O / "e213/pool_orig.json"))
# labelled tasks with the test-style wording (the same programs as v77/pool_val.json)
cv = lambda s, t: g["clean_code"](s, VAL[t])
for t in VAL: P["L"][t] = dict(c7=[], q3first=[], q35=[], q3=[])
for s in ("2026", "2027"):
    for r in J(O / f"val63/s2_{s}.jsonl"): P["L"][r["task_id"]]["c7"] += [cv(x, r["task_id"]) for x in r["samples"]]
q4 = {r["id"]: r for r in J(O / "val63/q4_out.jsonl")}; q5 = {r["id"]: r["texts"][0] for r in J(O / "val63/q5_out.jsonl")}
for r in J(O / "p65/q3.jsonl"):
    if r["id"].startswith("V|") and r["id"][2:] not in q4: q4[r["id"][2:]] = r
for t, r in q4.items():
    P["L"][t]["q3first"] = [cv(x, t) for x in r["texts"]]; P["L"][t]["q3"] = [cv(q5[f"{t}|{j}"], t) if f"{t}|{j}" in q5 and g["defines_entry"](cv(q5[f"{t}|{j}"], t), VAL[t]) else c for j, c in enumerate(P["L"][t]["q3first"])]
for r in J(O / "p65/q35.jsonl"):
    if r["id"].startswith("V|"): P["L"][r["id"][2:]]["q35"] = [cv(x, r["id"][2:]) for x in r["texts"]]
OUT["L"] = V.VAL
# the saved outputs must belong to these programs: run some of them again
rnd = random.Random(1); jobs = [(s, t, n, i) for s in P for t in OUT[s] if t in P[s] for n in ("c7", "q3first", "q3", "q35") for i in range(len(P[s][t][n]))]; bad = [j for j in jobs if len(P[j[0]][j[1]][j[2]]) != len(OUT[j[0]][j[1]][j[2]])]
print("tasks", {s: len(OUT[s]) for s in OUT}, "programs", len(jobs), "| lists of different length", len({j[:3] for j in bad})); probe = rnd.sample([j for j in jobs if j not in set(bad)], 400); R = {"T": W, "L": VAL}
new = list(g["sandbox_pool"].map(lambda j: g["collect_outputs"](R[j[0]][j[1]], P[j[0]][j[1]][j[2]][j[3]]), probe)); diff = [j for j, o in zip(probe, new) if KEY(o) != KEY(OUT[j[0]][j[1]][j[2]][j[3]] or [])]; print("run again: 400, different:", len(diff), diff[:6]); assert len(diff) < 8
ASK = "\n\nA programmer wrote this program for it:\n```python\n{code}\n```\n\nThe program returns:\n{results}\n\nIs this exactly what the description asks for? Answer Yes or No."
def question(row, code, outs):
    lines = [f"{c} -> {g['shorten'](json.dumps(o), 240)}" for c, o in zip(g["call_lines"](row), outs)]; return g["with_calls"](row) + ASK.format(code=g["shorten"](code.strip(), 2500), results="\n".join(lines))
TRAIN_IDS = {r["task_id"] for r in g["TRAIN"]}; items, groups = [], {"T": {}, "L": {}}
for s in P:
    for t in OUT[s]:
        if t not in P[s]: continue
        by = {}
        for n in ("c7", "q3first", "q3", "q35"):
            for c, o in zip(P[s][t][n], OUT[s][t][n]):
                if c and o and not V.none(o): by.setdefault(KEY(o), {}).setdefault(c, o)
        groups[s][t] = {}
        for k, codes in by.items():
            ids = []
            for c in sorted(codes, key=lambda c: (len(c), c))[:4]:
                ids.append(len(items)); items.append(dict(set=s, task=t, text=question(R[s][t], c, codes[c]), label=int(k == KEY(V.ref[t])) if s == "L" else None, train=s == "L" and t in TRAIN_IDS))
                if s == "L": items.append(dict(set="O", task=t, text=question(dict(ROW[t], prompt=RAW[t]["prompt"]), c, codes[c]), label=items[-1]["label"], train=t in TRAIN_IDS, extra=True))  # the same program with the original wording, for training only
            groups[s][t][k] = ids
order = sorted({x["task"] for x in items if x["train"]}); random.Random(2026).shuffle(order); fold = {t: i % 5 for i, t in enumerate(order)}
json.dump(dict(items=items, groups=groups, fold=fold), open(H / "check219.json", "w")); lab = [x for x in items if x["set"] == "L"]
print(len(items), "questions:", len(lab), "labelled (", sum(x["label"] for x in lab), "right ),", sum(x["set"] == "T" for x in items), "test |", len(order), "train tasks in 5 folds,", len({x['task'] for x in lab}) - len(order), "dev tasks"); print(next(x["text"] for x in lab if x["label"] == 0))
