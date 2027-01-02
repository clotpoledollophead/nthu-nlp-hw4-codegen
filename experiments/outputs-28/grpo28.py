"""E56: E30 retrained in .venv5 (hand-written LoRA instead of peft; eval answers saved per checkpoint).

E30 / V22: RL with verifiable rewards (GRPO + LoRA) for a code model under 2B.

Reward = the task's own asserts run in the wasi sandbox: 0.5 * (fraction of asserts passed) + 0.5 * (all passed).
For each training task, G answers are sampled; advantages are the rewards standardised within the group (GRPO,
Shao et al. 2024). One gradient step per batch (on-policy, so no importance ratio), token-mean loss, no KL term.
Train: the 80 training tasks that are neither few-shot examples nor in the 20-task holdout used since V7.
Eval (never trained on): the 31 dev tasks and the 20 holdout tasks, 1 greedy + 8 samples (T = 1.0), voting.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, re, json, math, os, random, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
ap = argparse.ArgumentParser()
ap.add_argument("--model", default="Qwen/Qwen2.5-Coder-1.5B-Instruct")
ap.add_argument("--out", default=str(ROOT / "outputs-22"))
ap.add_argument("--epochs", type=int, default=8)
ap.add_argument("--eval-every", type=int, default=2)
ap.add_argument("--tasks-per-step", type=int, default=4)
ap.add_argument("--group", type=int, default=8)
ap.add_argument("--lr", type=float, default=2e-5)
ap.add_argument("--rank", type=int, default=16)
ap.add_argument("--max-new", type=int, default=384)
ap.add_argument("--micro", type=int, default=4)
ap.add_argument("--limit", type=int, default=0, help="smoke test: use this many train/eval tasks")
ap.add_argument("--trust", action="store_true")
ap.add_argument("--cache", default=None)
# E31: how the group's rewards become advantages.
#   grpo     : standard GRPO on the partial-credit reward (E30)
#   passk    : Pass@k training (Chen et al. 2025, arXiv 2508.10751), analytical advantage, binary reward
#   unlikely : unlikeliness reward (He, Fried & Welleck, EMNLP 2025): fully correct answers that the
#              policy already finds likely are rewarded less, then standard GRPO
ap.add_argument("--objective", choices=["grpo", "passk", "unlikely"], default="grpo")
ap.add_argument("--k", type=int, default=4)
ap.add_argument("--beta-rank", type=float, default=0.25)
args = ap.parse_args()
OUT = Path(args.out); OUT.mkdir(parents=True, exist_ok=True)

os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data"))
os.environ.setdefault("HW4_OUTPUT_DIR", str(OUT))
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
run_in_sandbox, clean_code, vote = g["run_in_sandbox"], g["clean_code"], g["vote"]

def nominal_size_b(name):
    """Size in billions written in the model name, e.g. 'Qwen3-1.7B' -> 1.7. The assignment's size limit is
    judged by this nominal size, not by the counted parameters."""
    sizes = re.findall(r"(\d+(?:\.\d+)?)[bB](?![a-zA-Z])", name.split("/")[-1])
    assert sizes, f"no size in the model name {name!r}"
    return float(sizes[-1])

import torch
import torch.nn.functional as F
import torch.nn as nn
from safetensors.torch import save_file
from transformers import AutoModelForCausalLM, AutoTokenizer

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
assert not shot_ids & HOLDOUT
train = [r for r in g["train_rows"] if r["task_id"] not in shot_ids | HOLDOUT]
evals = {"dev": g["dev_rows"], "holdout": [r for r in g["train_rows"] if r["task_id"] in HOLDOUT]}
if args.limit:
    train = train[: args.limit]; evals = {k: v[: args.limit] for k, v in evals.items()}
print(f"train {len(train)} tasks, eval " + ", ".join(f"{k} {len(v)}" for k, v in evals.items()), flush=True)


def chat(row):
    m = [{"role": "system", "content": SYSTEM_PROMPT}]
    for s in SHOTS:
        m += [{"role": "user", "content": s["prompt"]},
              {"role": "assistant", "content": "```python\n" + s["code"].expandtabs(4).strip() + "\n```"}]
    return m + [{"role": "user", "content": row["prompt"]}]


# ---- reward: run each assert on its own in the sandbox -------------------------------------------------
TEST_RUNNER = """
import json, sys
source, imports, test = json.loads(sys.argv[1])
ns = {"__name__": "__submission__"}
for s in imports:
    exec(compile(s, "<import>", "exec", dont_inherit=True), ns)
exec(compile(source, "<submission>", "exec", dont_inherit=True), ns)
exec(compile(test, "<test>", "exec", dont_inherit=True), ns)
"""
pool = ThreadPoolExecutor(max_workers=12)


def run_test(code, row, test):
    r = run_in_sandbox(["-c", TEST_RUNNER, json.dumps([code, row.get("test_imports", []), test])],
                       deadline_s=2.0, fuel=100_000_000, memory_bytes=256 * 1024 * 1024, output_bytes=64 * 1024)
    return r.exit_code == 0 and not r.trapped and not r.truncated


def rewards(row, texts):
    codes = [clean_code(t, row) for t in texts]
    unique = [c for c in dict.fromkeys(codes) if c]
    jobs = {(c, t): pool.submit(run_test, c, row, t) for c in unique for t in row["test_list"]}
    frac = {c: sum(jobs[(c, t)].result() for t in row["test_list"]) / len(row["test_list"]) for c in unique}
    return [0.0 if not c else 0.5 * frac[c] + 0.5 * (frac[c] == 1.0) for c in codes]


def passk_advantages(correct, k):
    """Pass@k training (Chen et al. 2025, Sec. 3): analytical group reward and advantages for binary rewards.
    R = 1 - C(n_neg, k) / C(N, k); A_pos = (1 - R) / std; A_neg = (1 - R - C(n_neg - 1, k - 1) / C(N - 1, k - 1)) / std."""
    N, n_neg = len(correct), len(correct) - sum(correct)
    R = 1 - math.comb(n_neg, k) / math.comb(N, k)
    std = math.sqrt(R * (1 - R))
    if std < 1e-8:
        return [0.0] * N  # every subset of k has a correct answer, or none does: no signal
    a_pos = (1 - R) / std
    a_neg = (1 - R - (math.comb(n_neg - 1, k - 1) / math.comb(N - 1, k - 1) if n_neg >= 1 else 0)) / std
    return [a_pos if c else a_neg for c in correct]


# ---- model ------------------------------------------------------------------------------------------------
tok = AutoTokenizer.from_pretrained(args.model, padding_side="left", trust_remote_code=args.trust, cache_dir=args.cache)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token
base = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.bfloat16,
                                            trust_remote_code=args.trust, cache_dir=args.cache).to("cuda")
eos = base.generation_config.eos_token_id
eos = list(eos) if isinstance(eos, (list, tuple)) else [eos]
im_end = tok.convert_tokens_to_ids("<|im_end|>")
if isinstance(im_end, int) and im_end != tok.unk_token_id:  # only if the vocabulary has it
    eos.append(im_end)
eos = list(dict.fromkeys(e for e in eos if isinstance(e, int)))
base.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
base.enable_input_require_grads()
TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]


class LoRA(nn.Module):
    """y = W x + (alpha / r) B A x with A, B in fp32 (same init and scale as peft: A Kaiming-uniform, B = 0)."""
    def __init__(self, lin, r, alpha):
        super().__init__()
        self.lin, self.scale = lin, alpha / r
        self.A = nn.Parameter(torch.empty(r, lin.in_features, device=lin.weight.device))
        nn.init.kaiming_uniform_(self.A, a=math.sqrt(5))
        self.B = nn.Parameter(torch.zeros(lin.out_features, r, device=lin.weight.device))

    def forward(self, x):
        return self.lin(x) + (x.float() @ self.A.T @ self.B.T * self.scale).to(x.dtype)


base.requires_grad_(False)
LORA = {}
for name, mod in list(base.named_modules()):
    for child, sub in list(mod.named_children()):
        if child in TARGETS and isinstance(sub, nn.Linear):
            w = LoRA(sub, args.rank, 2 * args.rank); setattr(mod, child, w)
            LORA[f"{name}.{child}"] = w
model = base


def save_adapter(path):
    """peft-compatible files (merge_lora.py reads them)."""
    path.mkdir(parents=True, exist_ok=True)
    save_file({**{f"base_model.model.{k}.lora_A.weight": w.A.detach().cpu().contiguous() for k, w in LORA.items()},
               **{f"base_model.model.{k}.lora_B.weight": w.B.detach().cpu().contiguous() for k, w in LORA.items()}},
              str(path / "adapter_model.safetensors"))
    (path / "adapter_config.json").write_text(json.dumps({"r": args.rank, "lora_alpha": 2 * args.rank,
        "target_modules": TARGETS, "base_model_name_or_path": args.model, "use_rslora": False, "fan_in_fan_out": False}))
n_total = sum(p.numel() for p in model.parameters())
n_train = sum(p.numel() for p in model.parameters() if p.requires_grad)
assert nominal_size_b(args.model) <= 2, f"{args.model} is over 2B by name (rule for trained models)"
print(f"nominal size {nominal_size_b(args.model)}B, counted {n_total:,} parameters", flush=True)
print(f"{args.model}: {n_total:,} parameters, {n_train:,} trainable (LoRA r={args.rank})", flush=True)
opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=args.lr, weight_decay=0.0)


@torch.inference_mode()
def generate(rows, n, max_new):
    model.eval()
    prompts = [tok.apply_chat_template(chat(r), tokenize=False, add_generation_prompt=True) for r in rows]
    enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
    kw = dict(do_sample=True, num_return_sequences=n, temperature=1.0, top_p=1.0, top_k=0) if n else \
        dict(do_sample=False)
    with torch.autocast("cuda", dtype=torch.bfloat16):
        out = model.generate(input_ids=enc.input_ids, attention_mask=enc.attention_mask, max_new_tokens=max_new,
                             eos_token_id=eos, pad_token_id=tok.pad_token_id, use_cache=True, **kw)
    k = n or 1
    return enc, out[:, enc.input_ids.shape[1]:], k


def completion_mask(comp):
    # keep tokens up to and including the first EOS
    is_eos = torch.zeros_like(comp, dtype=torch.bool)
    for e in eos:
        is_eos |= comp == e
    after = (is_eos.cumsum(1) - is_eos.long()) > 0
    return (~after) & (comp != tok.pad_token_id) | (is_eos & ~after)


def evaluate(tag):
    res = {}
    saved = open(OUT / f"eval-{tag.replace(' ', '')}.jsonl", "w")  # every answer, for the 3-model vote
    for split, rows in evals.items():
        sc = {"greedy": 0, "vote": 0, "coverage": 0, "pass_at_1": 0.0, "n": len(rows)}
        for i in range(0, len(rows), 8):
            b = rows[i:i + 8]
            _, gc_, _ = generate(b, 0, 512)
            _, sc_, _ = generate(b, 8, 512)
            gt = tok.batch_decode(gc_, skip_special_tokens=True)
            st = tok.batch_decode(sc_, skip_special_tokens=True)
            for j, r in enumerate(b):
                texts = [gt[j]] + st[j * 8:(j + 1) * 8]
                saved.write(json.dumps({"task_id": r["task_id"], "greedy": texts[:1], "samples": texts[1:]}) + "\n")
                inputs = g["assert_inputs"](r)
                if inputs:
                    codes, outs = g["run_candidates"](dict(r, inputs=inputs), texts)
                    w = vote(outs)[0]
                else:
                    codes, w = [clean_code(t, r) for t in texts], 0
                passed = [g["passes_dev"](r, c) for c in codes]
                sc["greedy"] += passed[0]; sc["vote"] += passed[w]; sc["coverage"] += any(passed)
                sc["pass_at_1"] += sum(passed) / len(passed)
        sc["pass_at_1"] = round(sc["pass_at_1"] / max(len(rows), 1), 4)
        res[split] = sc
    line = " | ".join(f"{s}: greedy {v['greedy']}/{v['n']} vote {v['vote']}/{v['n']} cover {v['coverage']}/{v['n']} "
                      f"p@1 {v['pass_at_1']:.1%}" for s, v in res.items())
    saved.close()
    print(f"EVAL {tag}: {line}", flush=True)
    return res


history = {"args": vars(args), "steps": [], "evals": {}}
history["evals"]["epoch0"] = evaluate("epoch 0")
t0 = time.time()
step = 0
for epoch in range(1, args.epochs + 1):
    order = train[:]; random.Random(SEED + epoch).shuffle(order)
    for i in range(0, len(order), args.tasks_per_step):
        batch = order[i:i + args.tasks_per_step]
        enc, comp, G = generate(batch, args.group, args.max_new)
        texts = tok.batch_decode(comp, skip_special_tokens=True)
        rew = torch.tensor([x for j, r in enumerate(batch) for x in rewards(r, texts[j * G:(j + 1) * G])])
        correct = (rew == 1.0)  # all asserts passed
        prompt_ids = enc.input_ids.repeat_interleave(G, 0)
        prompt_mask = enc.attention_mask.repeat_interleave(G, 0)
        cmask = completion_mask(comp)
        shaped = rew.clone()
        if args.objective == "unlikely" and correct.any():
            # Sequence log-likelihood of each answer under the current policy (no gradient).
            model.eval()
            seq_logp = torch.zeros(len(rew))
            with torch.no_grad():
                for k0 in range(0, len(rew), args.micro):
                    m = torch.arange(k0, min(k0 + args.micro, len(rew)))
                    ids = torch.cat([prompt_ids[m], comp[m]], 1)
                    att = torch.cat([prompt_mask[m], cmask[m].long()], 1)
                    pos = (att.cumsum(1) - 1).clamp(min=0)
                    with torch.autocast("cuda", dtype=torch.bfloat16):
                        logits = model(input_ids=ids, attention_mask=att, position_ids=pos).logits
                    P = prompt_ids.shape[1]
                    lp = torch.log_softmax(logits[:, P - 1:-1].float(), -1).gather(-1, comp[m].unsqueeze(-1)).squeeze(-1)
                    seq_logp[m] = (lp * cmask[m]).sum(1).cpu()
                    del logits, lp
            for j in range(len(batch)):
                ids_c = [j * G + t for t in range(G) if correct[j * G + t]]
                if len(ids_c) < 2:
                    continue
                # rank 0 = most likely correct answer -> reward x (1 - beta); least likely -> x 1
                ranked = sorted(ids_c, key=lambda t: -seq_logp[t].item())
                for rank, t in enumerate(ranked):
                    shaped[t] = rew[t] * (1 - args.beta_rank * (len(ranked) - 1 - rank) / (len(ranked) - 1))
        if args.objective == "passk":
            adv = torch.tensor([a for j in range(len(batch))
                                for a in passk_advantages(correct[j * G:(j + 1) * G].tolist(), args.k)])
            grouped = correct.float().view(len(batch), G)
        else:
            grouped = shaped.view(len(batch), G)
            adv = ((grouped - grouped.mean(1, keepdim=True)) / (grouped.std(1, keepdim=True) + 1e-4)).view(-1)
        live = adv.abs() > 1e-6
        info = {"step": step, "epoch": epoch, "reward": round(rew.mean().item(), 4),
                "solved": round(correct.float().mean().item(), 4),
                "groups_with_signal": int(sum(adv.view(len(batch), G)[j].abs().max() > 1e-6 for j in range(len(batch)))),
                "n_groups": len(batch)}
        if live.any():
            model.train()
            idx = live.nonzero().view(-1)
            n_tok = cmask[idx].sum().clamp(min=1)
            opt.zero_grad(set_to_none=True)
            total = 0.0
            for k in range(0, len(idx), args.micro):
                m = idx[k:k + args.micro]
                ids = torch.cat([prompt_ids[m], comp[m]], 1)
                att = torch.cat([prompt_mask[m], cmask[m].long()], 1)
                pos = (att.cumsum(1) - 1).clamp(min=0)
                with torch.autocast("cuda", dtype=torch.bfloat16):
                    logits = model(input_ids=ids, attention_mask=att, position_ids=pos).logits
                P = prompt_ids.shape[1]
                logp = torch.log_softmax(logits[:, P - 1:-1].float(), -1).gather(-1, comp[m].unsqueeze(-1)).squeeze(-1)
                loss = -(adv[m].to("cuda").unsqueeze(1) * logp * cmask[m]).sum() / n_tok
                loss.backward()
                total += loss.item()
                del logits, logp
            gn = torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0)
            opt.step()
            info.update(loss=round(total, 5), grad_norm=round(gn.item(), 4), tokens=int(n_tok))
        history["steps"].append(info)
        if step % 5 == 0:
            print(f"step {step} ep {epoch} {info} {(time.time() - t0) / 60:.1f} min", flush=True)
        step += 1
    if epoch % args.eval_every == 0 or epoch == args.epochs:
        history["evals"][f"epoch{epoch}"] = evaluate(f"epoch {epoch}")
        save_adapter(OUT / f"adapter-epoch{epoch}")
    (OUT / "history-22.json").write_text(json.dumps(history, indent=1))
print(f"done in {(time.time() - t0) / 60:.1f} min", flush=True)
