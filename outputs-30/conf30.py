"""E69: confidence of every saved answer, for confidence-weighted voting (CISC, Taubenfeld et al. 2025) and
confidence filtering (DeepConf, Fu et al. 2025). One model re-reads every answer of the given sets under the V21
prompt (teacher forcing, no generation) and stores per answer:
  n        answer tokens
  lp       mean log-prob of the answer's tokens
  lp_min8  lowest mean log-prob over any 8-token window
  conf     DeepConf token confidence = -(mean log-prob of the 20 most likely tokens), averaged over the answer
  conf_min8 lowest 8-token-window mean of that confidence; conf_tail mean over the last 8 tokens
Usage: conf30.py <scorer tag: seed-coder-8b | coder-7b> <set tag> [<set tag> ...]
Output: outputs-30/conf30_<scorer>.json  {task_id: {sha1(answer text): stats}} (merged with earlier runs)
"""
# Generative AI usage: written with help from Claude (Anthropic).
import hashlib, json, os, sys, time
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); O21 = ROOT / "outputs-21"; OUT = ROOT / "outputs-30"
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(OUT)
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538.ipynb").read_text()); g = {}
for i in (3, 5):
    exec("".join(nb["cells"][i]["source"]), g)
import torch

HUB = {"seed-coder-8b": "/workspace/hf_cache/models/Seed-Coder-8B-Instruct", "coder-7b": "Qwen/Qwen2.5-Coder-7B-Instruct"}
scorer, sets = sys.argv[1], sys.argv[2:]
by_id = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}
out_p = OUT / f"conf30_{scorer}.json"
res = json.loads(out_p.read_text()) if out_p.exists() else {}
key = lambda text: hashlib.sha1(text.encode()).hexdigest()[:16]

jobs = {}
for tag in sets:
    for x in map(json.loads, open(O21 / f"raw-21_{tag}.jsonl")):
        t = x["task_id"]
        if t not in by_id:
            continue
        for a in x["greedy"] + x["samples"] + x.get("beams", []):
            if key(a) not in res.get(t, {}):
                jobs.setdefault(t, {})[key(a)] = a
print(f"{scorer}: {sum(map(len, jobs.values()))} answers to score in {len(jobs)} tasks", flush=True)

from transformers import AutoModelForCausalLM, AutoTokenizer
tok = AutoTokenizer.from_pretrained(HUB[scorer])
model = AutoModelForCausalLM.from_pretrained(HUB[scorer], dtype=torch.bfloat16).to("cuda").eval()
model.requires_grad_(False)
pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id


def win_min(x, w=8):
    if len(x) <= w:
        return float(x.mean())
    return float(x.unfold(0, w, 1).mean(1).min())


@torch.inference_mode()
def score(prefix_ids, answers, batch=8):
    out = []
    for i in range(0, len(answers), batch):
        conts = [tok(a, add_special_tokens=False).input_ids or [tok.eos_token_id] for a in answers[i:i + batch]]
        seqs = [prefix_ids + c for c in conts]
        L = max(map(len, seqs)); k = max(map(len, conts)) + 1
        ids = torch.full((len(seqs), L), pad, dtype=torch.long); att = torch.zeros((len(seqs), L), dtype=torch.long)
        for j, s in enumerate(seqs):  # right padding: the prompt is the same length for every answer
            ids[j, :len(s)] = torch.tensor(s); att[j, :len(s)] = 1
        ids, att = ids.cuda(), att.cuda()
        logits = model(input_ids=ids, attention_mask=att).logits
        P = len(prefix_ids)
        for j, c in enumerate(conts):
            lg = logits[j, P - 1:P - 1 + len(c)].float()
            lp = torch.log_softmax(lg, -1)
            tgt = torch.tensor(c, device=lp.device)
            tok_lp = lp.gather(1, tgt[:, None])[:, 0]
            conf = -lp.topk(20, -1).values.mean(-1)
            out.append(dict(n=len(c), lp=float(tok_lp.mean()), lp_min8=win_min(tok_lp), conf=float(conf.mean()),
                            conf_min8=win_min(conf), conf_tail=float(conf[-8:].mean())))
        del logits
    return out


t0 = time.time()
for n, (t, items) in enumerate(jobs.items()):
    prefix = tok.apply_chat_template(g["chat_messages"](by_id[t]), tokenize=False, add_generation_prompt=True)
    prefix_ids = tok(prefix, add_special_tokens=False).input_ids
    keys, texts = list(items), list(items.values())
    res.setdefault(t, {}).update(dict(zip(keys, score(prefix_ids, texts))))
    if n % 20 == 0:
        print(f"  {n}/{len(jobs)} tasks, {(time.time() - t0) / 60:.1f} min", flush=True)
        out_p.write_text(json.dumps(res))
out_p.write_text(json.dumps(res))
print(f"{scorer}: done in {(time.time() - t0) / 60:.1f} min", flush=True)
