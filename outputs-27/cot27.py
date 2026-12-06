"""E47: "think first" candidates on uncertain tasks (same two V21 models, no new model).

For every benchmark task whose V21 candidates disagree (more than one output group), a model reasons step by step
about the requirements and edge cases and then writes the function (zero-shot, 1 greedy + 4 samples at T=0.7,
at most 1024 new tokens). The final code block that defines the entry point is the answer.

  gen <hub> <tag>   generate and save raw texts (cot27_<tag>.jsonl)
  score             run the new candidates and simulate votes that add them to V21's 18 candidates
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, os, re, textwrap, time
from collections import defaultdict
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
OUT = ROOT / "outputs-27"
ap = argparse.ArgumentParser()
ap.add_argument("mode", choices=["gen", "score"])
ap.add_argument("hub", nargs="?")
ap.add_argument("tag", nargs="?")
ap.add_argument("--batch", type=int, default=4)
ap.add_argument("--samples", type=int, default=4)
ap.add_argument("--limit", type=int, default=0)
args = ap.parse_args()

nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(OUT)
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
rows = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}
ev = json.loads((ROOT / "outputs-26/ev26.json").read_text())


def groups(e):
    cl = defaultdict(list)
    for j, o in enumerate(e["out"]):
        if o is not None:
            cl[o].append(j)
    return sorted(cl.items(), key=lambda kv: (-len(kv[1]), kv[1][0]))


UNCERTAIN = [tid for tid, e in ev.items() if e["inputs"] and len(groups(e)) > 1]
if args.limit:
    UNCERTAIN = UNCERTAIN[: args.limit]

SYSTEM = ("You are an expert Python programmer. First think step by step: restate exactly what the function must "
          "return, check the expected output format (type, order, rounding), and consider edge cases such as empty "
          "inputs, zero, negatives and duplicates. Then give the complete function, with any imports, in one final "
          "Python code block. Keep the given function name and signature.")
FENCED = re.compile(r"\x60{3}(?:python|py)?[ \t]*\n(.*?)(?:\n[ \t]*\x60{3}|\Z)", re.S | re.I)


def final_code(raw, row):
    blocks = FENCED.findall(raw)
    for b in reversed(blocks):
        s = textwrap.dedent(b).strip()
        if re.search(rf"(?m)^def[ \t]+{re.escape(row['entry_point'])}\s*\(", s):
            return s + "\n"
    return g["clean_code"](raw, row)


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
        i = tok.convert_tokens_to_ids(t)
        if isinstance(i, int) and i != tok.unk_token_id:
            eos.append(i)
    eos = [x for x in dict.fromkeys(eos) if x is not None]
    model.generation_config = GenerationConfig(do_sample=False, max_new_tokens=1024, pad_token_id=tok.pad_token_id,
                                               eos_token_id=eos)
    torch.manual_seed(2026)

    @torch.inference_mode()
    def gen(batch, n=0):
        prompts = [tok.apply_chat_template([{"role": "system", "content": SYSTEM},
                                            {"role": "user", "content": rows[t]["prompt"]}],
                                           tokenize=False, add_generation_prompt=True) for t in batch]
        enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        extra = dict(do_sample=True, num_return_sequences=n, temperature=0.7, top_p=0.95, top_k=0) if n else {}
        o = model.generate(input_ids=enc.input_ids, attention_mask=enc.attention_mask, **extra)
        texts = tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
        k = n or 1
        return [texts[i * k:(i + 1) * k] for i in range(len(batch))]

    t0 = time.time()
    with open(OUT / f"cot27_{args.tag}.jsonl", "w") as log:
        for i in range(0, len(UNCERTAIN), args.batch):
            b = UNCERTAIN[i:i + args.batch]
            for tid, x, y in zip(b, gen(b), gen(b, args.samples)):
                log.write(json.dumps({"task_id": tid, "greedy": x, "samples": y}) + "\n")
    print(f"cot {args.tag}: {len(UNCERTAIN)} tasks, {(time.time() - t0) / 60:.1f} min", flush=True)

else:
    new = {}
    for t in ("seed", "c7"):
        p = OUT / f"cot27_{t}.jsonl"
        if p.exists():
            new[t] = {r["task_id"]: r["greedy"] + r["samples"] for r in map(json.loads, open(p))}
    print("think-first candidates:", {t: len(d) for t, d in new.items()}, "| uncertain tasks:", len(UNCERTAIN))
    X = {t: {} for t in new}
    for t, d in new.items():
        for tid, raws in d.items():
            r = dict(rows[tid], inputs=ev[tid]["inputs"])
            codes = [final_code(a, r) for a in raws]
            uniq = list(dict.fromkeys(codes))
            res = dict(zip(uniq, g["sandbox_pool"].map(lambda c: g["collect_outputs"](r, c), uniq)))
            okc = {c: g["passes_dev"](r, c) for c in uniq}
            X[t][tid] = [(json.dumps(g["canonical"](res[c]), sort_keys=True) if res[c] else None, okc[c]) for c in codes]
        n_ok = sum(any(k for _, k in v) for v in X[t].values())
        greedy_ok = sum(v[0][1] for v in X[t].values())
        no_prev = [tid for tid in X[t] if not any(ev[tid]["ok"])]
        print(f"{t}: greedy correct {greedy_ok}/{len(X[t])}, any correct {n_ok}/{len(X[t])}; "
              f"fixes {sum(any(k for _, k in X[t][tid]) for tid in no_prev)}/{len(no_prev)} tasks with no correct V21 candidate")

    def score(tags, w, only_if_share=1.01):
        sc = {"dev": 0, "train": 0, "c": set()}
        for tid, e in ev.items():
            gr = groups(e)
            if not e["inputs"] or not gr:
                ok = e["ok"][0]
            else:
                share = len(gr[0][1]) / sum(len(m) for _, m in gr)
                cnt = defaultdict(float); okof = {}; first = {}
                for k, m in gr:
                    cnt[k] += len(m); okof[k] = e["ok"][m[0]]; first[k] = m[0]
                if share < only_if_share:
                    for t in tags:
                        for j, (o, k) in enumerate(X[t].get(tid, [])):
                            if o:
                                cnt[o] += w; okof.setdefault(o, k); first.setdefault(o, 100 + j)
                ok = okof[max(cnt, key=lambda o: (cnt[o], -first[o]))]
            sc[e["split"]] += ok
            if ok:
                sc["c"].add(tid)
        return sc

    base = score([], 0)
    print(f"V21 vote: {base['train'] + base['dev']} ({base['train']}/{base['dev']})")
    sets = [[t] for t in new] + ([list(new)] if len(new) > 1 else [])
    print(f"{'added candidates':14s} {'gate':>10s} " + " ".join(f"{'w=' + str(w):>16s}" for w in (0.5, 1, 2, 3)))
    for tags in sets:
        for gate in (1.01, 0.75, 0.5):
            cells = []
            for w in (0.5, 1, 2, 3):
                s = score(tags, w, gate)
                cells.append(f"{s['train'] + s['dev']}({s['train']}/{s['dev']}) +{len(s['c'] - base['c'])}-{len(base['c'] - s['c'])}")
            label = "all" if gate > 1 else f"top<{gate:.0%}"
            print(f"{'+'.join(tags):14s} {label:>10s} " + " ".join(f"{c:>16s}" for c in cells))
