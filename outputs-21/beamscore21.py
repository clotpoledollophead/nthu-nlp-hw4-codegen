"""E50: does beam search help the small (<=2B) models? Scores decoding variants on the 131 benchmark tasks.

Inputs per model tag: raw-21_<tag>.jsonl (the earlier run: greedy + 8 samples at T=1.0) and
raw-21_<tag>-beam<N>.jsonl (bench21.py --beams N: N beams + the same 8 samples).
Variants: greedy alone, beam top-1 alone, vote over the N beams, greedy + 8 samples (earlier vote),
beam top-1 + 8 samples, and greedy + 8 samples + N beams. Ties go to the earlier candidate.
Usage: python beamscore21.py <tag> [<tag> ...] [--beams N]
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, os, random
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
OUT = ROOT / "outputs-21"
ap = argparse.ArgumentParser()
ap.add_argument("tags", nargs="+")
ap.add_argument("--beams", type=int, default=8)
args = ap.parse_args()

os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", str(OUT))
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
V3_SHOTS = {s["task_id"] for s in random.Random(2026).sample(g["train_rows"], 3)}
rows = [dict(r, split="dev") for r in g["dev_rows"]] + \
       [dict(r, split="train") for r in g["train_rows"] if r["task_id"] not in V3_SHOTS]


def load(p):
    return {r["task_id"]: r for r in map(json.loads, open(p))}


print(f"{'model':30s} {'variant':28s} {'all':>7s} {'dev':>5s}")
for tag in args.tags:
    old = load(OUT / f"raw-21_{tag}.jsonl")
    new = load(OUT / f"raw-21_{tag}-beam{args.beams}.jsonl")
    variants = {
        "greedy": lambda t: old[t]["greedy"],
        "beam top-1": lambda t: new[t]["beams"][:1],
        f"vote over {args.beams} beams": lambda t: new[t]["beams"],
        "greedy + 8 samples": lambda t: old[t]["greedy"] + old[t]["samples"],
        "beam top-1 + 8 samples": lambda t: new[t]["beams"][:1] + new[t]["samples"],
        # cross pairs: same samples, only candidate 0 differs (separates the beam effect from sampling noise)
        "greedy + new samples": lambda t: old[t]["greedy"] + new[t]["samples"],
        "beam top-1 + old samples": lambda t: new[t]["beams"][:1] + old[t]["samples"],
        f"greedy + 8 samples + beams": lambda t: old[t]["greedy"] + old[t]["samples"] + new[t]["beams"],
    }
    cache = {}  # code -> (outputs, passes)
    score = {v: {"all": 0, "dev": 0} for v in variants}
    for r in rows:
        tid = r["task_id"]
        inputs = g["assert_inputs"](r) or []
        rr = dict(r, inputs=inputs)
        for v, cands in variants.items():
            texts = cands(tid)
            codes = [g["clean_code"](a, r) for a in texts]
            todo = [c for c in dict.fromkeys(codes) if (tid, c) not in cache]
            for c, o in zip(todo, g["sandbox_pool"].map(lambda c: g["collect_outputs"](rr, c), todo)):
                cache[(tid, c)] = (o, g["passes_dev"](r, c))
            outs = [cache[(tid, c)][0] or [] for c in codes]
            w = g["vote"](outs)[0] if (inputs and len(codes) > 1) else 0
            ok = cache[(tid, codes[w])][1]
            score[v]["all"] += ok
            score[v]["dev"] += ok and r["split"] == "dev"
    for v, s in score.items():
        print(f"{tag:30s} {v:28s} {s['all']:3d}/{len(rows)} {s['dev']:2d}/31", flush=True)
