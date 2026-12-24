"""E329: programs of Qwen2.5-Coder-7B-Instruct in which the description counts more ("prompt anchoring", Tian & Zhang, Selective Prompt Anchoring for Code Generation, ICML 2025, arXiv:2408.09121; the same idea as context-aware decoding).
At every token the model reads two prompts: the usual one (description, header, calls, task) and the same one without the description, which shows what the names and the calls alone suggest. The sampled scores are
bare + strength * (full - bare); strength 1 is the usual sampling. Only tokens with at least 2 % of the usual prompt's best probability may be chosen, so the code stays well formed. Temperature 0.8, top-p 0.95 as in step 1.
Weights unchanged, inference only. The results are only new rivals for step 9, never votes. Usage: anchor329.py MODE STRENGTHS N OUT_PREFIX [TASK,TASK]   (MODE lab = disputed labelled tasks with exact sentences, test = disputed exact
descriptions of the test) -> OUT_PREFIX.STRENGTH.jsonl with {"id": "MODE|TASK", "texts": [N programs]}. Resumable. Env SMALL=model runs the loop on the CPU with a small model (only to test the code). Written with Claude."""
import json, math, os, sys, time
from pathlib import Path
import torch
HERE = Path(__file__).resolve().parent; MODEL, REV = "Qwen/Qwen2.5-Coder-7B-Instruct", "c03e6d358207e414f1eca0bb1891e29f1db0e242"; START = "```python\n"


@torch.inference_mode()
def sample(model, pairs, strengths, n, stop, pad, limit=500, temperature=0.8, top_p=0.95, floor=0.02, every=24):
    """n answers for every pair (full prompt, prompt without the description) and every strength -> [pair][strength][answer] token lists"""
    dev = model.device; K = len(pairs); P = [f for f, _ in pairs] + [b for _, b in pairs]; width = max(map(len, P)); m = len(strengths) * n; N = K * m
    ids = torch.full((2 * K, width), pad, device=dev); mask = torch.zeros_like(ids)
    for i, p in enumerate(P): ids[i, width - len(p):] = torch.tensor(p, device=dev); mask[i, width - len(p):] = 1
    out = model(input_ids=ids, attention_mask=mask, position_ids=(mask.cumsum(-1) - 1).clamp(min=0), use_cache=True, logits_to_keep=1); cache = out.past_key_values; cache.batch_repeat_interleave(m)
    logits = out.logits[:, -1].repeat_interleave(m, 0); mask = mask.repeat_interleave(m, 0); w = torch.tensor(strengths, device=dev, dtype=torch.float32).repeat_interleave(n).repeat(K)[:, None]
    rows = torch.arange(N, device=dev); done = torch.zeros(N, dtype=torch.bool, device=dev); text = [[] for _ in range(N)]; stopset = torch.zeros(logits.shape[-1], dtype=torch.bool, device=dev); stopset[torch.tensor(sorted(stop), device=dev)] = True
    for step in range(limit):
        k = len(rows); full, bare = logits[:k].float(), logits[k:].float(); best = full.max(-1, keepdim=True).values; z = (bare + w * (full - bare)).masked_fill(full < best + math.log(floor), float("-inf")) / temperature
        z, idx = z.topk(64, dim=-1); p = z.softmax(-1); p = p.masked_fill(p.cumsum(-1) - p >= top_p, 0.0); new = idx.gather(-1, torch.multinomial(p, 1))[:, 0]
        new = torch.where(done, torch.full_like(new, pad), new); was = done.clone(); done |= stopset[new]
        for r, t, d in zip(rows.tolist(), new.tolist(), was.tolist()):
            if not d: text[r].append(t)
        if done.all(): break
        mask = torch.cat([mask, torch.ones_like(mask[:, :1])], 1)
        if step % every == every - 1 and done.float().mean() > 0.15:  # finished answers leave the batch
            live = (~done).nonzero()[:, 0]; both = torch.cat([live, live + k]); cache.batch_select_indices(both); mask = mask[both]; rows, w, new, done = rows[live], w[live], new[live], done[live]
        out = model(input_ids=torch.cat([new, new])[:, None], attention_mask=mask, position_ids=mask.sum(-1, keepdim=True) - 1, past_key_values=cache, use_cache=True); logits = out.logits[:, -1]
    return [[[text[i * m + s * n + j] for j in range(n)] for s in range(len(strengths))] for i in range(K)]


def main():
    mode, strengths, n, prefix = sys.argv[1], [float(x) for x in sys.argv[2].split(",")], int(sys.argv[3]), sys.argv[4]; only = set(sys.argv[5].split(",")) if len(sys.argv) > 5 else None; small = os.environ.get("SMALL")
    from transformers import AutoModelForCausalLM, AutoTokenizer
    rows = [r for r in map(json.loads, open(HERE / "in329.jsonl")) if r["id"].split("|")[0] == {"lab": "style"}.get(mode, mode) and (not only or r["id"].split("/")[1] in only)]
    files = {s: Path(f"{prefix}.{s:g}.jsonl") for s in strengths}; have = [{json.loads(l)["id"] for l in open(f)} if f.exists() else set() for f in files.values()]; rows = [r for r in rows if not all(r["id"] in h for h in have)]
    tok = AutoTokenizer.from_pretrained(small or MODEL, revision=None if small else REV); model = AutoModelForCausalLM.from_pretrained(small or MODEL, revision=None if small else REV, dtype=torch.float32 if small else torch.bfloat16).to("cpu" if small else "cuda").eval()
    ends = {i for i in range(len(tok)) if "```" in tok.decode([i])} | {tok.convert_tokens_to_ids(t) for t in ("<|im_end|>", "<|endoftext|>")}; pad = tok.convert_tokens_to_ids("<|endoftext|>"); torch.manual_seed(2026)
    ids = lambda text: tok(tok.apply_chat_template([{"role": "user", "content": text}], tokenize=False, add_generation_prompt=True) + START, add_special_tokens=False)["input_ids"]
    rows = sorted(((r, ids(r["full"]), ids(r["bare"])) for r in rows), key=lambda x: len(x[1])); t0 = time.time(); size = max(1, 80 // (n * len(strengths))); count = 0; out = {s: open(f, "a") for s, f in files.items()}
    for i in range(0, len(rows), size):
        part = rows[i:i + size]; X = sample(model, [(f, b) for _, f, b in part], strengths, n, ends, pad, limit=40 if small else 500)
        for (r, _, _), per in zip(part, X):
            for s, answers in zip(strengths, per):
                count += sum(map(len, answers)); out[s].write(json.dumps({"id": r["id"], "texts": [START + tok.decode(a, skip_special_tokens=True) for a in answers]}) + "\n"); out[s].flush()
        print(f"{min(i + size, len(rows))}/{len(rows)} tasks, {(time.time() - t0) / 60:.1f} min, {count} tokens", flush=True)


if __name__ == "__main__":
    main()
