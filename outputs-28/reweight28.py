"""E57: reweighting the training data for LoRA SFT of Qwen2.5-Coder-1.5B-Instruct.
Training data = the reference solutions of the 80 fit tasks (train.jsonl minus the 3 few-shot examples and the
20 holdout tasks; type-balanced holdout from split28.py: 7 collection, 7 math, 6 string); evaluation = the 51 unseen tasks (31 dev + 20 holdout), via bench21 (1 greedy + 8 samples).
Weightings (a task with weight w appears w times per epoch):
  uniform   every task once                                   (80 examples/epoch)
  uniform2  every task twice (same step count as 'type')      (160)
  type      string and math tasks x3, the rest x1            (160; V21 misses these types most often)
  hard      tasks the untrained model's own vote gets wrong x3, the rest x1
Same LoRA (r 16, alpha 32, all linear layers), lr 1e-4, 3 epochs, batch 4 x accumulation 2, seed 2026.
Subcommands: data | train --mode W | score
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, math, os, random, shutil, time
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
O21, OUT = ROOT / "outputs-21", ROOT / "outputs-28"
SAVE = Path("/workspace/hf_cache/models/reweight28even")
ap = argparse.ArgumentParser()
ap.add_argument("cmd", choices=["data", "train", "score"])
ap.add_argument("--round", type=int, default=0)
ap.add_argument("--mode", default="uniform")
ap.add_argument("--model")
ap.add_argument("--per-task", type=int, default=3, help="verified answers per fit task, besides the reference")
ap.add_argument("--epochs", type=int, default=3)
ap.add_argument("--lr", type=float, default=1e-4)
args = ap.parse_args()

MODELS = {"q15": ("Qwen/Qwen2.5-Coder-1.5B-Instruct", "qwen2.5-coder-1.5b", False)}
WEIGHTINGS = ["uniform", "uniform2", "type", "hard"]
SEED = 2026


def tag(w):
    return "qwen2.5-coder-1.5b" if w == "base" else f"reweight28even-{w}-q15"


os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", str(OUT))
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
by_id = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}
_split = json.loads((ROOT / "outputs-28/split28_even.json").read_text())  # type-balanced holdout (split28.py)
FIT, HOLDOUT = _split["fit"], _split["holdout"]
DEV = [r["task_id"] for r in g["dev_rows"]]
EVAL = DEV + HOLDOUT
assert not set(FIT) & set(EVAL)


def load_raw(t):
    return {r["task_id"]: r for r in map(json.loads, open(O21 / f"raw-21_{t}.jsonl"))}


def norm(code):
    return "\n".join(l.rstrip() for l in code.strip().splitlines())


RULES = [("string", r"\bstring|\bchar|\bword|substring|regex|vowel|letter|uppercase|lowercase|sentence|text\b"),
         ("collection", r"\blist|tuple|dictionar|\barray|element|\bsort|\bmatri|\bset\b|sublist"),
         ("math", r"number|\bsum\b|prime|digit|factorial|divisor|area|volume|perimeter|square|cube|integer|"
                  r"\bodd\b|\beven\b|power|binomial|series|triangle|circle|angle")]


def kind(tid):
    import re
    s = by_id[tid]["prompt"].lower().split("your code should")[0]
    return next((k for k, p in RULES if re.search(p, s)), "other")


if args.cmd == "data":
    base = json.loads((O21 / f"results-21_{tag('base')}.json").read_text())["per_task"]
    wrong = {t for t in FIT if not base[t]["passed"][base[t]["winner"]]}
    print(f"types on the 80 fit tasks: {dict(__import__('collections').Counter(kind(t) for t in FIT))}; "
          f"untrained model's vote wrong on {len(wrong)}", flush=True)
    for w in WEIGHTINGS:
        rows = []
        for tid in FIT:
            k = {"uniform": 1, "uniform2": 2, "type": 3 if kind(tid) in ("string", "math") else 1,
                 "hard": 3 if tid in wrong else 1}[w]
            rows += [{"task_id": tid, "code": norm(by_id[tid]["code"].expandtabs(4))}] * k
        (OUT / f"data_rweven_{w}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
        print(f"{w}: {len(rows)} examples per epoch", flush=True)
    # E59 multi-LoRA experts: one adapter per type, trained only on that type's tasks ('other' joins collection),
    # repeated to about 80 examples per epoch so every expert gets as many steps as 'uniform'.
    for k in ("string", "collection", "math"):
        sub = [t for t in FIT if (kind(t) if kind(t) != "other" else "collection") == k]
        rep = max(1, round(80 / len(sub)))
        rows = [{"task_id": t, "code": norm(by_id[t]["code"].expandtabs(4))} for t in sub] * rep
        (OUT / f"data_rweven_x-{k}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
        print(f"x-{k}: {len(sub)} tasks x{rep} = {len(rows)} examples per epoch", flush=True)

elif args.cmd == "train":
    import torch, torch.nn as nn
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from huggingface_hub import snapshot_download
    base, _, trust = MODELS["q15"]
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
    print(f"{args.mode}: LoRA on {len(wrapped)} layers, {sum(p.numel() for p in params):,} trainable parameters", flush=True)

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

    data = [json.loads(l) for l in open(OUT / f"data_rweven_{args.mode}.jsonl")]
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
        print(f"{args.mode} epoch {ep + 1}: mean loss {tot / n:.4f}", flush=True)
    # Merge W <- W + scale * B A and save a plain checkpoint (same architecture as the base model).
    with torch.no_grad():
        for mod, child, w in wrapped:
            w.lin.weight += (w.B.float() @ w.A.float() * w.scale).to(w.lin.weight.dtype)
            setattr(mod, child, w.lin)
    model.gradient_checkpointing_disable(); model.eval()
    out = SAVE / f"{args.mode}-q15-1.5b"
    out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(out)
    for f in base_dir.iterdir():  # tokenizer files (OpenCoder's tokenizer needs its .py file)
        if f.is_file() and not f.name.endswith((".safetensors", ".bin")) and f.name not in ("config.json",) \
                and not f.name.startswith("model.safetensors"):
            if not (out / f.name).exists() or f.name.startswith(("tokeniz", "special_tokens", "added_tokens")):
                shutil.copy(f, out / f.name)
    print(f"{args.mode}: trained {step} steps in {(time.time() - t0) / 60:.1f} min -> {out}", flush=True)

else:  # score
    res = []
    for w in ["base"] + WEIGHTINGS:
        p = O21 / f"raw-21_{tag(w)}.jsonl"
        if not p.exists():
            continue
        raw = {r["task_id"]: r for r in map(json.loads, open(p))}
        c = {"greedy": 0, "vote": 0, "cover": 0, "dev": 0, "pass1": 0.0}
        bykind = __import__("collections").Counter()
        for tid in EVAL:
            r = by_id[tid]; inputs = g["assert_inputs"](r) or []
            texts = raw[tid]["greedy"] + raw[tid]["samples"]
            codes, outs = g["run_candidates"](dict(r, inputs=inputs), texts) if inputs else \
                ([g["clean_code"](a, r) for a in texts], [[]] * len(texts))
            ok = [g["passes_dev"](r, x) for x in codes]
            v = g["vote"](outs)[0] if inputs else 0
            c["greedy"] += ok[0]; c["vote"] += ok[v]; c["cover"] += any(ok); c["dev"] += ok[v] and tid in DEV
            c["pass1"] += sum(ok[1:]) / max(1, len(ok) - 1); bykind[kind(tid)] += ok[v]
        res.append((w, c, bykind))
    n = __import__("collections").Counter(kind(t) for t in EVAL)
    lines = [f"E57 reweighting, Qwen2.5-Coder-1.5B-Instruct, {len(EVAL)} unseen tasks ({len(DEV)} dev + 20 holdout)",
             f"{'weighting':10s} greedy vote cover  dev  pass@1(samples)  vote by type " +
             " ".join(f"{k}/{n[k]}" for k in ("string", "math", "collection", "other"))]
    for w, c, bk in res:
        lines.append(f"{w:10s} {c['greedy']:6d} {c['vote']:4d} {c['cover']:5d} {c['dev']:4d}  "
                     f"{100 * c['pass1'] / len(EVAL):14.1f}%  " +
                     "  ".join(f"{bk[k]:>{len(k) + 3}d}" for k in ("string", "math", "collection", "other")))
    print("\n".join(lines)); (OUT / "reweight28_even.log").write_text("\n".join(lines) + "\n")
