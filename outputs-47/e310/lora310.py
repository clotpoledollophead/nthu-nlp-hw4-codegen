"""E310 (E243's script, other data): five folds over the labelled and the practice tasks; the last training on all tasks also judges the disputed short test descriptions. Environment DATA = data310.json. E243: LoRA training of a small model (name at most 2B, so training is allowed) as a judge between two results of a task: "Which result does the author of the description want? A or B". Five folds by task
(both wordings together): every labelled task is judged by a model that has seen neither the task nor its solution as an example. A sixth training on all tasks gives the adapter for the test tasks.
Also the scores of the untrained model. Usage: lora243.py MODEL REVISION NAME [LIMIT]; environment EPOCHS, LR, RANK, EXAMPLES. Writes scores_NAME.json and adapter_NAME/. Written with Claude."""
import json, math, os, random, sys, time
from pathlib import Path
import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer
H = Path(__file__).resolve().parent; MODEL, REV, NAME = sys.argv[1:4]; LIMIT = int(sys.argv[4]) if len(sys.argv) > 4 else 0; DEV = "cuda" if torch.cuda.is_available() else "cpu"; EPOCHS, LR, RANK, K = int(os.environ.get("EPOCHS", 3)), float(os.environ.get("LR", 1e-4)), int(os.environ.get("RANK", 16)), int(os.environ.get("EXAMPLES", 3)); BATCH, SEED = 8, 2026
D = json.load(open(H / os.environ.get("DATA", "data310.json"))); T, S, PAIRS, OPT = D["tasks"], D["solved"], D["pairs"], D["options"]; tok = AutoTokenizer.from_pretrained(MODEL, revision=REV); A, B = tok.encode("A", add_special_tokens=False), tok.encode("B", add_special_tokens=False); assert len(A) == len(B) == 1; AB = torch.tensor([A[0], B[0]])
ASK = """Solved tasks from the same collection, with the results of some calls:
{examples}

New task:
{task}

Two programs return different results for it:
{calls}

Which result does the author of the description want? Answer A or B."""
def ids(key, calls, flip, out):
    """Token ids of one question; flip: result 1 is shown as B; out: the fold whose tasks may not be used as examples."""
    ex = [x for x in T[key]["similar"] if out is None or FOLD[x] != out][:K]; q = ASK.format(examples="\n".join(S[x] for x in ex), task=T[key]["text"], calls="\n".join(f"{c}\n  Result A: {y if flip else x}\n  Result B: {x if flip else y}" for c, x, y in calls)); kw = {"enable_thinking": False} if "Qwen3" in MODEL else {}
    return tok(tok.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True, **kw), add_special_tokens=False)["input_ids"]
FOLD = {k.split("|")[1]: v["fold"] for k, v in T.items()}; KEEP_TEST = {k for k in T if T[k]["fold"] == -1}
def logits(model, batch):
    n = max(map(len, batch)); pad = tok.pad_token_id if tok.pad_token_id is not None else 0; x = torch.tensor([[pad] * (n - len(b)) + b for b in batch], device=DEV); m = torch.tensor([[0] * (n - len(b)) + [1] * len(b) for b in batch], device=DEV)
    return model(input_ids=x, attention_mask=m, logits_to_keep=1, use_cache=False).logits[:, -1, :][:, AB.to(DEV)].float()
@torch.inference_mode()
def judge(model, keys, out):
    """{task: matrix-like dict "i|j": log-odds that option i is preferred to option j} (mean of both orders)"""
    model.eval(); Q = [(k, i, j, f, ids(k, c, f, out)) for k in keys for i, j, c in OPT[k]["pairs"] for f in (0, 1)]; Q.sort(key=lambda q: len(q[4])); R = {}
    for s in range(0, len(Q), 24):
        for (k, i, j, f, _), z in zip(Q[s:s + 24], logits(model, [q[4] for q in Q[s:s + 24]]).tolist()): R.setdefault(k, {}).setdefault(f"{i}|{j}", []).append((z[1] - z[0]) if f else (z[0] - z[1]))
    return {k: {p: round(sum(v) / len(v), 4) for p, v in d.items()} for k, d in R.items()}
def train(base, pairs, out, seed):
    torch.manual_seed(seed); rnd = random.Random(seed); names = {n.split(".")[-1] for n, m in base.named_modules() if isinstance(m, torch.nn.Linear)} - {"lm_head"}; model = get_peft_model(base, LoraConfig(r=RANK, lora_alpha=2 * RANK, lora_dropout=0.05, task_type="CAUSAL_LM", target_modules=sorted(names))); model.enable_input_require_grads(); model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False}); model.config.use_cache = False
    per = {};  [per.__setitem__(p["task"], per.get(p["task"], 0) + 1) for p in pairs]; w = [(len(pairs) / len(per) / per[p["task"]]) ** 0.5 for p in pairs]; params = [p for p in model.parameters() if p.requires_grad]; opt = torch.optim.AdamW(params, lr=LR, weight_decay=0.01); steps = EPOCHS * math.ceil(len(pairs) / BATCH); at = 0; model.train()
    start = [rnd.random() < 0.5 for _ in pairs]
    for e in range(EPOCHS):
        order = list(range(len(pairs))); rnd.shuffle(order); total = 0.0
        for s in range(0, len(order), BATCH):
            b = order[s:s + BATCH]; X = [ids(pairs[i]["task"], pairs[i]["calls"], start[i] ^ (e % 2 == 1), out) for i in b]; y = torch.tensor([int(start[i] ^ (e % 2 == 1)) for i in b], device=DEV); v = torch.tensor([w[i] for i in b], device=DEV)
            for group in opt.param_groups: group["lr"] = LR * min(1, (at + 1) / 20) * max(0.05, 1 - at / steps)
            for h in range(0, len(b), 4): z = logits(model, X[h:h + 4]); loss = (torch.nn.functional.cross_entropy(z, y[h:h + 4], reduction="none") * v[h:h + 4]).sum() / len(b); loss.backward(); total += loss.item()
            torch.nn.utils.clip_grad_norm_(params, 1.0); opt.step(); opt.zero_grad(set_to_none=True); at += 1
        print(f"  epoch {e + 1}: mean loss {total / math.ceil(len(pairs) / BATCH):.3f}" + (f", GPU memory at most {torch.cuda.max_memory_allocated() / 2**30:.1f} GiB" if DEV == "cuda" else ""), flush=True)
    model.gradient_checkpointing_disable(); return model
if __name__ == "__main__":
    t0 = time.time()
    if os.environ.get("TINY"):  # code test only: two layers with random weights
        from transformers import AutoConfig
        c = AutoConfig.from_pretrained(MODEL, revision=REV); c = getattr(c, "text_config", c); c.num_hidden_layers = 4 if "3.5" in MODEL else 2; c.hidden_size, c.intermediate_size = 64 * max(1, c.num_attention_heads // 4), 128
        if getattr(c, "layer_types", None): c.layer_types = c.layer_types[:c.num_hidden_layers]
        base = AutoModelForCausalLM.from_config(c, dtype=torch.float32).to(DEV)
    else: base = AutoModelForCausalLM.from_pretrained(MODEL, revision=REV, dtype=torch.bfloat16, attn_implementation="sdpa").to(DEV)
    print(type(base).__name__, f"{sum(p.numel() for p in base.parameters()):,} parameters", flush=True); keys = sorted(OPT)[:LIMIT or None]
    if LIMIT: PAIRS = [p for p in PAIRS if p["task"] in keys][:3 * LIMIT]
    lens = [len(ids(p["task"], p["calls"], 0, None)) for p in PAIRS]; print("tokens per question: mean", sum(lens) // len(lens), "max", max(lens), flush=True); R = {"zero": {}, "lora": {}}
    for f in range(-1, 5): R["zero"].update(judge(base, [k for k in keys if T[k]["fold"] == f], None if f < 0 else f))
    print(f"untrained model scored, {(time.time() - t0) / 60:.1f} min", flush=True)
    for f in list(range(5)) + ["all"]:
        out = None if f == "all" else f; use = [p for p in PAIRS if out is None or FOLD[p["task"].split("|")[1]] != out]; target = [k for k in keys if T[k]["fold"] == (-1 if out is None else out)]
        if not use or (not target and f != "all"): continue
        model = train(base, use, out, SEED); R["lora"].update(judge(model, target, out)) if target else None; print(f"fold {f}: trained on {len(use)} pairs, judged {len(target)} task versions, {(time.time() - t0) / 60:.1f} min", flush=True)
        if f == "all" and not LIMIT and not os.environ.get("TINY"): model.save_pretrained(H / f"adapter_{NAME}")
        base = model.unload(); json.dump(R, open(H / f"scores_{NAME}{'_limit' if LIMIT or os.environ.get("TINY") else ''}.json", "w"))
    print("done", flush=True)
