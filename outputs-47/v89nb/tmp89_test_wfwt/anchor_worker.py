
# Generative AI usage: written with help from Claude (Anthropic).
import json, math, sys

import torch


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
    source, target, strength, hub, revision = sys.argv[1:]
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(hub, revision=revision)
    model = AutoModelForCausalLM.from_pretrained(hub, revision=revision, dtype=torch.bfloat16).to("cuda").eval()
    start = "\x60" * 3 + "python\n"
    stop = {i for i in range(len(tokenizer)) if "\x60" * 3 in tokenizer.decode([i])}
    stop |= {tokenizer.convert_tokens_to_ids(token) for token in ("<|im_end|>", "<|endoftext|>")}
    pad = tokenizer.convert_tokens_to_ids("<|endoftext|>")
    torch.manual_seed(2026)

    def encode(messages):
        text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        return tokenizer(text + start, add_special_tokens=False)["input_ids"]

    rows = [(row["id"], encode(row["full"]), encode(row["bare"])) for row in map(json.loads, open(source))]
    rows.sort(key=lambda row: len(row[1]))
    with open(target, "a") as file:
        for i in range(0, len(rows), 2):
            part = rows[i:i + 2]
            answers = sample(model, [(full, bare) for _, full, bare in part], [float(strength)], 40, stop, pad)
            for (name, _, _), (texts,) in zip(part, answers):
                file.write(json.dumps({"id": name, "texts": [start + tokenizer.decode(t, skip_special_tokens=True) for t in texts]}) + "\n")
            file.flush()


if __name__ == "__main__":
    main()
