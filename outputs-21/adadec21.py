"""E51: uncertainty-guided adaptive decoding (a simplified AdaDec, arXiv 2506.08980) for the <=2B models.

Greedy decoding, except at steps where the next-token entropy is at least TAU (nats): there the top-K tokens are
each extended greedily for L more tokens, and the token whose continuation has the highest mean log-probability
(the token itself included) is kept. Only that one token is committed; decoding then goes on greedily.
AdaDec learns its threshold per model; here a few fixed thresholds are compared on the 131 benchmark tasks.
Same prompt as bench21 (system prompt + the 3 V3 few-shot examples). One answer per task, batch size 1.

  python adadec21.py <tag> <hub id> [--taus 0.5 1.0 1.5] [--k 3] [--look 8]
Writes raw-21_<tag>-adadec.jsonl ({"task_id", "tau=..": answer, "stats"}) and prints accuracy per threshold,
next to greedy (tau = inf) from the same loop.
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, copy, json, os, random, time
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
OUT = ROOT / "outputs-21"
ap = argparse.ArgumentParser()
ap.add_argument("tag"); ap.add_argument("hub_id")
ap.add_argument("--taus", type=float, nargs="+", default=[0.5, 1.0, 1.5])
ap.add_argument("--k", type=int, default=3)
ap.add_argument("--look", type=int, default=8)
ap.add_argument("--max-new", type=int, default=512)
ap.add_argument("--limit", type=int, default=0)
args = ap.parse_args()

os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", str(OUT))
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

SEED = 2026
SYSTEM = ("Return only concise Python source. Define the requested function with its exact name. "
          "Include any required standard-library imports. Follow all rules and edge cases. "
          "Do not include a docstring, test or explanation.")  # bench21 "base"
SHOTS = random.Random(SEED).sample(g["train_rows"], 3)
shot_ids = {s["task_id"] for s in SHOTS}
rows = [dict(r, split="dev") for r in g["dev_rows"]] + \
       [dict(r, split="train") for r in g["train_rows"] if r["task_id"] not in shot_ids]
if args.limit:
    rows = rows[: args.limit]


def chat(row):
    m = [{"role": "system", "content": SYSTEM}]
    for s in SHOTS:
        m += [{"role": "user", "content": s["prompt"]},
              {"role": "assistant", "content": "```python\n" + s["code"].expandtabs(4).strip() + "\n```"}]
    return m + [{"role": "user", "content": row["prompt"]}]


tok = AutoTokenizer.from_pretrained(args.hub_id)
model = AutoModelForCausalLM.from_pretrained(args.hub_id, dtype=torch.bfloat16).to("cuda").eval()
model.requires_grad_(False)
eos = model.generation_config.eos_token_id
eos = set(eos if isinstance(eos, (list, tuple)) else [eos if eos is not None else tok.eos_token_id])
for t in ("<|im_end|>", "<|EOT|>", "<|endoftext|>", "<|eot_id|>"):
    i = tok.convert_tokens_to_ids(t)
    if isinstance(i, int) and i != tok.unk_token_id:
        eos.add(i)


@torch.inference_mode()
def step(ids, cache):
    o = model(input_ids=ids, past_key_values=cache, use_cache=True)
    return torch.log_softmax(o.logits[0, -1].float(), -1), o.past_key_values


@torch.inference_mode()
def decode(prompt_ids, tau):
    """Greedy with lookahead at uncertain steps. Returns (text, number of steps, number of pauses, changed)."""
    logp, cache = step(prompt_ids, None)
    out, pauses, changed = [], 0, 0
    while len(out) < args.max_new:
        p = logp.exp()
        ent = -(p * logp).sum().item()
        top = torch.topk(logp, args.k)
        choice = top.indices[0].item()
        if ent >= tau:
            pauses += 1
            best = None
            for lp0, t0 in zip(top.values.tolist(), top.indices.tolist()):
                total, n = lp0, 1
                if t0 not in eos:
                    c = copy.deepcopy(cache)
                    lp, c = step(torch.tensor([[t0]], device="cuda"), c)
                    for _ in range(args.look):
                        v, t = lp.max(-1)
                        total += v.item(); n += 1
                        if t.item() in eos:
                            break
                        lp, c = step(t.view(1, 1), c)
                    del c
                score = total / n
                if best is None or score > best[0]:
                    best = (score, t0)
            changed += best[1] != choice
            choice = best[1]
        if choice in eos:
            break
        out.append(choice)
        logp, cache = step(torch.tensor([[choice]], device="cuda"), cache)
    return tok.decode(out, skip_special_tokens=True), len(out), pauses, changed


taus = [float("inf")] + args.taus
names = ["greedy" if t == float("inf") else f"tau={t:g}" for t in taus]
score = {n: {"all": 0, "dev": 0, "steps": 0, "pauses": 0, "changed": 0} for n in names}
t0 = time.time()
with open(OUT / f"raw-21_{args.tag}-adadec.jsonl", "w") as log:
    for r in rows:
        text = tok.apply_chat_template(chat(r), tokenize=False, add_generation_prompt=True)
        ids = tok(text, add_special_tokens=False, return_tensors="pt").input_ids.to("cuda")
        rec = {"task_id": r["task_id"], "stats": {}}
        for tau, n in zip(taus, names):
            ans, steps, pauses, changed = decode(ids, tau)
            ok = g["passes_dev"](r, g["clean_code"](ans, r))
            s = score[n]; s["all"] += ok; s["dev"] += ok and r["split"] == "dev"
            s["steps"] += steps; s["pauses"] += pauses; s["changed"] += changed
            rec[n] = ans; rec["stats"][n] = [steps, pauses, changed, ok]
        log.write(json.dumps(rec) + "\n"); log.flush()
mins = (time.time() - t0) / 60
for n, s in score.items():
    print(f"{args.tag} {n:8s}: {s['all']}/{len(rows)} (dev {s['dev']}/31) | paused at {s['pauses']}/{s['steps']} steps "
          f"({s['pauses'] / max(s['steps'], 1):.1%}), changed the token {s['changed']} times", flush=True)
print(f"{args.tag}: {mins:.1f} min", flush=True)
