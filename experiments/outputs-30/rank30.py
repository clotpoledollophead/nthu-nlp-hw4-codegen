"""E71: LoRA rank sweep on Qwen2.5-Coder-1.5B-Instruct (the small trainable model).
Same data, prompt, schedule and evaluation as E60's "lora" (r 16, alpha 32, lr 1e-4, all linear layers, 3 epochs,
the 80 fit tasks of the type-balanced split, evaluation on the 51 unseen tasks), only the rank changes:
r in {1, 2, 4, 8, 16, 32, 64, 128, 256} with alpha = 2r (constant scale alpha/r = 2); with --rslora, alpha = 8 and
the rank-stabilised scale alpha/sqrt(r) (Kalajdzievski 2023), which equals 2 at r = 16 and shrinks as 1/sqrt(r).
  train --rank R [--rslora]   -> /workspace/hf_cache/models/rank30/r<R>[-rs]-q15-1.5b
  score                       -> outputs-30/rank30.log (two sample sets per model: seed 2026 and sample seed 1)
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, math, os, random, shutil, time
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); O21 = ROOT / "outputs-21"; O28 = ROOT / "outputs-28"
OUT = ROOT / "outputs-30"; SAVE = Path("/workspace/hf_cache/models/rank30")
BASE = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
RANKS = [1, 2, 4, 8, 16, 32, 64, 128, 256]
TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
SEED = 2026
LR = 1e-4

ap = argparse.ArgumentParser()
ap.add_argument("cmd", choices=["train", "score"])
ap.add_argument("--rank", type=int)
ap.add_argument("--rslora", action="store_true")
ap.add_argument("--epochs", type=int, default=3)
ap.add_argument("--smoke", type=int, default=0, help="stop after this many optimizer steps and do not save")
args = ap.parse_args()

os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", str(OUT))
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
by_id = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}
DEV = [r["task_id"] for r in g["dev_rows"]]
EVAL = DEV + json.loads((O28 / "split28_even.json").read_text())["holdout"]


def name(r, rs):
    return f"r{r}" + ("-rs" if rs else "")


def tag(r, rs=False):
    return f"rank30-{name(r, rs)}-q15"


def out_dir(r, rs=False):
    return SAVE / f"{name(r, rs)}-q15-1.5b"


if args.cmd == "train":
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from huggingface_hub import snapshot_download
    import peft

    start = Path(snapshot_download(BASE, local_files_only=True))
    tok = AutoTokenizer.from_pretrained(start)
    model = AutoModelForCausalLM.from_pretrained(start, dtype=torch.bfloat16).to("cuda")
    torch.manual_seed(SEED)
    R = args.rank
    alpha = 8 if args.rslora else 2 * R
    net = peft.get_peft_model(model, peft.LoraConfig(r=R, lora_alpha=alpha, lora_dropout=0.0, target_modules=TARGETS,
                                                     use_rslora=args.rslora))
    for n, p in net.named_parameters():  # train the adapters in fp32
        if p.requires_grad:
            p.data = p.data.float()
    params = [p for p in net.parameters() if p.requires_grad]
    groups = [{"params": params, "lr": LR}]
    lr = LR
    n_train = sum(p.numel() for p in params)
    print(f"{name(R, args.rslora)}: LoRA r {R}, alpha {alpha:g}, {n_train:,} trainable parameters, lr {lr}", flush=True)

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
        assert full.startswith(prompt)
        p_ids = tok(prompt, add_special_tokens=False).input_ids
        a_ids = tok(full[len(prompt):], add_special_tokens=False).input_ids
        return (p_ids + a_ids)[:2048], ([-100] * len(p_ids) + a_ids)[:2048]

    exs = [example(json.loads(l)) for l in open(O28 / "data_rweven_uniform.jsonl")]
    BS, ACC = 4, 2
    steps = args.epochs * math.ceil(len(exs) / (BS * ACC))
    opt = torch.optim.AdamW(groups, weight_decay=0.0)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / max(1, int(0.1 * steps))) *
                                              max(0.0, (steps - s) / steps))
    net.train(); model.gradient_checkpointing_enable(); model.enable_input_require_grads()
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
            with torch.autocast("cuda", dtype=torch.bfloat16):
                loss = net(input_ids=ids.cuda(), attention_mask=att.cuda(), labels=lab.cuda()).loss
            (loss / ACC).backward(); tot += loss.item(); n += 1
            if n % ACC == 0 or b + BS >= len(order):
                torch.nn.utils.clip_grad_norm_(params, 1.0); opt.step(); sched.step(); step += 1
                opt.zero_grad()
                if args.smoke and step >= args.smoke:
                    break
        print(f"{name(R, args.rslora)} epoch {ep + 1}: mean loss {tot / n:.4f}", flush=True)
        if args.smoke and step >= args.smoke:
            break
    model.gradient_checkpointing_disable(); net.eval()
    merged = net.merge_and_unload()
    merged = merged.to(torch.bfloat16)
    if args.smoke:
        with torch.no_grad():
            x = tok("def add(a, b):", return_tensors="pt").to("cuda")
            print("smoke ok: merged forward", tuple(merged(**x).logits.shape), flush=True)
        raise SystemExit
    out = out_dir(R, args.rslora); out.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(out)
    for f in Path(start).iterdir():
        if f.is_file() and not f.name.endswith((".safetensors", ".bin")) and f.name != "config.json" \
                and not f.name.startswith("model.safetensors"):
            shutil.copy(f, out / f.name)
    print(f"{name(R, args.rslora)}: {step} steps in {(time.time() - t0) / 60:.1f} min, last epoch loss {tot / n:.4f} -> {out}",
          flush=True)

else:  # score: greedy, vote, coverage, pass@1 on the 51 unseen tasks; vote averaged over the two sample sets
    from collections import Counter

    def vote(outs, inputs):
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

    def score(t1, t2):
        sets = [{x["task_id"]: x for x in map(json.loads, open(O21 / f"raw-21_{t}.jsonl"))} for t in (t1, t2)]
        c = Counter(); p1 = 0.0
        for t in EVAL:
            r = by_id[t]; inputs = g["assert_inputs"](r) or []
            for k, raw in enumerate(sets):
                texts = raw[t]["greedy"] + raw[t]["samples"]
                codes, outs = g["run_candidates"](dict(r, inputs=inputs), texts) if inputs else \
                    ([g["clean_code"](a, r) for a in texts], [[]] * len(texts))
                ok = [g["passes_dev"](r, x) for x in codes]
                w = vote([json.dumps(g["canonical"](o), sort_keys=True) if o else None for o in outs], bool(inputs))
                c["greedy"] += ok[0] if k == 0 else 0; c["vote"] += ok[w] / 2; c["cover"] += any(ok) / 2
                c["dev"] += (ok[w] and t in DEV) / 2; p1 += sum(ok[1:]) / max(1, len(ok) - 1) / 2
        return c, p1

    lines = [f"E71 LoRA rank sweep, Qwen2.5-Coder-1.5B, {len(EVAL)} unseen tasks; vote/cover/dev = mean of 2 sample sets",
             f"{'model':22s} {'loss':>6s} {'greedy':>6s} {'vote':>5s} {'cover':>6s} {'dev':>5s} {'pass@1':>7s}"]
    rows = [("base (no training)", "qwen2.5-coder-1.5b", "qwen2.5-coder-1.5b-T1.0-s1", None)]
    for rs in (False, True):
        for r in RANKS:
            rows.append((f"LoRA {name(r, rs)}", tag(r, rs), tag(r, rs) + "-s1", OUT / f"{tag(r, rs)}.train.log"))
    for label, t1, t2, logp in rows:
        if not all((O21 / f"results-21_{t}.json").exists() for t in (t1, t2)):
            continue
        loss = "-"
        if logp and logp.exists():
            ep = [l for l in logp.read_text().splitlines() if " epoch " in l]
            loss = ep[-1].split()[-1] if ep else "-"
        c, p1 = score(t1, t2)
        lines.append(f"{label:22s} {loss:>6s} {c['greedy']:6d} {c['vote']:5.1f} {c['cover']:6.1f} {c['dev']:5.1f} "
                     f"{100 * p1 / len(EVAL):6.1f}%")
    print("\n".join(lines))
    (OUT / "rank30.log").write_text("\n".join(lines) + "\n")
