"""E52: how far can small (<=2B) models go together, before any co-training? Offline, saved candidates only.

Models: the <=2B models benchmarked in outputs-21 (same prompt, 1 greedy + 8 samples at T=1.0, 131 tasks), with
DeepCoder's reasoning stripped (text after </think>). Every set of 1, 2 or 3 models votes as V21 does: first answers in
the listed order, then all samples; ties go to the earlier candidate. Each set is scored in every order and the
order with the best score is shown, with the worst order next to it (order only matters for ties).
Two candidate kinds:
  plain: greedy + 8 samples per model
  beam:  beam top-1 + 8 samples + 8 beams per model (models with an E50 beam run; others keep plain)
Reference: V21 (Seed-Coder-8B + Coder-7B) = 108/131.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import itertools, json, os
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
O21 = ROOT / "outputs-21"
OUT = ROOT / "outputs-28"
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(OUT)
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)

MODELS = {"grpo": "verltool-acecoder-grpo-1.5b", "yi": "yi-coder-1.5b", "oc": "opencoder-1.5b",
          "q15": "qwen2.5-coder-1.5b", "sft": "qwen-1.5b-coder-sft-v1", "dc": "deepcoder-1.5b",
          "gr1": "granite-4.0-1b"}


def load(path, think=False):
    cut = (lambda a: a.rsplit("</think>", 1)[1] if "</think>" in a else "") if think else (lambda a: a)
    return {r["task_id"]: r for r in ({**r, "greedy": [cut(a) for a in r["greedy"]],
                                        "samples": [cut(a) for a in r["samples"]]}
                                       for r in map(json.loads, open(path)))}


plain = {k: load(O21 / f"raw-21_{v}.jsonl", think=(k == "dc")) for k, v in MODELS.items()}
beam = {k: load(O21 / f"raw-21_{v}-beam8.jsonl") for k, v in MODELS.items()
        if (O21 / f"raw-21_{v}-beam8.jsonl").exists()}
ids = set.intersection(*(set(d) for d in plain.values()))
rows = [r for r in g["dev_rows"] + g["train_rows"] if r["task_id"] in ids]
dev_ids = {r["task_id"] for r in g["dev_rows"]}
print(f"models {list(MODELS)}; beam runs for {list(beam)}; {len(rows)} tasks", flush=True)

# Execute every distinct candidate once: per task, code -> (canonical outputs or None, passes the asserts).
ev = {}
for r in rows:
    tid = r["task_id"]; inputs = g["assert_inputs"](r) or []
    rr = dict(r, inputs=inputs)
    texts = []
    for k in MODELS:
        texts += plain[k][tid]["greedy"] + plain[k][tid]["samples"]
        if k in beam:
            texts += beam[k][tid]["beams"] + beam[k][tid]["samples"]
    codes = list(dict.fromkeys(g["clean_code"](a, r) for a in texts))
    res = dict(zip(codes, g["sandbox_pool"].map(lambda c: g["collect_outputs"](rr, c), codes)))
    ev[tid] = {"inputs": bool(inputs),
               "run": {c: (json.dumps(g["canonical"](res[c]), sort_keys=True) if res[c] else None,
                           g["passes_dev"](r, c)) for c in codes}}
print("executed", sum(len(e["run"]) for e in ev.values()), "distinct candidates", flush=True)


def cands(k, tid, kind):
    if kind == "beam" and k in beam:
        b = beam[k][tid]
        return b["beams"][:1], b["samples"] + b["beams"]
    p = plain[k][tid]
    return p["greedy"], p["samples"]


def score(order, kind):
    tot = dev = 0
    for r in rows:
        tid = r["task_id"]; e = ev[tid]
        firsts, rest = [], []
        for k in order:
            f, s = cands(k, tid, kind); firsts += f; rest += s
        codes = [g["clean_code"](a, r) for a in firsts + rest]
        if e["inputs"]:
            counts, first = {}, {}
            for j, c in enumerate(codes):
                o = e["run"][c][0]
                if o is not None:
                    counts[o] = counts.get(o, 0) + 1; first.setdefault(o, j)
            w = first[max(counts, key=lambda o: (counts[o], -first[o]))] if counts else 0
        else:
            w = 0
        ok = e["run"][codes[w]][1]
        tot += ok; dev += ok and tid in dev_ids
    return tot, dev


lines = []
for kind in ("plain", "beam"):
    results = []
    for n in (1, 2, 3):
        for combo in itertools.combinations(MODELS, n):
            sc = [(score(p, kind), p) for p in itertools.permutations(combo)]
            best = max(sc, key=lambda x: x[0]); worst = min(sc, key=lambda x: x[0])
            results.append((best[0][0], best[0][1], worst[0][0], n, "+".join(best[1])))
    results.sort(key=lambda x: (-x[0], x[3]))
    lines.append(f"\n== {kind} candidates (V21 = 108/131) ==")
    lines.append(f"{'models (best order)':22s} {'best':>5s} {'dev':>4s} {'worst order':>11s}")
    for n in (1, 2, 3):
        lines.append(f"-- {n} model(s), top 8 --")
        for b, d, w, k, name in [x for x in results if x[3] == n][:8]:
            lines.append(f"{name:22s} {b:5d} {d:4d} {w:11d}")
text = "\n".join(lines)
print(text)
(OUT / "small3.log").write_text(text + "\n")
