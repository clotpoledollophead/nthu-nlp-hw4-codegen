"""E53: cross-family co-training of three <=2B code models that learn from each other's verified answers.

Models (one per family): VerlTool GRPO-1.5B (Qwen2.5-Coder), Yi-Coder-1.5B (Yi), OpenCoder-1.5B (OpenCoder).
Each round (STaR-style, every round restarts from the base model):
  1. every model answers every task (bench21.py: same prompt, 1 greedy + 8 samples at T=1.0);
  2. answers to the 80 "fit" training tasks are run against those tasks' own asserts;
  3. each model is LoRA-trained on the reference solution plus up to 3 verified answers per fit task:
       co   - answers from the other two models first, then its own (learning from each other)
       self - its own answers only (control: is the gain from the peers, or from training at all?)
  4. evaluation on 51 tasks never trained on: 31 dev + 20 holdout (the V7 split), per model and as a 3-model vote.
Round 0 is the untrained models (their earlier bench21 runs).

  data  --round R --mode co|self           build outputs-28/data_r<R>_<mode>_<m>.jsonl from round R-1 answers
  train --round R --mode M --model m       LoRA-train, merge, save to /workspace/hf_cache/models/cotrain28/<mode>-r<R>-<m>-1.5b
  score --round R --mode M                 evaluation table (needs the round's bench21 runs)
LoRA is written out by hand (no peft in .venv5): rank 16, alpha 32, on all attention and MLP projections.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, math, os, random, shutil, time
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
O21, OUT = ROOT / "outputs-21", ROOT / "outputs-28"
SAVE = Path("/workspace/hf_cache/models/cotrain28")
ap = argparse.ArgumentParser()
ap.add_argument("cmd", choices=["data", "train", "score"])
ap.add_argument("--round", type=int, required=True)
ap.add_argument("--mode", choices=["co", "self"], required=True)
ap.add_argument("--model")
ap.add_argument("--per-task", type=int, default=3, help="verified answers per fit task, besides the reference")
ap.add_argument("--epochs", type=int, default=2)
ap.add_argument("--lr", type=float, default=1e-4)
args = ap.parse_args()

MODELS = {  # key: (base checkpoint, round-0 bench21 tag, needs trust_remote_code)
    "grpo": ("/workspace/hf_cache/models/acecoder-fsdp_agent-qwen_qwen2.5-coder-1.5b-instruct-grpo-69k-sys12-mtrl-d1fo-280-step",
             "verltool-acecoder-grpo-1.5b", False),
    "yi": ("01-ai/Yi-Coder-1.5B-Chat", "yi-coder-1.5b", False),
    "oc": ("infly/OpenCoder-1.5B-Instruct", "opencoder-1.5b", True),
}
SEED = 2026


def tag(m, rnd, mode):
    return MODELS[m][1] if rnd == 0 else f"cotrain28-{mode}-r{rnd}-{m}"


os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", str(OUT))
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
by_id = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}
FIT = [json.loads(l)["task_id"] for l in open(ROOT / "outputs-7/raw-7_coder-7b_fit.jsonl")]
HOLDOUT = [json.loads(l)["task_id"] for l in open(ROOT / "outputs-7/raw-7_coder-7b_holdout.jsonl")]
DEV = [r["task_id"] for r in g["dev_rows"]]
EVAL = DEV + HOLDOUT
assert not set(FIT) & set(EVAL)


def load_raw(t):
    return {r["task_id"]: r for r in map(json.loads, open(O21 / f"raw-21_{t}.jsonl"))}


def norm(code):
    return "\n".join(l.rstrip() for l in code.strip().splitlines())


if args.cmd == "data":
    rng = random.Random(SEED + args.round)
    prev = {m: load_raw(tag(m, args.round - 1, args.mode)) for m in MODELS}
    verified = {m: {} for m in MODELS}  # model -> task -> distinct passing codes
    for tid in FIT:
        r = by_id[tid]
        for m in MODELS:
            codes = list(dict.fromkeys(norm(g["clean_code"](a, r)) for a in prev[m][tid]["greedy"] + prev[m][tid]["samples"]))
            verified[m][tid] = [c for c in codes if c and g["passes_dev"](r, c)]
    for m in MODELS:
        rows, n_peer, n_own, gained = [], 0, 0, 0
        for tid in FIT:
            r = by_id[tid]
            gold = norm(r["code"].expandtabs(4))
            own = [c for c in verified[m][tid] if c != gold]
            peers = []
            if args.mode == "co":
                for o in MODELS:
                    if o != m:
                        peers += [c for c in verified[o][tid] if c != gold and c not in own]
                peers = list(dict.fromkeys(peers))
            rng.shuffle(own); rng.shuffle(peers)
            pick = (peers + own)[: args.per_task]
            n_peer += sum(c in peers for c in pick); n_own += sum(c in own for c in pick)
            gained += bool(peers) and not verified[m][tid]
            rows += [{"task_id": tid, "code": c} for c in [gold] + pick]
        p = OUT / f"data_r{args.round}_{args.mode}_{m}.jsonl"
        p.write_text("".join(json.dumps(x) + "\n" for x in rows))
        solved = sum(bool(v) for v in verified[m].values())
        print(f"{m}: solves {solved}/{len(FIT)} fit tasks; {len(rows)} examples = {len(FIT)} references + "
              f"{n_own} own + {n_peer} from peers; peers cover {gained} fit tasks it never solved", flush=True)

elif args.cmd == "train":
    import torch, torch.nn as nn
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from huggingface_hub import snapshot_download
    base, _, trust = MODELS[args.model]
    base_dir = Path(base) if base.startswith("/") else Path(snapshot_download(base, local_files_only=True))
    tok = AutoTokenizer.from_pretrained(base_dir, trust_remote_code=trust)
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(base_dir, dtype=torch.bfloat16, trust_remote_code=trust).to("cuda")
    torch.manual_seed(SEED)

    class LoRA(nn.Module):
        def __init__(self, lin, r=16, alpha=32):
            super().__init__()
            self.lin, self.scale = lin, alpha / r
            self.A = nn.Parameter(torch.randn(r, lin.in_features, device=lin.weight.device) / math.sqrt(lin.in_features))
            self.B = nn.Parameter(torch.zeros(lin.out_features, r, device=lin.weight.device))

        def forward(self, x):
            return self.lin(x) + (x.float() @ self.A.T @ self.B.T * self.scale).to(x.dtype)

    TARGETS = ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")
    model.requires_grad_(False)
    wrapped = []
    for name, mod in list(model.named_modules()):
        for child, sub in list(mod.named_children()):
            if child in TARGETS and isinstance(sub, nn.Linear):
                w = LoRA(sub); setattr(mod, child, w); wrapped.append((mod, child, w))
    params = [p for _, _, w in wrapped for p in (w.A, w.B)]
    print(f"{args.model}: LoRA on {len(wrapped)} layers, {sum(p.numel() for p in params):,} trainable parameters", flush=True)

    # Prompt = the inference prompt (bench21: system prompt + the 3 V3 few-shot examples); loss on the answer only.
    SYSTEM = ("Return only concise Python source. Define the requested function with its exact name. "
              "Include any required standard-library imports. Follow all rules and edge cases. "
              "Do not include a docstring, test or explanation.")
    SHOTS = random.Random(SEED).sample(g["train_rows"], 3)

    def chat(row):
        m = [{"role": "system", "content": SYSTEM}]
        for s in SHOTS:
            m += [{"role": "user", "content": s["prompt"]},
                  {"role": "assistant", "content": "```python\n" + s["code"].expandtabs(4).strip() + "\n```"}]
        return m + [{"role": "user", "content": row["prompt"]}]

    def example(x):
        msgs = chat(by_id[x["task_id"]])
        prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        full = tok.apply_chat_template(msgs + [{"role": "assistant", "content": "```python\n" + x["code"] + "\n```"}],
                                       tokenize=False)
        assert full.startswith(prompt), "chat template does not extend the generation prompt"
        p_ids = tok(prompt, add_special_tokens=False).input_ids
        a_ids = tok(full[len(prompt):], add_special_tokens=False).input_ids
        return (p_ids + a_ids)[:2048], ([-100] * len(p_ids) + a_ids)[:2048]

    data = [json.loads(l) for l in open(OUT / f"data_r{args.round}_{args.mode}_{args.model}.jsonl")]
    exs = [example(x) for x in data]
    BS, ACC = 4, 2
    steps = args.epochs * math.ceil(len(exs) / (BS * ACC))
    opt = torch.optim.AdamW(params, lr=args.lr, weight_decay=0.0)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / max(1, int(0.1 * steps))) *
                                              max(0.0, (steps - s) / steps))
    model.train(); model.gradient_checkpointing_enable(); model.enable_input_require_grads()
    t0, step = time.time(), 0
    for ep in range(args.epochs):
        order = list(range(len(exs))); random.Random(SEED + ep).shuffle(order)
        tot, n = 0.0, 0
        for b in range(0, len(order), BS):
            batch = [exs[i] for i in order[b:b + BS]]
            width = max(len(i) for i, _ in batch)
            ids = torch.full((len(batch), width), tok.pad_token_id); lab = torch.full((len(batch), width), -100)
            att = torch.zeros((len(batch), width), dtype=torch.long)
            for k, (i, l) in enumerate(batch):
                ids[k, :len(i)] = torch.tensor(i); lab[k, :len(l)] = torch.tensor(l); att[k, :len(i)] = 1
            loss = model(input_ids=ids.cuda(), attention_mask=att.cuda(), labels=lab.cuda()).loss
            (loss / ACC).backward(); tot += loss.item(); n += 1
            if n % ACC == 0 or b + BS >= len(order):
                torch.nn.utils.clip_grad_norm_(params, 1.0); opt.step(); sched.step(); opt.zero_grad(); step += 1
        print(f"{args.model} epoch {ep + 1}: mean loss {tot / n:.4f}", flush=True)
    # Merge W <- W + scale * B A and save a plain checkpoint (same architecture as the base model).
    with torch.no_grad():
        for mod, child, w in wrapped:
            w.lin.weight += (w.B.float() @ w.A.float() * w.scale).to(w.lin.weight.dtype)
            setattr(mod, child, w.lin)
    model.gradient_checkpointing_disable(); model.eval()
    out = SAVE / f"{args.mode}-r{args.round}-{args.model}-1.5b"
    out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(out)
    for f in base_dir.iterdir():  # tokenizer files (OpenCoder's tokenizer needs its .py file)
        if f.is_file() and not f.name.endswith((".safetensors", ".bin")) and f.name not in ("config.json",) \
                and not f.name.startswith("model.safetensors"):
            if not (out / f.name).exists() or f.name.startswith(("tokeniz", "special_tokens", "added_tokens")):
                shutil.copy(f, out / f.name)
    print(f"{args.model}: trained {step} steps in {(time.time() - t0) / 60:.1f} min -> {out}", flush=True)

else:  # score
    def evaluate(rnd, mode):
        raws = {m: load_raw(tag(m, rnd, mode)) for m in MODELS}
        res = {m: {"greedy": 0, "vote": 0, "cover": 0} for m in list(MODELS) + ["trio"]}
        dev = {m: 0 for m in res}
        for tid in EVAL:
            r = by_id[tid]
            inputs = g["assert_inputs"](r) or []
            per = {}
            for m in MODELS:
                texts = raws[m][tid]["greedy"] + raws[m][tid]["samples"]
                codes, outs = g["run_candidates"](dict(r, inputs=inputs), texts) if inputs else \
                    ([g["clean_code"](a, r) for a in texts], [[]] * len(texts))
                per[m] = (outs, [g["passes_dev"](r, c) for c in codes])
            groups = {m: [m] for m in MODELS}; groups["trio"] = list(MODELS)
            for name, ms in groups.items():
                outs = [per[m][0][0] for m in ms] + [o for m in ms for o in per[m][0][1:]]
                ok = [per[m][1][0] for m in ms] + [p for m in ms for p in per[m][1][1:]]
                w = g["vote"](outs)[0] if inputs else 0
                res[name]["greedy"] += ok[0]; res[name]["vote"] += ok[w]; res[name]["cover"] += any(ok)
                dev[name] += ok[w] and tid in DEV
        return res, dev

    lines = [f"E53 co-training, evaluated on {len(EVAL)} unseen tasks ({len(DEV)} dev + {len(HOLDOUT)} holdout)",
             f"{'round':>5s} {'mode':5s} " + " ".join(f"{m + ' g/v/cov':>16s}" for m in list(MODELS) + ["trio"])]
    for rnd, mode in [(0, "base")] + [(k, args.mode) for k in range(1, args.round + 1)]:
        res, dev = evaluate(rnd, args.mode)
        cells = " ".join(f"{res[m]['greedy']:4d}/{res[m]['vote']:2d}/{res[m]['cover']:2d}".rjust(16) for m in res)
        lines.append(f"{rnd:5d} {mode:5s} {cells}   trio dev {dev['trio']}/{len(DEV)}")
    text = "\n".join(lines)
    print(text)
    (OUT / f"score_{args.mode}_r{args.round}.log").write_text(text + "\n")
