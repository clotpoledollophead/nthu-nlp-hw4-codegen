"""E60: PEFT methods compared on one model (Qwen2.5-Coder-1.5B-Instruct), single and stacked.

Same data, prompt and evaluation as E57 'uniform': the reference solutions of the 80 fit tasks of the
type-balanced split (outputs-28/data_rweven_uniform.jsonl), loss on the answer only, 3 epochs, batch 4 x accumulation
2, linear warm-up/decay, seed 2026; evaluation = bench21 on the 51 unseen tasks (31 dev + 20 holdout).
Every method is merged into the weights afterwards, so bench21 loads a plain checkpoint.

Single methods (peft 0.22 unless noted; targets = all linear layers unless noted):
  lora      r 16, alpha 32                        lr 1e-4  (peft version of E57's hand-written LoRA)
  rslora    same, scale alpha/sqrt(r)             lr 1e-4
  dora      same + learned magnitude (DoRA)       lr 1e-4
  pissa     same, initialised from the top singular vectors of W (PiSSA)   lr 1e-4
  loraplus  same, B matrices at 16x the learning rate (LoRA+)              lr 1e-4 / 1.6e-3
  loha      Hadamard-product low rank, r 16       lr 3e-4
  lokr      Kronecker-product low rank, r 16      lr 3e-4
  adalora   adaptive rank, 24 -> 16 on average    lr 1e-4
  oft       orthogonal fine-tuning, block 32      lr 1e-4
  vera      shared frozen random matrices + trained vectors, r 256         lr 3e-3
  ia3       learned scaling of k, v and the MLP down-projection input      lr 3e-3
  bitfit    biases only (hand-written; Qwen2 has q/k/v biases)            lr 1e-3
  full      E63: full fine-tuning, every weight (fp32 weights, Adafactor, bf16 autocast)   lr 1e-5
  full-lo   same                                                                         lr 3e-6
Two methods on one model:
  lora+bitfit   LoRA and all biases trained together                       lr 1e-4
  lora>ia3      LoRA first (merged), then IA3 trained on top                (lr as above)
  ia3>lora      IA3 first (merged), then LoRA on top

  train --method M        -> /workspace/hf_cache/models/peft29/<M>-q15-1.5b
  score                   -> outputs-29/peft29.log
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, math, os, random, shutil, time
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); O21 = ROOT / "outputs-21"; O28 = ROOT / "outputs-28"
OUT = ROOT / "outputs-29"; SAVE = Path("/workspace/hf_cache/models/peft29")
BASE = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
LR = {"lora": 1e-4, "rslora": 1e-4, "dora": 1e-4, "pissa": 1e-4, "loraplus": 1e-4, "loha": 3e-4, "lokr": 3e-4,
      "adalora": 1e-4, "oft": 1e-4, "vera": 3e-3, "ia3": 3e-3, "bitfit": 1e-3, "lora+bitfit": 1e-4,
      "full": 1e-5, "full-lo": 3e-6}
METHODS = list(LR) + ["lora>ia3", "ia3>lora"]
TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
SEED = 2026

ap = argparse.ArgumentParser()
ap.add_argument("cmd", choices=["train", "score"])
ap.add_argument("--method", choices=METHODS)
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


def tag(m):
    return {"base": "qwen2.5-coder-1.5b", "hand-lora (E57)": "reweight28even-uniform-q15"}.get(
        m, "peft29-" + m.replace(">", "-then-").replace("+", "-plus-") + "-q15")


def out_dir(m):
    return SAVE / (m.replace(">", "-then-").replace("+", "-plus-") + "-q15-1.5b")


if args.cmd == "train":
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from huggingface_hub import snapshot_download
    import peft

    stages = args.method.split(">")
    if len(stages) == 2:
        first = out_dir(stages[0])
        assert (first / "model.safetensors").exists(), f"stage 1 ({stages[0]}) must be trained first"
        start, method = first, stages[1]
    else:
        start, method = Path(snapshot_download(BASE, local_files_only=True)), stages[0]
    tok = AutoTokenizer.from_pretrained(start)
    model = AutoModelForCausalLM.from_pretrained(start, dtype=torch.bfloat16).to("cuda")
    torch.manual_seed(SEED)

    if method in ("full", "full-lo"):  # E63: every weight; fp32 master weights, Adafactor keeps the memory low
        model = model.float(); model.requires_grad_(True)
        params = list(model.parameters()); net = model
    elif method == "bitfit":
        model.requires_grad_(False)
        params = [p for n, p in model.named_parameters() if n.endswith(".bias")]
        for p in params:
            p.data = p.data.float(); p.requires_grad_(True)
        net = model
    else:
        lora_kw = dict(r=16, lora_alpha=32, lora_dropout=0.0, target_modules=TARGETS)
        cfg = {
            "lora": lambda: peft.LoraConfig(**lora_kw),
            "rslora": lambda: peft.LoraConfig(**lora_kw, use_rslora=True),
            "dora": lambda: peft.LoraConfig(**lora_kw, use_dora=True),
            "pissa": lambda: peft.LoraConfig(**lora_kw, init_lora_weights="pissa_niter_4"),
            "loraplus": lambda: peft.LoraConfig(**lora_kw),
            "lora+bitfit": lambda: peft.LoraConfig(**lora_kw, bias="all"),
            "loha": lambda: peft.LoHaConfig(r=16, alpha=32, target_modules=TARGETS),
            "lokr": lambda: peft.LoKrConfig(r=16, alpha=32, target_modules=TARGETS),
            "adalora": lambda: peft.AdaLoraConfig(init_r=24, target_r=16, lora_alpha=32, target_modules=TARGETS,
                                                  total_step=TOTAL, tinit=int(0.1 * TOTAL), tfinal=int(0.3 * TOTAL),
                                                  deltaT=2),
            "oft": lambda: peft.OFTConfig(r=0, oft_block_size=32, target_modules=TARGETS),
            "vera": lambda: peft.VeraConfig(r=256, target_modules=TARGETS, projection_prng_key=SEED),
            "ia3": lambda: peft.IA3Config(target_modules=["k_proj", "v_proj", "down_proj"],
                                          feedforward_modules=["down_proj"]),
        }[method]
        data_n = sum(1 for _ in open(O28 / "data_rweven_uniform.jsonl"))
        TOTAL = args.epochs * math.ceil(data_n / 8)
        net = peft.get_peft_model(model, cfg())
        for n, p in net.named_parameters():  # train the adapters in fp32
            if p.requires_grad:
                p.data = p.data.float()
        params = [p for p in net.parameters() if p.requires_grad]
    lr = LR[method]
    if method == "loraplus":
        groups = [{"params": [p for n, p in net.named_parameters() if p.requires_grad and "lora_B" in n], "lr": lr * 16},
                  {"params": [p for n, p in net.named_parameters() if p.requires_grad and "lora_B" not in n], "lr": lr}]
    else:
        groups = [{"params": params, "lr": lr}]
    n_train = sum(p.numel() for p in params)
    print(f"{args.method} (training {method} on {start.name}): {n_train:,} trainable parameters, lr {lr}", flush=True)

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
    if method in ("full", "full-lo"):
        from transformers.optimization import Adafactor
        opt = Adafactor(params, lr=lr, scale_parameter=False, relative_step=False, warmup_init=False, weight_decay=0.0)
    else:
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
                if method == "adalora":  # needs the gradients: before zero_grad
                    net.base_model.update_and_allocate(step)
                opt.zero_grad()
                if args.smoke and step >= args.smoke:
                    break
        print(f"{args.method} epoch {ep + 1}: mean loss {tot / n:.4f}", flush=True)
        if args.smoke and step >= args.smoke:
            break
    model.gradient_checkpointing_disable(); net.eval()
    merged = model if method in ("bitfit", "full", "full-lo") else net.merge_and_unload()
    merged = merged.to(torch.bfloat16)
    if args.smoke:
        with torch.no_grad():
            x = tok("def add(a, b):", return_tensors="pt").to("cuda")
            print("smoke ok: merged forward", tuple(merged(**x).logits.shape), flush=True)
        raise SystemExit
    out = out_dir(args.method); out.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(out)
    for f in Path(start).iterdir():
        if f.is_file() and not f.name.endswith((".safetensors", ".bin")) and f.name != "config.json" \
                and not f.name.startswith("model.safetensors"):
            shutil.copy(f, out / f.name)
    print(f"{args.method}: {step} steps in {(time.time() - t0) / 60:.1f} min -> {out}", flush=True)

else:  # score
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

    lines = [f"E60 PEFT methods, Qwen2.5-Coder-1.5B, {len(EVAL)} unseen tasks (31 dev + 20 balanced holdout)",
             f"{'method':18s} {'greedy':>6s} {'vote':>4s} {'cover':>5s} {'dev':>4s} {'pass@1':>7s}"]
    for m in ["base", "hand-lora (E57)"] + METHODS:
        p = O21 / f"raw-21_{tag(m)}.jsonl"
        if not p.exists():
            lines.append(f"{m:18s} (missing)"); continue
        raw = {x["task_id"]: x for x in map(json.loads, open(p))}
        c = Counter(); p1 = 0.0
        for t in EVAL:
            r = by_id[t]; inputs = g["assert_inputs"](r) or []
            texts = raw[t]["greedy"] + raw[t]["samples"]
            codes, outs = g["run_candidates"](dict(r, inputs=inputs), texts) if inputs else \
                ([g["clean_code"](a, r) for a in texts], [[]] * len(texts))
            ok = [g["passes_dev"](r, x) for x in codes]
            w = vote([json.dumps(g["canonical"](o), sort_keys=True) if o else None for o in outs], bool(inputs))
            c["greedy"] += ok[0]; c["vote"] += ok[w]; c["cover"] += any(ok); c["dev"] += ok[w] and t in DEV
            p1 += sum(ok[1:]) / max(1, len(ok) - 1)
        lines.append(f"{m:18s} {c['greedy']:6d} {c['vote']:4d} {c['cover']:5d} {c['dev']:4d} {100 * p1 / len(EVAL):6.1f}%")
    print("\n".join(lines))
    (OUT / "peft29.log").write_text("\n".join(lines) + "\n")
