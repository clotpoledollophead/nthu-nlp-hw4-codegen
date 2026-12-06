"""E58: word-by-word fusion of models with different tokenizers (in the style of Cool-Fusion, Liu et al. 2024).

One answer per task is written jointly by a group of models. At every step:
  1. each model greedily continues the shared text until the end of its next word (or line, --unit line);
  2. every model scores every proposed piece as text: log P_m(G + piece) - log P_m(G), each model using its own
     tokenizer on its own prompt + the shared text G (so different tokenizers are compared on the same string);
     an end-of-answer proposal is scored by the model's end-of-turn probability;
  3. the piece with the highest mean score over the models is appended to G.
Stops at the closing ``` fence, at end-of-answer, or after MAX_CHARS characters.
Prompt: the bench21/V21 prompt (base system prompt + the 3 V3 few-shot examples). Inference only.

  gen   --group big|small [--unit word|line] [--limit N]   -> outputs-29/raw-29_fuse-<group>-<unit>.jsonl
  score --group big|small [--unit word|line]               -> outputs-29/fuse29_<group>_<unit>.log
Groups: big = Seed-Coder-8B (GPU 0) + Qwen2.5-Coder-7B (GPU 1), V21's two models;
        small = VerlTool AceCoder-GRPO-1.5B + Yi-Coder-1.5B + OpenCoder-1.5B (three families).
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, math, os, random, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); O21 = ROOT / "outputs-21"; OUT = ROOT / "outputs-29"
ap = argparse.ArgumentParser()
ap.add_argument("cmd", choices=["gen", "score"])
ap.add_argument("--group", choices=["big", "small"], required=True)
ap.add_argument("--unit", choices=["word", "line"], default="word")
ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--raw", help="output file instead of the default (smoke tests)")
args = ap.parse_args()

os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", str(OUT))
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)

SEED = 2026
SYSTEM = ("Return only concise Python source. Define the requested function with its exact name. "
          "Include any required standard-library imports. Follow all rules and edge cases. "
          "Do not include a docstring, test or explanation.")
SHOTS = random.Random(SEED).sample(g["train_rows"], 3)
shot_ids = {s["task_id"] for s in SHOTS}
rows = [dict(r, split="dev") for r in g["dev_rows"]] + \
       [dict(r, split="train") for r in g["train_rows"] if r["task_id"] not in shot_ids]
GROUPS = {  # name, path, trust_remote_code, device, bench21 tag of its own (unfused) candidates
    "big": [("seed", "/workspace/hf_cache/models/Seed-Coder-8B-Instruct", False, "cuda:0", None),
            ("c7", "Qwen/Qwen2.5-Coder-7B-Instruct", False, "cuda:1", None)],
    "small": [("grpo", "/workspace/hf_cache/models/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step",
               False, "cuda:0", "verltool-acecoder-grpo-1.5b"),
              ("yi", "01-ai/Yi-Coder-1.5B-Chat", False, "cuda:0", "yi-coder-1.5b"),
              ("oc", "infly/OpenCoder-1.5B-Instruct", True, "cuda:0", "opencoder-1.5b")],
}
RAW = Path(args.raw) if args.raw else OUT / f"raw-29_fuse-{args.group}-{args.unit}.jsonl"
MAX_CHARS, MAX_PIECE_TOKENS = 2500, 24


def chat(row):
    m = [{"role": "system", "content": SYSTEM}]
    for s in SHOTS:
        m += [{"role": "user", "content": s["prompt"]},
              {"role": "assistant", "content": "```python\n" + s["code"].expandtabs(4).strip() + "\n```"}]
    return m + [{"role": "user", "content": row["prompt"]}]


def finished(G):
    """The answer is complete once a code fence has been opened and closed."""
    i = G.find("```")
    return i >= 0 and G.find("```", i + 3) >= 0


def cut(new):
    """The first unit of the new text: up to the end of the first word (whitespace before it included), or the
    first line including its newline."""
    if args.unit == "line":
        j = new.find("\n")
        return new[:j + 1] if j >= 0 else None
    k = 0
    while k < len(new) and new[k].isspace():
        k += 1
    for j in range(k, len(new)):
        if new[j].isspace():
            return new[:j]
    return None


if args.cmd == "gen":
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria
    from huggingface_hub import snapshot_download

    class Model:
        def __init__(self, name, path, trust, dev):
            p = path if path.startswith("/") else snapshot_download(path, local_files_only=True)
            self.name, self.dev = name, dev
            self.tok = AutoTokenizer.from_pretrained(p, trust_remote_code=trust)
            self.m = AutoModelForCausalLM.from_pretrained(p, dtype=torch.bfloat16, trust_remote_code=trust).to(dev)
            self.m.eval(); self.m.requires_grad_(False)
            n = sum(x.numel() for x in self.m.parameters())
            gc = self.m.generation_config.eos_token_id
            eos = list(gc) if isinstance(gc, (list, tuple)) else [gc if gc is not None else self.tok.eos_token_id]
            for t in ("<|im_end|>", "<|EOT|>", "<|endoftext|>", "<|end_of_text|>", "<|eot_id|>"):
                tid = self.tok.convert_tokens_to_ids(t)
                if isinstance(tid, int) and tid != self.tok.unk_token_id:
                    eos.append(tid)
            self.eos = sorted({e for e in eos if e is not None})
            self.pad = self.tok.pad_token_id if self.tok.pad_token_id is not None else self.eos[0]
            print(f"{name}: {p} {n:,} params on {dev}, eos {self.eos}", flush=True)

        def set_prompt(self, row):
            self.prompt = self.tok.apply_chat_template(chat(row), tokenize=False, add_generation_prompt=True)

        def ids(self, G):
            return self.tok(self.prompt + G, add_special_tokens=False).input_ids

        @torch.inference_mode()
        def propose(self, G):
            """(piece, is_end): this model's greedy continuation of G up to the end of the next unit."""
            inp = self.ids(G)
            tok, n0 = self.tok, len(inp)
            prefix = tok.decode(inp)

            class Stop(StoppingCriteria):
                def __call__(s, input_ids, scores, **kw):
                    new = tok.decode(input_ids[0, n0:])
                    return torch.tensor([cut(new) is not None or finished(G + new)], device=input_ids.device)

            out = self.m.generate(input_ids=torch.tensor([inp], device=self.dev), max_new_tokens=MAX_PIECE_TOKENS,
                                  do_sample=False, eos_token_id=self.eos, pad_token_id=self.pad,
                                  stopping_criteria=[Stop()])[0].tolist()
            new_ids = out[n0:]
            end = next((i for i, t in enumerate(new_ids) if t in self.eos), None)
            if end is not None:
                new_ids = new_ids[:end]
            full = tok.decode(inp + new_ids)
            new = full[len(prefix):] if full.startswith(prefix) else tok.decode(new_ids)
            piece = cut(new)
            if piece is None or piece == "":
                if new.strip() == "" and end is not None:
                    return "", True
                piece = new  # no unit boundary within the token budget (or the fence closed): take it all
            return piece, False

        @torch.inference_mode()
        def score(self, G, pieces):
            """log P(G + piece) - log P(G) under this model for every piece; end proposals get log P(end | G)."""
            base = self.ids(G)
            seqs = [base] + [self.ids(G + p) for p, end in pieces if not end]
            L = max(map(len, seqs))
            x = torch.full((len(seqs), L), self.pad, device=self.dev)
            att = torch.zeros((len(seqs), L), dtype=torch.long, device=self.dev)
            for i, s in enumerate(seqs):
                x[i, :len(s)] = torch.tensor(s); att[i, :len(s)] = 1
            logits = self.m(input_ids=x, attention_mask=att).logits.float()
            lp = torch.log_softmax(logits, -1)
            tok_lp = [[0.0] + [lp[i, j - 1, s[j]].item() for j in range(1, len(s))] for i, s in enumerate(seqs)]
            base_cum = [0.0]
            for v in tok_lp[0]:
                base_cum.append(base_cum[-1] + v)
            end_lp = torch.logsumexp(lp[0, len(base) - 1, self.eos], 0).item()
            res, k = [], 1
            for p, end in pieces:
                if end:
                    res.append(end_lp); continue
                s = seqs[k]; c = 0
                while c < min(len(s), len(base)) and s[c] == base[c]:
                    c += 1
                res.append(sum(tok_lp[k][c:]) - (base_cum[len(base)] - base_cum[c]))
                k += 1
            return res

    models = [Model(n, p, t, d) for n, p, t, d, _ in GROUPS[args.group]]
    pool = ThreadPoolExecutor(len(models))
    done = {json.loads(l)["task_id"] for l in open(RAW)} if RAW.exists() else set()
    todo = [r for r in rows if r["task_id"] not in done][: args.limit or None]
    t0 = time.time()
    with open(RAW, "a") as log:
        for n_task, r in enumerate(todo):
            for m in models:
                m.set_prompt(r)
            G, steps, agree, wins = "", 0, 0, {m.name: 0 for m in models}
            while not finished(G) and len(G) < MAX_CHARS:
                props = list(pool.map(lambda m: m.propose(G), models))
                pieces = list(dict.fromkeys(props))
                if len(pieces) == 1:
                    best = pieces[0]; agree += 1
                else:
                    sc = list(pool.map(lambda m: m.score(G, pieces), models))
                    mean = [sum(s[i] for s in sc) / len(sc) for i in range(len(pieces))]
                    best = pieces[max(range(len(pieces)), key=lambda i: mean[i])]
                for m, p in zip(models, props):
                    wins[m.name] += p == best
                steps += 1
                if best[1] or best[0] == "":
                    break
                G += best[0]
            log.write(json.dumps({"task_id": r["task_id"], "greedy": [G], "samples": [], "steps": steps,
                                  "agree": agree, "wins": wins}) + "\n"); log.flush()
            el = (time.time() - t0) / 60
            print(f"[{n_task + 1}/{len(todo)}] {r['task_id']} steps {steps} agree {agree} wins {wins} "
                  f"| {el:.1f} min, eta {el / (n_task + 1) * (len(todo) - n_task - 1):.0f} min", flush=True)

else:  # score
    from collections import Counter
    fused = {x["task_id"]: x for x in map(json.loads, open(RAW))}
    by_id = {r["task_id"]: r for r in rows}

    def run(r, texts):
        """canonical output string (None if it failed) and pass/fail for each text."""
        inputs = g["assert_inputs"](r) or []
        codes, outs = g["run_candidates"](dict(r, inputs=inputs), texts) if inputs else \
            ([g["clean_code"](a, r) for a in texts], [None] * len(texts))
        return ([json.dumps(g["canonical"](o), sort_keys=True) if o else None for o in outs],
                [g["passes_dev"](r, c) for c in codes], bool(inputs))

    def vote(outs, inputs):
        """index of the winner: largest output group, ties to the earliest candidate (the V21 rule)."""
        if not inputs:
            return 0
        cnt = Counter(o for o in outs if o is not None)
        if not cnt:
            return 0
        first = {}
        for j, o in enumerate(outs):
            if o is not None:
                first.setdefault(o, j)
        return first[max(cnt, key=lambda o: (cnt[o], -first[o]))]

    tids = [t for t in by_id if t in fused]
    res = Counter(); dev = Counter(); fixes = Counter()
    names = [n for n, *_ in GROUPS[args.group]]
    if args.group == "big":
        ev = json.loads((ROOT / "outputs-26/ev26.json").read_text())
    else:
        raws = {n: {x["task_id"]: x for x in map(json.loads, open(O21 / f"raw-21_{tag}.jsonl"))}
                for n, *_, tag in GROUPS["small"]}
    for t in tids:
        r = by_id[t]
        fo, fok, inputs = run(r, fused[t]["greedy"])
        if args.group == "big":
            e = ev[t]; outs, ok = list(e["out"]), list(e["ok"])  # Seed greedy, 7B greedy, 8 Seed, then 7B samples
            greedy_ok = {"seed": ok[0], "c7": ok[1]}
        else:
            texts = [raws[n][t]["greedy"][0] for n in names] + [s for n in names for s in raws[n][t]["samples"]]
            outs, ok, _ = run(r, texts)
            greedy_ok = {n: ok[i] for i, n in enumerate(names)}
        group_vote = ok[vote(outs, inputs)]
        with_fused = ([fok[0]] + ok)[vote([fo[0]] + outs, inputs)]
        fused_tiebreak = (ok + [fok[0]])[vote(outs + [fo[0]], inputs)]
        cells = {"fused answer alone": fok[0], **{f"{n} greedy alone": v for n, v in greedy_ok.items()},
                 "group vote (no fusion)": group_vote, "group vote + fused answer first": with_fused,
                 "group vote + fused answer last": fused_tiebreak,
                 "fused right, every group greedy wrong": fok[0] and not any(greedy_ok.values()),
                 "fused right, no group candidate right": fok[0] and not any(ok)}
        for k, v in cells.items():
            res[k] += v; dev[k] += v and r["split"] == "dev"
    steps = [fused[t]["steps"] for t in tids]; agree = [fused[t]["agree"] for t in tids]
    wins = Counter(); [wins.update(fused[t]["wins"]) for t in tids]
    lines = [f"E58 word-by-word fusion, group {args.group} ({' + '.join(names)}), unit {args.unit}, {len(tids)} tasks "
             f"(dev {sum(by_id[t]['split'] == 'dev' for t in tids)})",
             f"steps per answer {sum(steps) / len(tids):.1f}; all models proposed the same piece in "
             f"{100 * sum(agree) / max(1, sum(steps)):.0f}% of steps; chosen piece was each model's own: "
             + ", ".join(f"{n} {100 * wins[n] / max(1, sum(steps)):.0f}%" for n in names)]
    for k in res:
        lines.append(f"  {k:40s} {res[k]:4d}   dev {dev[k]}")
    print("\n".join(lines))
    (OUT / f"fuse29_{args.group}_{args.unit}.log").write_text("\n".join(lines) + "\n")
