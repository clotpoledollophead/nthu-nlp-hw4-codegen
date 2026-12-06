"""E46: error analysis of V21 (Seed-Coder + Coder-7B vote) on the 131 benchmark tasks it gets wrong.

For every wrong task: the description, the assertions (expected values), the winning group's outputs, the other
output groups with their sizes and correctness, and the winning code. Written to errors27.md for reading by hand.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os
from collections import defaultdict
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
OUT = ROOT / "outputs-27"
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(OUT)
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
rows = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}
ev = json.loads((ROOT / "outputs-26/ev26.json").read_text())


def load(*paths):
    d = {}
    for p in paths:
        for r in map(json.loads, open(ROOT / p)):
            d[r["task_id"]] = r
    return d


S = load("outputs-21/raw-21_seed-coder-8b.jsonl")
C = load("outputs-3/raw-3_coder-7b_dev.jsonl", "outputs-7/raw-7_coder-7b_fit.jsonl", "outputs-7/raw-7_coder-7b_holdout.jsonl")
cands = lambda t: S[t]["greedy"] + C[t]["greedy"] + S[t]["samples"] + C[t]["samples"]
lines, n_wrong, n_nocorrect = [], 0, 0
for tid, e in ev.items():
    r = rows[tid]
    cl = defaultdict(list)
    for j, o in enumerate(e["out"]):
        if o is not None:
            cl[o].append(j)
    groups = sorted(cl.items(), key=lambda kv: (-len(kv[1]), kv[1][0]))
    win = groups[0][1][0] if (e["inputs"] and groups) else 0
    if e["ok"][win]:
        continue
    n_wrong += 1
    any_ok = any(e["ok"]); n_nocorrect += not any_ok
    code = g["clean_code"](cands(tid)[win], r)
    lines += [f"## {tid} ({e['split']}) - {'a correct candidate exists' if any_ok else 'NO correct candidate'}", "",
              r["prompt"].strip(), "", "Tests:", "```python", *r["test_list"], "```",
              f"Groups (size, correct, outputs) of {len(e['out'])} candidates; {e['out'].count(None)} failed:"]
    for k, mem in groups[:5]:
        lines.append(f"- {len(mem):2d} {'OK ' if e['ok'][mem[0]] else 'bad'} {k[:300]}")
    lines += ["", "Winning code:", "```python", code.strip(), "```", ""]
head = [f"# V21 errors on the 131-task benchmark: {n_wrong} wrong, {n_nocorrect} with no correct candidate", ""]
(OUT / "errors27.md").write_text("\n".join(head + lines))
print(head[0])
