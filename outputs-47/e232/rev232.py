"""E232: log-probability of the real description after many examples and one option (its program or its results). The examples are computed once and kept in the cache.
Saves for every item: lp = description, body = the option's own text (how usual such a program is), n = tokens of the description. Usage: rev232.py IN.jsonl OUT.jsonl MODEL REVISION. Written with Claude."""
import copy, json, sys, time
from itertools import groupby
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, DynamicCache
source, target, hub, rev = sys.argv[1:]; H = Path(__file__).resolve().parent; heads = json.load(open(H / "heads232.json")); rows = [json.loads(l) for l in open(source)]
done = {json.loads(l)["id"] for l in open(target)} if Path(target).exists() else set(); rows = [r for r in rows if r["id"] not in done]
tok = AutoTokenizer.from_pretrained(hub, revision=rev); enc = lambda s: tok(s, add_special_tokens=False)["input_ids"]
model = AutoModelForCausalLM.from_pretrained(hub, revision=rev, dtype=torch.bfloat16, device_map={"": 0}).eval(); t0 = time.time(); print("loaded", type(model).__name__, f"{torch.cuda.memory_allocated() / 1e9:.1f} GB", flush=True)
with open(target, "a") as f, torch.inference_mode():
    for name, group in groupby(rows, key=lambda r: r["head"]):
        ids = enc(heads[name]); cache = DynamicCache(config=model.config); L = len(ids); n = 0
        for i in range(0, L, 2048): cache = model(torch.tensor([ids[i:i + 2048]], device=0), past_key_values=cache, use_cache=True, logits_to_keep=1).past_key_values
        crop = all(type(x).__name__ in ("DynamicLayer",) for x in cache.layers); print(name, L, "tokens of examples | cache can be cut back:", crop, flush=True)
        for r in group:
            b, t = enc(r["body"] + "\nDescription:"), enc(r["target"]); x = torch.tensor([b + t], device=0); c = cache if crop else copy.deepcopy(cache)
            z = torch.log_softmax(model(x, past_key_values=c, use_cache=True).logits[0, :-1].float(), -1).gather(1, x[0, 1:, None])[:, 0]; f.write(json.dumps({"id": r["id"], "lp": z[len(b) - 1:].sum().item(), "body": z[:len(b) - 1].sum().item(), "n": len(t)}) + "\n"); n += 1
            if crop: cache.crop(L)
            if n in (1, 20): print(f"  item {n}: {z[len(b) - 1:].sum().item():.2f}", f"{(time.time() - t0):.0f} s, {torch.cuda.max_memory_allocated() / 1e9:.1f} GB", flush=True)
        f.flush(); print(f"  {n} items, {(time.time() - t0) / 60:.1f} min", flush=True)
