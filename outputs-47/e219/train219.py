"""E219: LoRA training of Qwen2.5-Coder-1.5B-Instruct (a small model, so training is allowed) as a Yes/No checker of program results, and its P(Yes) for every question of check219.json.
Trained on the homework's training tasks only: 5 folds by task score the training tasks (never seen by that fold's model), a sixth training on all training tasks scores the dev and test tasks.
Also P(Yes) of the untrained model ("zero"). Output p219.json. Written with Claude."""
import json, math, os, random, time
from pathlib import Path
import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer
H = Path(__file__).resolve().parent; NAME, REV = "Qwen/Qwen2.5-Coder-1.5B-Instruct", "2e1fd397ee46e1388853d2af2c993145b0f1098a"; LIMIT = int(os.environ.get("LIMIT", 0)); DEV = "cuda" if torch.cuda.is_available() else "cpu"
EPOCHS, LR, BATCH, RANK, SEED = int(os.environ.get("EPOCHS", 3)), 1e-4, 16, 16, 2026
d = json.load(open(H / "check219.json")); items, fold = d["items"], d["fold"]; tok = AutoTokenizer.from_pretrained(NAME, revision=REV, padding_side="left"); YES, NO = tok.encode("Yes"), tok.encode("No"); assert len(YES) == len(NO) == 1; PAIR = torch.tensor([NO[0], YES[0]])
if LIMIT: items = [x for x in items if x["set"] == "L"][:LIMIT] + [x for x in items if x["set"] == "T"][:LIMIT]
ids = [tok(tok.apply_chat_template([{"role": "system", "content": "You check whether the results of a Python program are what a task description asks for."}, {"role": "user", "content": x["text"]}], tokenize=False, add_generation_prompt=True), add_special_tokens=False)["input_ids"] for x in items]
print(len(ids), "questions, tokens mean", sum(map(len, ids)) // len(ids), "max", max(map(len, ids)), flush=True)
def logits(model, batch):
    b = tok.pad({"input_ids": [ids[i] for i in batch]}, return_tensors="pt").to(DEV); return model(**b, logits_to_keep=1, use_cache=False).logits[:, -1, :][:, PAIR.to(DEV)].float()
@torch.inference_mode()
def score(model, which):
    model.eval(); out = {}
    for s in range(0, len(which), 48):
        batch = sorted(which, key=lambda i: len(ids[i]))[s:s + 48]; out.update(zip(batch, logits(model, batch).softmax(-1)[:, 1].tolist()))
    return out
def pieces(b, most=4000):
    out = []
    for i in sorted(b, key=lambda i: len(ids[i])):
        if out and len(ids[i]) * (len(out[-1]) + 1) <= most: out[-1].append(i)
        else: out.append([i])
    return out
def train(base, which, seed):
    torch.manual_seed(seed); rnd = random.Random(seed); model = get_peft_model(base, LoraConfig(r=RANK, lora_alpha=2 * RANK, lora_dropout=0.05, task_type="CAUSAL_LM", target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "up_proj", "down_proj", "gate_proj"])); model.enable_input_require_grads(); model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})  # layers are computed again in the backward pass instead of being kept
    n = {y: sum(items[i]["label"] == y for i in which) for y in (0, 1)}; w = torch.tensor([len(which) / (2 * max(n[y], 1)) for y in (0, 1)], device=DEV)  # right and wrong programs count equally in total
    per = {}  # and so does every task, whatever the number of its programs
    for i in which: per[items[i]["task"]] = per.get(items[i]["task"], 0) + 1
    tw = {t: (len(which) / len(per) / c) ** 0.5 for t, c in per.items()}; params = [p for p in model.parameters() if p.requires_grad]; opt = torch.optim.AdamW(params, lr=LR, weight_decay=0.01); steps = EPOCHS * math.ceil(len(which) / BATCH); at = 0; model.train(); loss_sum = 0
    for e in range(EPOCHS):
        order = which[:]; rnd.shuffle(order); order = [x for k in range(0, len(order), 8 * BATCH) for x in sorted(order[k:k + 8 * BATCH], key=lambda i: len(ids[i]))]; batches = [order[k:k + BATCH] for k in range(0, len(order), BATCH)]; rnd.shuffle(batches)
        for b in batches:
            for group in opt.param_groups: group["lr"] = LR * min(1, (at + 1) / 20) * max(0.05, 1 - at / steps)
            y = torch.tensor([items[i]["label"] for i in b], device=DEV); v = torch.tensor([tw[items[i]["task"]] for i in b], device=DEV); total = 0.0
            for part in pieces(b):  # a batch is worked through in pieces of at most 4,000 tokens, so that long questions fit into the memory
                q = torch.tensor([b.index(i) for i in part], device=DEV); loss = (torch.nn.functional.cross_entropy(logits(model, part), y[q], weight=w, reduction="none") * v[q]).sum() / len(b); loss.backward(); total += loss.item()
            torch.nn.utils.clip_grad_norm_(params, 1.0); opt.step(); opt.zero_grad(set_to_none=True); at += 1; loss_sum += total
        print(f"  epoch {e + 1}: mean loss {loss_sum / len(batches):.3f}" + (f", GPU memory at most {torch.cuda.max_memory_allocated() / 2**30:.1f} GiB" if DEV == "cuda" else ""), flush=True); loss_sum = 0
    model.gradient_checkpointing_disable(); return model
if os.environ.get("TINY"):  # code test: two layers with random weights
    from transformers import AutoConfig
    c = AutoConfig.from_pretrained(NAME, revision=REV); c.num_hidden_layers = 2; c.layer_types = (getattr(c, "layer_types", None) or [])[:2] or None; base = AutoModelForCausalLM.from_config(c, dtype=torch.float32).to(DEV)
else: base = AutoModelForCausalLM.from_pretrained(NAME, revision=REV, dtype=torch.bfloat16, attn_implementation="sdpa").to(DEV)
t0 = time.time(); P = {}
Z = H / "p219_zero.json"; P["zero"] = {int(i): p for i, p in json.load(open(Z))["zero"].items()} if Z.exists() and not LIMIT else score(base, [i for i, x in enumerate(items) if x["set"] != "O"]); print(f"untrained model scored, {(time.time() - t0) / 60:.1f} min", flush=True); LIMIT or json.dump({"zero": {str(i): round(p, 5) for i, p in P["zero"].items()}}, open(H / "p219_zero.json", "w"))
torch.cuda.is_available() and torch.cuda.empty_cache()
trained = {}
for f in list(range(5)) + ["all"]:
    which = [i for i, x in enumerate(items) if x["train"] and (f == "all" or fold[x["task"]] != f)]; target = [i for i, x in enumerate(items) if (x["set"] != "O" and not x["train"] if f == "all" else x["set"] == "L" and x["train"] and fold[x["task"]] == f)]
    if not which or not target: continue
    model = train(base, which, SEED); trained.update(score(model, target)); print(f"fold {f}: trained on {len(which)}, scored {len(target)}, {(time.time() - t0) / 60:.1f} min", flush=True)
    if f == "all": LIMIT or model.save_pretrained(H / "adapter219")
    base = model.unload()
P["lora"] = trained; json.dump({k: {str(i): round(p, 5) for i, p in v.items()} for k, v in P.items()}, open(H / ("p219_limit.json" if LIMIT else "p219.json"), "w")); print("done", flush=True)
