"""E340, step 3: reads the internal states of a frozen model over given programs (no training, no gradients). Every program is read as plain text after its header (task, function, calls; field "prefix"); the prefix is computed once per task (cache) and
shared by all programs of the task. States at four depths (0.5, 0.75, 0.9 and the last layer) and three places: last token of the program, mean over the program, last token of the question behind it.
Usage: read340.py IN.jsonl OUT_STEM HUB REVISION [nocache]    IN: {"group", "prefix", "ids": [...], "programs": [...]}. Writes OUT_STEM.npy (float16: programs x depths x places x size) and OUT_STEM.json (ids). nocache: whole texts in every batch (models without
an ordinary cache). Written with Claude."""
import json, sys, time
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, DynamicCache
DEV = "cuda" if torch.cuda.is_available() else "cpu"
ASK = "\n\n# Does this function return exactly what the author of the task expects? Answer:"


def main():
    source, stem, hub, revision = sys.argv[1:5]; nocache = "nocache" in sys.argv; rows = [json.loads(l) for l in open(source)]; t0 = time.time()
    tok = AutoTokenizer.from_pretrained(hub, revision=revision); kw = {}
    try: model = AutoModelForCausalLM.from_pretrained(hub, revision=revision, dtype=torch.bfloat16 if DEV == "cuda" else torch.float32).to(DEV).eval()
    except ValueError:
        from transformers import AutoModelForImageTextToText; model = AutoModelForImageTextToText.from_pretrained(hub, revision=revision, dtype=torch.bfloat16 if DEV == "cuda" else torch.float32).to(DEV).eval()
    c = getattr(model.config, "text_config", None) or model.config; L, size = c.num_hidden_layers, c.hidden_size; depths = [round(L * x) for x in (.5, .75, .9, 1.0)]; print(hub, "layers", L, "size", size, "read at", depths, flush=True)
    enc = lambda s: tok.encode(s, add_special_tokens=False); ask = enc(ASK); n = sum(len(r["ids"]) for r in rows); out = np.zeros((n, 4, 3, size), np.float16); ids, at = [], 0; pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id; done = 0
    def keep(hidden, batch, shift):
        nonlocal at
        for k, x in enumerate(batch):  # x: tokens of one program; its positions start at shift[k]
            a, b = shift[k], shift[k] + len(x)
            for d, layer in enumerate(depths):
                h = hidden[layer][k]; out[at, d, 0] = h[b - 1].float().cpu().numpy(); out[at, d, 1] = h[a:b].float().mean(0).cpu().numpy(); out[at, d, 2] = h[b + len(ask) - 1].float().cpu().numpy()
            at += 1
    with torch.inference_mode():
        if nocache:
            flat = [(i, enc(r["prefix"])[-3000:], enc(p.strip("\n"))[:900]) for r in rows for i, p in zip(r["ids"], r["programs"])]; flat.sort(key=lambda x: len(x[1]) + len(x[2]))
            for s in range(0, len(flat), 16):
                b = flat[s:s + 16]; seqs = [p + x + ask for _, p, x in b]; w = max(map(len, seqs)); x = torch.tensor([q + [pad] * (w - len(q)) for q in seqs], device=DEV); m = torch.tensor([[1] * len(q) + [0] * (w - len(q)) for q in seqs], device=DEV)
                h = model(input_ids=x, attention_mask=m, output_hidden_states=True, use_cache=False, logits_to_keep=1).hidden_states; keep(h, [y for _, _, y in b], [len(p) for _, p, _ in b]); ids += [i for i, _, _ in b]
                if s // 16 % 50 == 0: print(f"{s + len(b)}/{len(flat)}, {(time.time() - t0) / 60:.1f} min", flush=True)
        else:
            for g, r in enumerate(rows):
                head = enc(r["prefix"])[-5000:]; past = model(input_ids=torch.tensor([head], device=DEV), use_cache=True, logits_to_keep=1).past_key_values; layers = [(l.keys, l.values) for l in past.layers]; order = sorted(range(len(r["ids"])), key=lambda k: len(r["programs"][k]))
                for s in range(0, len(order), 24):
                    part = [enc(r["programs"][k].strip("\n"))[:900] for k in order[s:s + 24]]; seqs = [x + ask for x in part]; w = max(map(len, seqs)); cache = DynamicCache()
                    for j, (a, v) in enumerate(layers): cache.update(a.expand(len(seqs), -1, -1, -1), v.expand(len(seqs), -1, -1, -1), j)
                    x = torch.tensor([q + [pad] * (w - len(q)) for q in seqs], device=DEV); m = torch.tensor([[1] * (len(head) + len(q)) + [0] * (w - len(q)) for q in seqs], device=DEV)
                    h = model(input_ids=x, attention_mask=m, past_key_values=cache, use_cache=True, output_hidden_states=True, logits_to_keep=1).hidden_states; keep(h, part, [0] * len(part)); ids += [r["ids"][k] for k in order[s:s + 24]]
                if g % 100 == 0: print(f"{g + 1}/{len(rows)} tasks, {at} programs, {(time.time() - t0) / 60:.1f} min", flush=True)
    assert at == n == len(ids); np.save(stem + ".npy", out); json.dump({"ids": ids, "depths": depths, "hub": hub}, open(stem + ".json", "w")); print(f"done: {n} programs, {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
