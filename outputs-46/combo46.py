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
Y = "ttrl-yi/eval-epoch0.jsonl"
ONLY = sys.argv[1:]
for name, f in [("base (VerlTool epoch 0)", "ttrl-vgrpo/eval-epoch0.jsonl"), ("E96 ep2", "ttrl-vgrpo/eval-epoch2.jsonl"),
                ("E96 ep3", "ttrl-vgrpo/eval-epoch3.jsonl"), ("E99 strong ep2", "ttrl-strong/eval-epoch2.jsonl"),
                ("E99 minority ep1", "ttrl-minority/eval-epoch1.jsonl"), ("E99 strong-minority ep1", "ttrl-strong-minority/eval-epoch1.jsonl"),
                ("E101 cotrain ep1", "ttrl-cotrain-vg/eval-epoch1.jsonl"), ("E101 cotrain ep2", "ttrl-cotrain-vg/eval-epoch2.jsonl"),
                ("E102 rank1 ep1", "ttrl-rank1/eval-epoch1.jsonl"), ("E102 rank1 ep2", "ttrl-rank1/eval-epoch2.jsonl"),
                ("E103 share ep1", "ttrl-share/eval-epoch1.jsonl"), ("E103 share ep2", "ttrl-share/eval-epoch2.jsonl")]:
    if not (O45 / f).exists() or (ONLY and not any(o in name for o in ONLY)): continue
    a = score([f]); b = score([f, Y])
    print(f"{name:26s} alone {a[0]:3d} (cover {a[1]:3d})   + frozen Yi {b[0]:3d} (cover {b[1]:3d})", flush=True)
