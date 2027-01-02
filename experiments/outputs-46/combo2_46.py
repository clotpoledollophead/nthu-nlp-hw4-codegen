"""Offline: vote of (trained VerlTool answers) + (frozen Yi answers) on the 131 offline tasks, scored with asserts."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os, random, sys
from pathlib import Path
ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); O45 = ROOT / "outputs-45"
os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", "/tmp")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text()); src = lambda i: "".join(nb["cells"][i]["source"])
g = {}; exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
shots = {s["task_id"] for s in random.Random(2026).sample(g["train_rows"], 3)}
rows = {}
for r in g["dev_rows"] + [r for r in g["train_rows"] if r["task_id"] not in shots]:
    i = g["assert_inputs"](r)
    if i: rows[r["task_id"]] = dict(r, inputs=i)
def load(p): return {json.loads(l)["task_id"]: json.loads(l) for l in open(p)}
cache = {}
def score(files):
    raws = [load(O45 / f) for f in files]
    ok = cov = 0
    for tid, row in rows.items():
        texts = [t for r in raws for t in r[tid]["greedy"]] + [t for r in raws for t in r[tid]["samples"]]
        codes, outs = g["run_candidates"](row, texts)
        w, _ = g["vote"](outs)
        def p(c):
            if (tid, c) not in cache: cache[(tid, c)] = g["passes_dev"](row, c)
            return cache[(tid, c)]
        ok += p(codes[w]); cov += any(p(c) for c in dict.fromkeys(codes))
    return ok, cov

P = [  # (name, files): greedy answers of all files first, then samples
 ("base VerlTool + base Yi, seed 2026", ["ttrl-vgrpo/eval-epoch0.jsonl", "ttrl-yi/eval-epoch0.jsonl"]),
 ("base VerlTool + base Yi, seed 11", ["seed-vg-base/eval-seed11.jsonl", "seed-yi-base/eval-seed11.jsonl"]),
 ("base VerlTool + base Yi, seed 12", ["seed-vg-base/eval-seed12.jsonl", "seed-yi-base/eval-seed12.jsonl"]),
 ("E99 strong ep2 + base Yi, seed 2026", ["ttrl-strong/eval-epoch2.jsonl", "ttrl-yi/eval-epoch0.jsonl"]),
 ("E99 strong ep2 + base Yi, seed 11", ["seed-vg-strong2/eval-seed11.jsonl", "seed-yi-base/eval-seed11.jsonl"]),
 ("E99 strong ep2 + base Yi, seed 12", ["seed-vg-strong2/eval-seed12.jsonl", "seed-yi-base/eval-seed12.jsonl"]),
 ("E101 cotrain ep1 + base Yi, seed 2026", ["ttrl-cotrain-vg/eval-epoch1.jsonl", "ttrl-yi/eval-epoch0.jsonl"]),
 ("E101 cotrain ep1 + base Yi, seed 11", ["seed-vg-cotrain1/eval-seed11.jsonl", "seed-yi-base/eval-seed11.jsonl"]),
 ("E101 cotrain ep1 + base Yi, seed 12", ["seed-vg-cotrain1/eval-seed12.jsonl", "seed-yi-base/eval-seed12.jsonl"]),
 ("base VerlTool alone, seed 11", ["seed-vg-base/eval-seed11.jsonl"]), ("base VerlTool alone, seed 12", ["seed-vg-base/eval-seed12.jsonl"]),
 ("E99 strong ep2 alone, seed 11", ["seed-vg-strong2/eval-seed11.jsonl"]), ("E99 strong ep2 alone, seed 12", ["seed-vg-strong2/eval-seed12.jsonl"]),
 ("E101 cotrain ep1 alone, seed 11", ["seed-vg-cotrain1/eval-seed11.jsonl"]), ("E101 cotrain ep1 alone, seed 12", ["seed-vg-cotrain1/eval-seed12.jsonl"]),
 ("base Yi alone, seed 11", ["seed-yi-base/eval-seed11.jsonl"]), ("base Yi alone, seed 12", ["seed-yi-base/eval-seed12.jsonl"]),
]
for e in (1, 2):
    P += [(f"E104 cotrain-yi ep{e} alone", [f"ttrl-cotrain-yi/eval-epoch{e}.jsonl"]),
          (f"base VerlTool + E104 Yi ep{e}", ["ttrl-vgrpo/eval-epoch0.jsonl", f"ttrl-cotrain-yi/eval-epoch{e}.jsonl"]),
          (f"E101 ep1 + E104 Yi ep{e}", ["ttrl-cotrain-vg/eval-epoch1.jsonl", f"ttrl-cotrain-yi/eval-epoch{e}.jsonl"]),
          (f"E99 strong ep2 + E104 Yi ep{e}", ["ttrl-strong/eval-epoch2.jsonl", f"ttrl-cotrain-yi/eval-epoch{e}.jsonl"])]
    for x in ("strong-cotrain", "strong-entropy", "strong-kl"):
        P += [(f"{x} ep{e} alone", [f"ttrl-{x}/eval-epoch{e}.jsonl"]),
              (f"{x} ep{e} + base Yi", [f"ttrl-{x}/eval-epoch{e}.jsonl", "ttrl-yi/eval-epoch0.jsonl"])]
for name, files in P:
    if all((O45 / f).exists() for f in files):
        a = score(files); print(f"{name:42s} {a[0]:3d} (cover {a[1]:3d})", flush=True)
