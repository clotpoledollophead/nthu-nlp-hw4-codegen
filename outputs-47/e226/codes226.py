"""E226: the shortest saved program behind every different result of the labelled train/dev tasks (both wordings) and of the 24 affected tasks -> codes226.json {set: {task: {result: program}}}.
Every program is run again, so a program always belongs to its result. Written with Claude."""
import os; os.environ["CUDA_VISIBLE_DEVICES"] = ""
import sys; sys.path.insert(0, "../e213"); sys.path.insert(0, "../v85nb"); from common213 import *; import schemes213 as V
H = Path(__file__).resolve().parent; J = lambda p: [json.loads(l) for l in open(p)]; D = O / "v85nb/run_gen4"; POOL = json.load(open(O / "e221/pool221.json")); C = {"orig": {t: set() for t in POOL}, "style": {t: set() for t in V.VAL}, "known": {t: set() for t in KNOWN}}
def add(s, t, texts, row):
    if t in C[s]: C[s][t] |= {c for c in (g["clean_code"](x, row) for x in texts) if c}
for f in ("a7", "a3", "a35"):  # train tasks with their original descriptions (E209)
    for r in J(O / f"e209/{f}.jsonl"):
        k, t = r["id"].split("|")
        if k == "L0": add("orig", t, r["texts"], ROW[t])
for f in ("coder_2026", "coder_2027", "qwen3_out", "qwen35_out", "repair1_out", "repair2_out"):  # dev tasks (V85's run)
    for r in J(D / f"{f}.jsonl"):
        t = r.get("task_id") or r["id"].split("|")[0]
        if t in C["orig"]: add("orig", t, r.get("samples") or r["texts"], ROW[t])
for f in ("val63/s2_2026", "val63/s2_2027", "val63/q4_out", "val63/q5_out", "p65/q3", "p65/q35"):  # the reworded descriptions
    for r in J(O / f"{f}.jsonl"):
        i = r.get("task_id") or r["id"]
        if f.startswith("p65") and not i.startswith("V|"): continue
        t = i.removeprefix("V|").split("|")[0]
        if t in C["style"]: add("style", t, r.get("samples") or r["texts"], VAL[t])
import orig87
for t, m in orig87.old.items():
    if t in C["known"]: C["known"][t] |= {c for n in m for c in m[n] if c}
rows = {"orig": ROW, "style": VAL, "known": ROW}; jobs = [(s, t, c) for s in C for t in C[s] for c in sorted(C[s][t])]; outs = list(g["sandbox_pool"].map(lambda j: g["collect_outputs"](rows[j[0]][j[1]], j[2]), jobs)); B = {s: {t: {} for t in C[s]} for s in C}
for (s, t, c), o in zip(jobs, outs):
    if o and not V.none(o):
        k = V.K(o); b = B[s][t]
        if k not in b or (len(c), c) < (len(b[k]), b[k]): b[k] = c
json.dump(B, open(H / "codes226.json", "w")); Q = {"orig": "../e221/kb.jsonl", "style": "../e214/vb.jsonl", "known": "../e214/k.jsonl"}
for s, q in Q.items():
    d = json.load(open(q + ".options.json")); n = sum(len(x["options"]) for x in d.values()); miss = [(t, i) for t, x in d.items() for i, o in enumerate(x["options"]) if V.K(o) not in B[s].get(t, {})]
    print(s, len(jobs), "programs;", len(d), "disputed tasks,", n, "options, without a program:", len(miss), miss[:8])
