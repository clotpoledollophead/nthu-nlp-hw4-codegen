"""E44: inference-time collaboration - the two V21 models cross-examine each other's answers.

For every benchmark task whose candidates disagree, take the top 3 output clusters of V21's vote (Seed-Coder + Coder-7B
candidates). For each pair of clusters, show a model the task, one program from each cluster, and the calls where the
two programs return different values, and ask which program follows the task. Both orders (A/B swapped) and both models
judge every pair. No expected values are shown; the model only sees the task text, the code and the two programs' outputs.

  gen <hub> <tag>          direct answer: probability of "A" vs "B" from the next-token logits
  gen <hub> <tag> --cot    short reasoning first (greedy, at most 600 new tokens), then "Answer: A/B"
  score                    offline simulation against V21's vote (108/131)
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, os, random, re, time
from collections import defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
OUT = ROOT / "outputs-26"
ap = argparse.ArgumentParser()
ap.add_argument("mode", choices=["gen", "score"])
ap.add_argument("hub", nargs="?")
ap.add_argument("tag", nargs="?")
ap.add_argument("--cot", action="store_true")
ap.add_argument("--batch", type=int, default=8)
ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--top", type=int, default=3)
args = ap.parse_args()

nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(OUT)
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
rows = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}
ev = json.loads((OUT / "ev26.json").read_text())


def load(*paths):
    d = {}
    for p in paths:
        for r in map(json.loads, open(ROOT / p)):
            d[r["task_id"]] = r
    return d


SEEDC = load("outputs-21/raw-21_seed-coder-8b.jsonl")
C7 = load("outputs-3/raw-3_coder-7b_dev.jsonl", "outputs-7/raw-7_coder-7b_fit.jsonl", "outputs-7/raw-7_coder-7b_holdout.jsonl")


def cands(tid):  # V21 order, as in rerank26.py / ev26.json
    s, c = SEEDC[tid], C7[tid]
    return s["greedy"] + c["greedy"] + s["samples"] + c["samples"]


def clusters(e):
    cl = defaultdict(list)
    for j, o in enumerate(e["out"]):
        if o is not None:
            cl[o].append(j)
    return sorted(cl.items(), key=lambda kv: (-len(kv[1]), kv[1][0]))  # V21 vote order


def show(s, limit=200):
    try:
        t = repr(json.loads(s))
    except Exception:
        t = s
    return t if len(t) <= limit else t[:limit] + " ..."


SYSTEM = ("You review Python solutions. Two solutions to the same task disagree on some calls. Decide which "
          "solution does what the task description asks.")


def pair_prompt(row, e, code_a, code_b, out_a, out_b, cot):
    diffs = []
    for i, (x, y) in enumerate(zip(out_a, out_b)):
        if x != y:
            call = f"{row['entry_point']}{e['inputs'][i][:-3] + ')' if e['inputs'][i].endswith(', )') else e['inputs'][i]}"
            diffs.append(f"- `{call[:300]}`: A returns {show(x)}, B returns {show(y)}")
    tail = ("Think step by step, briefly, about what the task requires for these calls. "
            "Finish with exactly one line: 'Answer: A' or 'Answer: B'." if cot else
            "Which solution is correct? Answer with only the letter A or B.")
    return (f"Task:\n{row['prompt'].strip()}\n\nSolution A:\n```python\n{code_a.strip()}\n```\n\n"
            f"Solution B:\n```python\n{code_b.strip()}\n```\n\nThey return different values on these calls "
            f"(tuples and sets are shown as lists):\n" + "\n".join(diffs[:4]) + f"\n\n{tail}")


def jobs():
    js = []
    for tid, e in ev.items():
        if not e["inputs"]:
            continue
        cl = clusters(e)[: args.top]
        if len(cl) < 2:
            continue
        row = rows[tid]; raws = cands(tid)
        rep = {k: g["clean_code"](raws[m[0]], row) for k, m in cl}
        po = {k: e["per_input"][m[0]] for k, m in cl}
        for (ka, _), (kb, _) in combinations(cl, 2):
            for a, b in ((ka, kb), (kb, ka)):
                js.append({"task_id": tid, "a": a, "b": b,
                           "prompt": pair_prompt(row, e, rep[a], rep[b], po[a], po[b], args.cot)})
    return js[: args.limit] if args.limit else js


if args.mode == "gen":
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig
    tok = AutoTokenizer.from_pretrained(args.hub, padding_side="left")
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(args.hub, dtype=torch.bfloat16).to("cuda").eval()
    model.requires_grad_(False)
    eos = model.generation_config.eos_token_id
    eos = list(eos) if isinstance(eos, (list, tuple)) else [eos]
    for t in ("<|im_end|>", "<|endoftext|>", "<|eot_id|>"):
        tid_ = tok.convert_tokens_to_ids(t)
        if isinstance(tid_, int) and tid_ != tok.unk_token_id:
            eos.append(tid_)
    eos = [x for x in dict.fromkeys(eos) if x is not None]
    model.generation_config = GenerationConfig(do_sample=False, max_new_tokens=600, pad_token_id=tok.pad_token_id,
                                               eos_token_id=eos)
    ids_a = {tok.encode(s, add_special_tokens=False)[0] for s in ("A", " A")}
    ids_b = {tok.encode(s, add_special_tokens=False)[0] for s in ("B", " B")}
    js = jobs()
    t0 = time.time()
    suffix = "cot" if args.cot else "direct"
    with open(OUT / f"judge26_{args.tag}_{suffix}.jsonl", "w") as log, torch.inference_mode():
        for i in range(0, len(js), args.batch):
            b = js[i:i + args.batch]
            prompts = [tok.apply_chat_template([{"role": "system", "content": SYSTEM}, {"role": "user", "content": j["prompt"]}],
                                               tokenize=False, add_generation_prompt=True) for j in b]
            enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
            if args.cot:
                o = model.generate(input_ids=enc.input_ids, attention_mask=enc.attention_mask)
                texts = tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
                for j, t in zip(b, texts):
                    m = re.findall(r"Answer:\s*\**\s*([AB])\b", t)
                    pa = None if not m else float(m[-1] == "A")
                    log.write(json.dumps({"task_id": j["task_id"], "a": j["a"], "b": j["b"], "p_a": pa, "text": t}) + "\n")
            else:
                lp = torch.log_softmax(model(input_ids=enc.input_ids, attention_mask=enc.attention_mask,
                                             logits_to_keep=1).logits[:, -1].float(), -1)
                for j, row_lp in zip(b, lp):
                    la = torch.logsumexp(row_lp[list(ids_a)], 0); lb = torch.logsumexp(row_lp[list(ids_b)], 0)
                    pa = torch.sigmoid(la - lb).item()
                    log.write(json.dumps({"task_id": j["task_id"], "a": j["a"], "b": j["b"], "p_a": pa,
                                          "mass": (la.exp() + lb.exp()).item()}) + "\n")
    print(f"judge {args.tag} {suffix}: {len(js)} prompts, {(time.time() - t0) / 60:.1f} min", flush=True)

else:  # score
    J = {}
    for p in sorted(OUT.glob("judge26_*.jsonl")):
        name = p.stem.replace("judge26_", "")
        d = defaultdict(list)
        for r in map(json.loads, open(p)):
            if r["p_a"] is not None:
                d[r["task_id"]].append(r)
        J[name] = d
    print("judges:", list(J))
    import math

    def pair_probs(recs):
        # Combine the two orders of a pair in log-odds, which cancels a fixed preference for position A or B.
        lo = defaultdict(list)
        for r in recs:
            p = min(max(r["p_a"], 1e-4), 1 - 1e-4)
            l = math.log(p / (1 - p))
            if r["a"] < r["b"]:
                lo[(r["a"], r["b"])].append(l)
            else:
                lo[(r["b"], r["a"])].append(-l)
        return [(a, b, 1 / (1 + math.exp(-sum(v) / len(v)))) for (a, b), v in lo.items()]

    # pairwise accuracy where exactly one of the two clusters is correct
    for name, d in J.items():
        right = tot = 0
        for tid, recs in d.items():
            e = ev[tid]; ok = {o: k for o, k in zip(e["out"], e["ok"]) if o}
            for a, b, p in pair_probs(recs):
                if ok[a] != ok[b]:
                    tot += 1; right += (p > 0.5) == ok[a]
        print(f"{name:16s} picks the correct program in {right}/{tot} pairs where exactly one is correct")

    def evaluate(names, mu, override=None):
        sc = {"dev": 0, "train": 0, "c": set()}
        for tid, e in ev.items():
            cl = clusters(e)
            if not e["inputs"] or not cl:
                ok = e["ok"][0]
            else:
                ok_of = {k: e["ok"][m[0]] for k, m in cl}
                score = {k: len(m) for k, m in cl}
                wins = defaultdict(float)
                for n in names:
                    for a, b, p in pair_probs(J[n].get(tid, [])):
                        wins[a] += p; wins[b] += 1 - p
                best = max(cl, key=lambda km: (score[km[0]] + mu * wins[km[0]], -km[1][0]))[0]
                ok = ok_of[best]
            sc[e["split"]] += ok
            if ok:
                sc["c"].add(tid)
        return sc

    base = evaluate([], 0)
    print(f"V21 vote: {base['train'] + base['dev']} ({base['train']}/{base['dev']})")
    sets = [[n] for n in J] + ([list(J)] if len(J) > 1 else [])
    for pref in ("direct", "cot"):
        both = [n for n in J if n.endswith(pref)]
        if len(both) == 2 and both not in sets:
            sets.append(both)
    print(f"{'judges':40s} " + " ".join(f"{'mu=' + str(m):>14s}" for m in (0.5, 1, 2, 3, 5, 10)))
    res = {}
    for names in sets:
        cells = []
        for mu in (0.5, 1, 2, 3, 5, 10):
            s = evaluate(names, mu)
            cells.append(f"{s['train'] + s['dev']:3d}({s['train']}/{s['dev']}) +{len(s['c'] - base['c'])}-{len(base['c'] - s['c'])}")
            res[f"{'+'.join(names)} mu={mu}"] = {"train": s["train"], "dev": s["dev"], "gain": sorted(s["c"] - base["c"]),
                                                  "loss": sorted(base["c"] - s["c"])}
        print(f"{'+'.join(names):40s} " + " ".join(f"{c:>14s}" for c in cells))
    (OUT / "judge26_score.json").write_text(json.dumps(res, indent=1))
