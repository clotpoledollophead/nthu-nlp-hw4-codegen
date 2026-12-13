"""E96: test-time RL (TTRL, Zuo et al. 2025, arXiv 2504.16084) for a code model under 2B.

No labels are used for training. For each task, G answers are sampled and run on the task's inputs in the wasi
sandbox; the most common output tuple (majority vote, as in the submission) is the pseudo-label. Reward = 1 if an
answer's outputs equal the majority, else 0 (failed runs get 0). Groups whose majority has fewer than
--min-agree votes give no update. Advantages: GRPO (rewards standardised within the group), one on-policy step
per batch, token-mean loss, no KL. Same hand-written LoRA as E56 (grpo28.py).

Unlabeled pool: the 600 test tasks (given inputs) + the 131 offline tasks (31 dev + 100 non-example train tasks,
inputs read from their asserts). The asserts of the 131 are used ONLY to score checkpoints, never as reward,
so the 131 measure what TTRL does to tasks it also trains on, exactly like the test tasks.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, re, json, math, os, random, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
ap = argparse.ArgumentParser()
ap.add_argument("--model", default="Qwen/Qwen2.5-Coder-1.5B-Instruct")
ap.add_argument("--out", default=str(ROOT / "outputs-45"))
ap.add_argument("--epochs", type=int, default=3)
ap.add_argument("--eval-every", type=int, default=1)
ap.add_argument("--min-agree", type=int, default=2)
ap.add_argument("--minority-reward", type=float, default=0.0)
ap.add_argument("--partner", default=None, help="E101/E104: jsonl of another model's fixed answers that also vote")
ap.add_argument("--partner-weight", type=float, default=1.0)
ap.add_argument("--share-weight", action="store_true",
                help="E103 (RESTRAIN-style, arXiv 2510.02172): scale a task's advantages by its majority share")
ap.add_argument("--seed", type=int, default=2026, help="training randomness only (sampling, shuffling)")
ap.add_argument("--kl-type", choices=["k3", "forward", "js"], default="k3",
                help="E109 (DPH-RL, arXiv 2509.07430): mass-covering forward KL(ref||pi) or JS instead of reverse k3")
ap.add_argument("--objective", choices=["grpo", "unlikely", "passk"], default="grpo")
ap.add_argument("--beta-rank", type=float, default=0.25)
ap.add_argument("--k", type=int, default=4)
ap.add_argument("--harmony", action="store_true",
                help="E113 (Self-Harmony-style, arXiv 2511.01191): label = harmonic mean of frequencies in two views")
ap.add_argument("--entropy-coef", type=float, default=0.0)
ap.add_argument("--kl-coef", type=float, default=0.0)
ap.add_argument("--load-adapter", default=None, help="start from a saved adapter (adapter_model.safetensors dir)")
ap.add_argument("--eval-only", default=None, help="E105: evaluate once with this tag (eval-<tag>.jsonl) and exit")
ap.add_argument("--sample-seed", type=int, default=None, help="torch seed set right before --eval-only sampling")
ap.add_argument("--gen-only", default=None, help="write greedy + 8 samples for the whole pool to this jsonl and exit")
ap.add_argument("--tasks-per-step", type=int, default=4)
ap.add_argument("--group", type=int, default=8)
ap.add_argument("--lr", type=float, default=2e-5)
ap.add_argument("--rank", type=int, default=16)
ap.add_argument("--max-new", type=int, default=384)
ap.add_argument("--micro", type=int, default=4)
ap.add_argument("--limit", type=int, default=0, help="smoke test: use this many train/eval tasks")
ap.add_argument("--trust", action="store_true")
ap.add_argument("--cache", default=None)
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
random.seed(SEED); torch.manual_seed(args.seed)  # SEED stays 2026 for the few-shot examples / offline set
SYSTEM_PROMPT = (
    "Return only concise Python source. Define the requested function with its exact name. "
    "Include any required standard-library imports. Follow all rules and edge cases. "
    "Do not include a docstring, test or explanation."
)
SHOTS = random.Random(SEED).sample(g["train_rows"], 3)
shot_ids = {s["task_id"] for s in SHOTS}
# Offline tasks get their inputs from their asserts, in the same form as the test tasks.
offline = {"dev": [], "train": []}
for split, rows in (("dev", g["dev_rows"]), ("train", [r for r in g["train_rows"] if r["task_id"] not in shot_ids])):
    for r in rows:
        inputs = g["assert_inputs"](r)
        if inputs:
            offline[split].append(dict(r, inputs=inputs))
test_rows = g["questions"]
assert all(r.get("inputs") for r in test_rows)
evals = offline
pool_rows = test_rows + offline["dev"] + offline["train"]
if args.limit:
    evals = {k: v[: args.limit] for k, v in evals.items()}
    pool_rows = test_rows[: args.limit] + evals["dev"] + evals["train"]
print(f"unlabeled pool {len(pool_rows)} tasks; eval " + ", ".join(f"{k} {len(v)}" for k, v in evals.items()), flush=True)


def chat(row, shots=True):
    m = [{"role": "system", "content": SYSTEM_PROMPT}]
    for s in (SHOTS if shots else []):
        m += [{"role": "user", "content": s["prompt"]},
              {"role": "assistant", "content": "```python\n" + s["code"].expandtabs(4).strip() + "\n```"}]
    return m + [{"role": "user", "content": row["prompt"]}]


# ---- reward: agreement with the group's majority output (no labels) ---------------------------------------
def out_key(values):
    return json.dumps(g["canonical"](values), sort_keys=True) if values else None


PARTNER, PARTNER_KEYS = {}, {}
if args.partner:
    # E101/E104 (co-training, Blum & Mitchell 1998): a second <=2B model's fixed answers (greedy + 8, made once by
    # --gen-only) also vote for the pseudo-label, against the population-majority bias of one policy
    # (arXiv 2611.09872). Only the policy's own answers are rewarded.
    for line in open(args.partner):
        d = json.loads(line)
        PARTNER[d["task_id"]] = d["greedy"] + d["samples"]


def partner_keys(row):
    if row["task_id"] not in PARTNER_KEYS:
        _, outs = g["run_candidates"](row, PARTNER.get(row["task_id"], []))
        PARTNER_KEYS[row["task_id"]] = [out_key(o) for o in outs]
    return PARTNER_KEYS[row["task_id"]]


def passk_advantages(correct, k):
    """Pass@k training (Chen et al. 2025, Sec. 3): analytical advantages for binary rewards (as in E31)."""
    N, n_neg = len(correct), len(correct) - sum(correct)
    R = 1 - math.comb(n_neg, k) / math.comb(N, k)
    std = math.sqrt(R * (1 - R))
    if std < 1e-8:
        return [0.0] * N
    a_pos = (1 - R) / std
    a_neg = (1 - R - (math.comb(n_neg - 1, k - 1) / math.comb(N - 1, k - 1) if n_neg >= 1 else 0)) / std
    return [a_pos if c else a_neg for c in correct]


def rewards(row, texts, view2=None):
    """Returns (rewards, majority size). Majority = most common output tuple among answers that ran
    (own samples, plus the partner's fixed answers with weight --partner-weight). With --harmony, the winner
    maximises the harmonic mean of its frequency in the two views (few-shot = own samples, zero-shot = view2)."""
    _, outs = g["run_candidates"](row, texts)
    keys = [out_key(o) for o in outs]
    counts = {}
    for k in keys:
        if k is not None:
            counts[k] = counts.get(k, 0) + 1.0
    if args.partner:
        for k in partner_keys(row):
            if k is not None:
                counts[k] = counts.get(k, 0) + args.partner_weight
    if not counts:
        return [0.0] * len(texts), 0
    winner = max(counts, key=lambda k: counts[k])
    if args.harmony and view2 is not None:
        c2 = {}
        for k in view2:
            if k is not None:
                c2[k] = c2.get(k, 0) + 1.0
        n1, n2 = max(sum(counts.values()), 1), max(len(view2), 1)
        hm = {k: (2 * (counts[k] / n1) * (c2.get(k, 0) / n2) / ((counts[k] / n1) + (c2.get(k, 0) / n2))
                  if c2.get(k, 0) else 0.0) for k in counts}
        if max(hm.values()) > 0:
            winner = max(hm, key=lambda k: hm[k])
    size = sum(k == winner for k in keys)          # own votes for the pseudo-label (logged, gates updates)
    if counts[winner] < args.min_agree:
        return [0.0] * len(texts), size
    # E99: answers that run but disagree with the majority keep a partial reward (minority preservation);
    # answers that fail get 0. --minority-reward 0 is plain TTRL (E96).
    return [1.0 if (k is not None and k == winner) else (args.minority_reward if k is not None else 0.0)
            for k in keys], size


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
def generate(rows, n, max_new, shots=True):
    model.eval()
    prompts = [tok.apply_chat_template(chat(r, shots), tokenize=False, add_generation_prompt=True) for r in rows]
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


if args.load_adapter:
    from safetensors.torch import load_file
    sd = load_file(f"{args.load_adapter}/adapter_model.safetensors")
    for k, w in LORA.items():
        w.A.data.copy_(sd[f"base_model.model.{k}.lora_A.weight"]); w.B.data.copy_(sd[f"base_model.model.{k}.lora_B.weight"])
    print(f"loaded adapter {args.load_adapter} ({len(LORA)} modules)", flush=True)
if args.eval_only:
    if args.sample_seed is not None:
        torch.manual_seed(args.sample_seed)
    evaluate(args.eval_only)
    raise SystemExit
if args.gen_only:
    # Fixed answers of this (untrained) model for every pool task, in the eval format: greedy + 8 samples (T=1.0).
    with open(args.gen_only, "w") as fh:
        for i in range(0, len(pool_rows), 8):
            b = pool_rows[i:i + 8]
            _, gc_, _ = generate(b, 0, 512)
            _, sc_, _ = generate(b, 8, 512)
            gt = tok.batch_decode(gc_, skip_special_tokens=True)
            st = tok.batch_decode(sc_, skip_special_tokens=True)
            for j, r in enumerate(b):
                fh.write(json.dumps({"task_id": r["task_id"], "greedy": gt[j:j + 1], "samples": st[j * 8:(j + 1) * 8]}) + "\n")
            if i % 80 == 0:
                print(f"gen {i + len(b)}/{len(pool_rows)}", flush=True)
    print(f"wrote {args.gen_only}", flush=True)
    raise SystemExit
history = {"args": vars(args), "steps": [], "evals": {}}
history["evals"]["epoch0"] = evaluate("epoch 0")
t0 = time.time()
step = 0
for epoch in range(1, args.epochs + 1):
    order = pool_rows[:]; random.Random(args.seed + epoch).shuffle(order)
    for i in range(0, len(order), args.tasks_per_step):
        batch = order[i:i + args.tasks_per_step]
        enc, comp, G = generate(batch, args.group, args.max_new)
        texts = tok.batch_decode(comp, skip_special_tokens=True)
        view2 = [None] * len(batch)
        if args.harmony:  # E113: a second, zero-shot view of the same policy (not trained on, only votes)
            _, comp2, _ = generate(batch, args.group, args.max_new, shots=False)
            t2 = tok.batch_decode(comp2, skip_special_tokens=True)
            view2 = [[out_key(o) for o in g["run_candidates"](r, t2[j * G:(j + 1) * G])[1]] for j, r in enumerate(batch)]
        scored = [rewards(r, texts[j * G:(j + 1) * G], view2[j]) for j, r in enumerate(batch)]
        rew = torch.tensor([x for rs, _ in scored for x in rs])
        majority = [size for _, size in scored]
        prompt_ids = enc.input_ids.repeat_interleave(G, 0)
        prompt_mask = enc.attention_mask.repeat_interleave(G, 0)
        cmask = completion_mask(comp)
        correct = rew == 1.0                 # agrees with the pseudo-label
        shaped = rew.clone()
        if args.objective == "unlikely" and correct.any():
            # E111: unlikeliness reward (He, Fried & Welleck, EMNLP 2025; our E31): among answers that agree with the
            # pseudo-label, the one the policy finds most likely gets reward x (1 - beta), the least likely x 1.
            model.eval()
            seq_logp = torch.zeros(len(rew))
            with torch.no_grad():
                for k0 in range(0, len(rew), args.micro):
                    mm = torch.arange(k0, min(k0 + args.micro, len(rew)))
                    ids = torch.cat([prompt_ids[mm], comp[mm]], 1)
                    att = torch.cat([prompt_mask[mm], cmask[mm].long()], 1)
                    pos = (att.cumsum(1) - 1).clamp(min=0)
                    with torch.autocast("cuda", dtype=torch.bfloat16):
                        lg = model(input_ids=ids, attention_mask=att, position_ids=pos).logits
                    P = prompt_ids.shape[1]
                    lp = torch.log_softmax(lg[:, P - 1:-1].float(), -1).gather(-1, comp[mm].unsqueeze(-1)).squeeze(-1)
                    seq_logp[mm] = (lp * cmask[mm]).sum(1).cpu()
                    del lg, lp
            for j in range(len(batch)):
                ids_c = [j * G + t for t in range(G) if correct[j * G + t]]
                if len(ids_c) < 2:
                    continue
                ranked = sorted(ids_c, key=lambda t: -seq_logp[t].item())
                for rank, t in enumerate(ranked):
                    shaped[t] = rew[t] * (1 - args.beta_rank * (len(ranked) - 1 - rank) / (len(ranked) - 1))
        grouped = shaped.view(len(batch), G)
        if args.objective == "passk":
            # E112: Pass@k training (Chen et al. 2025, arXiv 2508.10751), analytical advantages on the pseudo-label
            adv = torch.tensor([passk_advantages(correct[j * G:(j + 1) * G].tolist(), args.k) for j in range(len(batch))])
        else:
            adv = ((grouped - grouped.mean(1, keepdim=True)) / (grouped.std(1, keepdim=True) + 1e-4))
        if args.share_weight:  # fragile majorities count less (RESTRAIN-style pseudo-label weighting)
            adv = adv * (torch.tensor(majority, dtype=adv.dtype) / G).unsqueeze(1)
        adv = adv.view(-1)
        live = adv.abs() > 1e-6
        info = {"step": step, "epoch": epoch, "reward": round(rew.mean().item(), 4),
                "majority": majority,
                "groups_with_signal": int(sum(adv.view(len(batch), G)[j].abs().max() > 1e-6 for j in range(len(batch)))),
                "n_groups": len(batch)}
        if live.any():
            model.train()
            idx = live.nonzero().view(-1)
            n_tok = cmask[idx].sum().clamp(min=1)
            opt.zero_grad(set_to_none=True)
            total = ent_sum = kl_sum = 0.0
            for k in range(0, len(idx), args.micro):
                m = idx[k:k + args.micro]
                ids = torch.cat([prompt_ids[m], comp[m]], 1)
                att = torch.cat([prompt_mask[m], cmask[m].long()], 1)
                pos = (att.cumsum(1) - 1).clamp(min=0)
                with torch.autocast("cuda", dtype=torch.bfloat16):
                    logits = model(input_ids=ids, attention_mask=att, position_ids=pos).logits
                P = prompt_ids.shape[1]
                lsm = torch.log_softmax(logits[:, P - 1:-1].float(), -1)
                logp = lsm.gather(-1, comp[m].unsqueeze(-1)).squeeze(-1)
                loss = -(adv[m].to("cuda").unsqueeze(1) * logp * cmask[m]).sum() / n_tok
                if args.entropy_coef:
                    # E107: entropy bonus against entropy collapse (Cui et al. 2025, arXiv 2505.22617)
                    ent = -(lsm.exp() * lsm).sum(-1)
                    loss = loss - args.entropy_coef * (ent * cmask[m]).sum() / n_tok
                    ent_sum += ((ent * cmask[m]).sum() / n_tok).item()
                if args.kl_coef:
                    # E108: KL to the frozen start model (LoRA switched off), k3 estimator as in GRPO (Shao et al. 2024)
                    with torch.no_grad():
                        for w in LORA.values():
                            w.scale, w._s = 0.0, w.scale
                        with torch.autocast("cuda", dtype=torch.bfloat16):
                            ref_logits = model(input_ids=ids, attention_mask=att, position_ids=pos).logits
                        for w in LORA.values():
                            w.scale = w._s
                        ref_lsm = torch.log_softmax(ref_logits[:, P - 1:-1].float(), -1)
                        ref = ref_lsm.gather(-1, comp[m].unsqueeze(-1)).squeeze(-1)
                        del ref_logits
                    if args.kl_type == "forward":   # KL(ref || pi), exact over the vocabulary (mass-covering)
                        kl = (ref_lsm.exp() * (ref_lsm - lsm)).sum(-1)
                    elif args.kl_type == "js":      # Jensen-Shannon between ref and pi
                        mix = torch.logsumexp(torch.stack([ref_lsm, lsm]), 0) - math.log(2)
                        kl = 0.5 * (ref_lsm.exp() * (ref_lsm - mix)).sum(-1) + 0.5 * (lsm.exp() * (lsm - mix)).sum(-1)
                        del mix
                    else:                           # reverse KL, k3 estimator on the sampled tokens (GRPO)
                        d = ref - logp
                        kl = torch.exp(d) - d - 1
                    del ref_lsm
                    loss = loss + args.kl_coef * (kl * cmask[m]).sum() / n_tok
                    kl_sum += ((kl * cmask[m]).sum() / n_tok).item()
                loss.backward()
                total += loss.item()
                del logits, logp, lsm
            gn = torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0)
            opt.step()
            info.update(loss=round(total, 5), grad_norm=round(gn.item(), 4), tokens=int(n_tok))
            if args.entropy_coef:
                info["entropy"] = round(ent_sum, 4)
            if args.kl_coef:
                info["kl"] = round(kl_sum, 5)
        history["steps"].append(info)
        if step % 5 == 0:
            print(f"step {step} ep {epoch} {info} {(time.time() - t0) / 60:.1f} min", flush=True)
        step += 1
    if epoch % args.eval_every == 0 or epoch == args.epochs:
        history["evals"][f"epoch{epoch}"] = evaluate(f"epoch {epoch}")
        save_adapter(OUT / f"adapter-epoch{epoch}")
    (OUT / "history.json").write_text(json.dumps(history, indent=1))
print(f"done in {(time.time() - t0) / 60:.1f} min", flush=True)
