"""E33 / V24: LoRA supervised fine-tuning of a small code model (no RL).

Arms
  ref : the 80 training tasks' reference solutions (as in the assignment's sample code)
  rft : the references + up to --per-task distinct self-generated answers that pass the task's asserts
        (rejection-sampling fine-tuning, as in STaR / ReST-EM), taken from E29's saved candidates
Train tasks: train.jsonl minus the 3 few-shot examples and the 20-task holdout. Loss on the answer only.
Prompt = the V3 chat prompt (system prompt + 3 fixed examples); answer = a ```python block.
Eval (never trained on): dev 31 + holdout 20, 1 greedy + 8 samples at T = 1.0, execution voting, after each epoch.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, os, random, re, time
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
ap = argparse.ArgumentParser()
ap.add_argument("arm", choices=["ref", "rft"])
ap.add_argument("--model", default="01-ai/Yi-Coder-1.5B-Chat")
ap.add_argument("--candidates", default=str(ROOT / "outputs-21/raw-21_yi-coder-1.5b.jsonl"))
ap.add_argument("--out", default=None)
ap.add_argument("--epochs", type=int, default=3)
ap.add_argument("--lr", type=float, default=1e-4)
ap.add_argument("--rank", type=int, default=16)
ap.add_argument("--batch", type=int, default=8)
ap.add_argument("--per-task", type=int, default=4)
ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--trust", action="store_true")
ap.add_argument("--train-seed", type=int, default=None, help="V30: seed for LoRA init and data order (default 2026); "
                "the few-shot examples and the holdout stay fixed")
ap.add_argument("--no-eval0", action="store_true", help="V30: skip the epoch-0 (untrained) evaluation")
# V31 (REPRODUCE.md step 1): q/v-only LoRA, 0-shot prompt, 10 samples at T=0.8 / top_p 0.95 voted without the greedy
ap.add_argument("--targets", default="all", choices=["all", "qv"], help="V31: LoRA target modules")
ap.add_argument("--shots", type=int, default=3, choices=[0, 3], help="V31: 0 = no few-shot examples (train and eval)")
ap.add_argument("--eval-n", type=int, default=8, help="V31: samples per eval task")
ap.add_argument("--eval-temp", type=float, default=1.0); ap.add_argument("--eval-top-p", type=float, default=1.0)
ap.add_argument("--eval-samples-only", action="store_true", help="V31: vote over the samples only (greedy still reported)")
args = ap.parse_args()
OUT = Path(args.out or ROOT / "outputs-24" / args.arm); OUT.mkdir(parents=True, exist_ok=True)

os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data"))
os.environ.setdefault("HW4_OUTPUT_DIR", str(OUT))
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
clean_code, vote, passes_dev = g["clean_code"], g["vote"], g["passes_dev"]

import torch
from peft import LoraConfig, TaskType, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer


def nominal_size_b(name):
    sizes = re.findall(r"(\d+(?:\.\d+)?)[bB](?![a-zA-Z])", name.split("/")[-1])
    assert sizes, f"no size in the model name {name!r}"
    return float(sizes[-1])


SEED = 2026
random.seed(SEED); torch.manual_seed(SEED)
SYSTEM_PROMPT = (
    "Return only concise Python source. Define the requested function with its exact name. "
    "Include any required standard-library imports. Follow all rules and edge cases. "
    "Do not include a docstring, test or explanation."
)
SHOTS = random.Random(SEED).sample(g["train_rows"], 3)
HOLDOUT = {"MBPP/726", "MBPP/611", "MBPP/781", "MBPP/767", "MBPP/606", "MBPP/735", "MBPP/800", "MBPP/630",
           "MBPP/615", "MBPP/759", "MBPP/801", "MBPP/784", "MBPP/631", "MBPP/629", "MBPP/799", "MBPP/626",
           "MBPP/740", "MBPP/809", "MBPP/802", "MBPP/745"}
shot_ids = {s["task_id"] for s in SHOTS}
train = [r for r in g["train_rows"] if r["task_id"] not in shot_ids | HOLDOUT]
evals = {"dev": g["dev_rows"], "holdout": [r for r in g["train_rows"] if r["task_id"] in HOLDOUT]}
if args.limit:
    train = train[: args.limit]; evals = {k: v[: args.limit] for k, v in evals.items()}


TSEED = args.train_seed if args.train_seed is not None else SEED  # V30
random.seed(TSEED); torch.manual_seed(TSEED)


def answer(code):
    return "```python\n" + code.expandtabs(4).strip() + "\n```"


def chat(row):
    m = [{"role": "system", "content": SYSTEM_PROMPT}]
    for s in (SHOTS if args.shots else []):  # V31: --shots 0 drops the examples (the train/holdout split is unchanged)
        m += [{"role": "user", "content": s["prompt"]}, {"role": "assistant", "content": answer(s["code"])}]
    return m + [{"role": "user", "content": row["prompt"]}]


# ---- training examples ------------------------------------------------------------------------------------
examples = [(r, r["code"]) for r in train]
n_self = 0
if args.arm == "rft":
    saved = {x["task_id"]: x["greedy"] + x["samples"] for x in map(json.loads, open(args.candidates))}
    for r in train:
        seen = {re.sub(r"\s+", "", r["code"])}
        kept = 0
        for text in saved.get(r["task_id"], []):
            code = clean_code(text, r)
            key = re.sub(r"\s+", "", code)
            if not code or key in seen or not passes_dev(r, code):
                continue
            seen.add(key); examples.append((r, code)); kept += 1; n_self += 1
            if kept >= args.per_task:
                break
print(f"arm {args.arm}: {len(train)} train tasks, {len(examples)} examples ({n_self} self-generated), "
      f"eval " + ", ".join(f"{k} {len(v)}" for k, v in evals.items()), flush=True)

# ---- model --------------------------------------------------------------------------------------------------
tok = AutoTokenizer.from_pretrained(args.model, padding_side="left", trust_remote_code=args.trust)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token
base = AutoModelForCausalLM.from_pretrained(args.model, torch_dtype=torch.bfloat16,
                                            trust_remote_code=args.trust).to("cuda")
eos = base.generation_config.eos_token_id
eos = list(eos) if isinstance(eos, (list, tuple)) else [eos if eos is not None else tok.eos_token_id]
im_end = tok.convert_tokens_to_ids("<|im_end|>")
if isinstance(im_end, int) and im_end != tok.unk_token_id:
    eos.append(im_end)
eos = list(dict.fromkeys(e for e in eos if isinstance(e, int)))
base.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
base.enable_input_require_grads()
model = get_peft_model(base, LoraConfig(
    task_type=TaskType.CAUSAL_LM, r=args.rank, lora_alpha=2 * args.rank, lora_dropout=0.05,
    target_modules=["q_proj", "v_proj"] if args.targets == "qv" else
    ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
for p in model.parameters():
    if p.requires_grad:
        p.data = p.data.float()
assert nominal_size_b(args.model) <= 2, f"{args.model} is over 2B by name (rule for trained models)"
n_total = sum(p.numel() for p in model.parameters())
n_train = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"{args.model}: nominal {nominal_size_b(args.model)}B, counted {n_total:,}, trainable {n_train:,}", flush=True)


def encode(row, code):
    prompt = tok.apply_chat_template(chat(row), tokenize=False, add_generation_prompt=True)
    full = tok.apply_chat_template(chat(row) + [{"role": "assistant", "content": answer(code)}], tokenize=False)
    p_ids = tok(prompt, add_special_tokens=False).input_ids
    f_ids = tok(full, add_special_tokens=False).input_ids
    assert f_ids[:len(p_ids)] == p_ids, "the chat template changed the prompt part"
    f_ids = f_ids[:len(f_ids)]
    labels = [-100] * len(p_ids) + f_ids[len(p_ids):]
    return f_ids, labels


data = [encode(r, c) for r, c in examples]
opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=args.lr, weight_decay=0.0)
steps_total = args.epochs * ((len(data) + args.batch - 1) // args.batch)
sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 10) * max(0.0, 1 - s / steps_total))


@torch.inference_mode()
def generate(rows, n):
    model.eval()
    prompts = [tok.apply_chat_template(chat(r), tokenize=False, add_generation_prompt=True) for r in rows]
    enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
    kw = dict(do_sample=True, num_return_sequences=n, temperature=args.eval_temp, top_p=args.eval_top_p, top_k=0) \
        if n else dict(do_sample=False)
    with torch.autocast("cuda", dtype=torch.bfloat16):
        out = model.generate(input_ids=enc.input_ids, attention_mask=enc.attention_mask, max_new_tokens=512,
                             eos_token_id=eos, pad_token_id=tok.pad_token_id, use_cache=True, **kw)
    return tok.batch_decode(out[:, enc.input_ids.shape[1]:], skip_special_tokens=True)


def evaluate(tag):
    torch.manual_seed(SEED)
    res = {}
    for split, rows in evals.items():
        sc = {"greedy": 0, "vote": 0, "coverage": 0, "pass_at_1": 0.0, "n": len(rows)}
        for i in range(0, len(rows), 8):
            b = rows[i:i + 8]
            N = args.eval_n
            gt, st = generate(b, 0), generate(b, N)
            for j, r in enumerate(b):
                texts = [gt[j]] + st[j * N:(j + 1) * N]
                inputs = g["assert_inputs"](r)
                if inputs:
                    codes, outs = g["run_candidates"](dict(r, inputs=inputs), texts)
                    w = 1 + vote(outs[1:])[0] if args.eval_samples_only else vote(outs)[0]
                else:
                    codes, w = [clean_code(t, r) for t in texts], 0
                passed = [passes_dev(r, c) for c in codes]
                sc["greedy"] += passed[0]; sc["vote"] += passed[w]; sc["coverage"] += any(passed)
                sc["pass_at_1"] += sum(passed) / len(passed)
        sc["pass_at_1"] = round(sc["pass_at_1"] / max(len(rows), 1), 4)
        res[split] = sc
    print(f"EVAL {tag}: " + " | ".join(
        f"{s}: greedy {v['greedy']}/{v['n']} vote {v['vote']}/{v['n']} cover {v['coverage']}/{v['n']} "
        f"p@1 {v['pass_at_1']:.1%}" for s, v in res.items()), flush=True)
    return res


history = {"args": vars(args), "n_examples": len(examples), "n_self": n_self, "epochs": {}, "evals": {}}
if not args.no_eval0:
    history["evals"]["epoch0"] = evaluate("epoch 0")
t0 = time.time()
for epoch in range(1, args.epochs + 1):
    model.train()
    order = list(range(len(data))); random.Random(TSEED + epoch).shuffle(order)
    tot_loss = tot_tok = 0
    for i in range(0, len(order), args.batch):
        batch = [data[k] for k in order[i:i + args.batch]]
        width = max(len(x) for x, _ in batch)
        ids = torch.tensor([[tok.pad_token_id] * (width - len(x)) + x for x, _ in batch], device="cuda")
        lab = torch.tensor([[-100] * (width - len(y)) + y for _, y in batch], device="cuda")
        att = torch.tensor([[0] * (width - len(x)) + [1] * len(x) for x, _ in batch], device="cuda")
        pos = (att.cumsum(1) - 1).clamp(min=0)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            logits = model(input_ids=ids, attention_mask=att, position_ids=pos).logits
        logp = torch.log_softmax(logits[:, :-1].float(), -1)
        tgt = lab[:, 1:]
        mask = tgt != -100
        nll = -logp.gather(-1, tgt.clamp(min=0).unsqueeze(-1)).squeeze(-1)[mask]
        loss = nll.mean()
        opt.zero_grad(set_to_none=True); loss.backward()
        torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0)
        opt.step(); sched.step()
        tot_loss += nll.sum().item(); tot_tok += mask.sum().item()
        del logits, logp
    history["epochs"][epoch] = round(tot_loss / tot_tok, 4)
    print(f"epoch {epoch}: train loss {tot_loss / tot_tok:.4f} ({(time.time() - t0) / 60:.1f} min)", flush=True)
    history["evals"][f"epoch{epoch}"] = evaluate(f"epoch {epoch}")
    model.save_pretrained(OUT / f"adapter-epoch{epoch}")
    (OUT / "history-24.json").write_text(json.dumps(history, indent=1))
print(f"done in {(time.time() - t0) / 60:.1f} min", flush=True)
