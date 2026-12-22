"""V47 step 1 (REPRODUCE.md "SFT"): LoRA SFT of Qwen2.5-Coder-1.5B-Instruct on the 103 train tasks.
bf16 base, LoRA q_proj/v_proj r=8 alpha=16 dropout 0 bias none; prompt = system + task (add_generation_prompt) ->
target = reference code (rstrip) + eos, loss on the target only; batch 2 shuffled with seed 2026, right padding;
AdamW lr 5e-5 wd 0.01, no warmup/scheduler, grad clip 1.0, 5 epochs. After every epoch: 10 samples per dev task
(T=0.8, top_p 0.95, 512 tokens, one task per generate), execution vote on the assert arguments, assert accuracy.
Keeps the best epoch's adapter (ties -> earlier) in OUT/best.
Usage: python sft47.py OUTDIR [--epochs 5] [--limit N]"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, random, shutil, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common47 import g, TRAIN, DEV, chat_15b, vote_exact

ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--epochs", type=int, default=5)
ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--fold", default="", help="E-val: i/k = train on the train tasks whose index %% k != i")
args = ap.parse_args()
OUT = Path(args.out); OUT.mkdir(parents=True, exist_ok=True)

import torch
from peft import LoraConfig, TaskType, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig

HUB = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
random.seed(2026); torch.manual_seed(2026)
tok = AutoTokenizer.from_pretrained(HUB)
model = AutoModelForCausalLM.from_pretrained(HUB, torch_dtype=torch.bfloat16).to("cuda")
model = get_peft_model(model, LoraConfig(task_type=TaskType.CAUSAL_LM, r=8, lora_alpha=16, lora_dropout=0.0,
                                         bias="none", target_modules=["q_proj", "v_proj"]))
model.print_trainable_parameters()
EOS = tok.eos_token_id
GC = GenerationConfig(pad_token_id=tok.pad_token_id if tok.pad_token_id is not None else EOS, eos_token_id=EOS)

train, dev = TRAIN, DEV
if args.fold:  # E-val: leave fold i out, so its tasks can be sampled by an adapter that never saw them
    fi, fk = map(int, args.fold.split("/"))
    train = [t for j, t in enumerate(TRAIN) if j % fk != fi]
    print(f"fold {args.fold}: training on {len(train)} train tasks", flush=True)
if args.limit:
    train, dev = train[: args.limit], dev[: args.limit]


def encode(r):
    p = tok.apply_chat_template(chat_15b(r), tokenize=False, add_generation_prompt=True)
    p_ids = tok(p, add_special_tokens=False).input_ids
    c_ids = tok(r["code"].rstrip(), add_special_tokens=False).input_ids + [EOS]
    return p_ids + c_ids, [-100] * len(p_ids) + c_ids


data = [encode(r) for r in train]
opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=5e-5, weight_decay=0.01)
shuffle = torch.Generator().manual_seed(2026)


@torch.inference_mode()
def samples(r, n=10):
    tok.padding_side = "left"
    p = tok.apply_chat_template(chat_15b(r), tokenize=False, add_generation_prompt=True)
    enc = tok([p], add_special_tokens=False, return_tensors="pt").to("cuda")
    out = model.generate(**enc, generation_config=GC, do_sample=True, temperature=0.8, top_p=0.95,
                         max_new_tokens=512, num_return_sequences=n)
    return tok.batch_decode(out[:, enc.input_ids.shape[1]:], skip_special_tokens=True)


def dev_acc():
    model.eval(); ok = 0
    for r in dev:
        texts = samples(r)
        if r["inputs"]:
            codes, outs = g["run_candidates"](r, texts); w = vote_exact(outs)
        else:
            codes, w = [g["clean_code"](t, r) for t in texts], 0
        ok += g["passes_dev"](r, codes[w])
    return ok


hist, best = {}, (-1, 0)
t0 = time.time()
for ep in range(1, args.epochs + 1):
    model.train()
    order = torch.randperm(len(data), generator=shuffle).tolist()
    tot = n = 0
    for i in range(0, len(order), 2):
        b = [data[k] for k in order[i:i + 2]]
        w = max(len(x) for x, _ in b)
        ids = torch.tensor([x + [GC.pad_token_id] * (w - len(x)) for x, _ in b], device="cuda")
        lab = torch.tensor([y + [-100] * (w - len(y)) for _, y in b], device="cuda")
        att = torch.tensor([[1] * len(x) + [0] * (w - len(x)) for x, _ in b], device="cuda")
        loss = model(input_ids=ids, attention_mask=att, labels=lab).loss
        opt.zero_grad(set_to_none=True); loss.backward()
        torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0)
        opt.step(); tot += loss.item(); n += 1
    acc = dev_acc()
    hist[ep] = {"loss": round(tot / n, 4), "dev": acc}
    print(f"epoch {ep}: loss {tot / n:.4f} dev {acc}/{len(dev)} ({(time.time() - t0) / 60:.1f} min)", flush=True)
    model.save_pretrained(OUT / f"epoch{ep}")
    if acc > best[0]:
        best = (acc, ep)
shutil.copytree(OUT / f"epoch{best[1]}", OUT / "best", dirs_exist_ok=True)
hist["best"] = {"epoch": best[1], "dev": best[0]}
(OUT / "history.json").write_text(json.dumps(hist, indent=1))
print(f"best epoch {best[1]} dev {best[0]}/{len(dev)}", flush=True)
