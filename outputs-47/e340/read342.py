"""E342, step 2: Qwen3.5-9B reads a comparison (description, calls, Result A, Result B) and a question; its internal states right before the answer letter are saved (no text is generated, no gradients), with the probabilities of the letters A and B there.
Usage: read342.py OUT_STEM IN.jsonl [IN.jsonl ...]. Writes OUT_STEM.npy (float16: texts x 4 depths x size) and OUT_STEM.json (ids, p). Written with Claude."""
import json, sys, time
import numpy as np
import torch
from transformers import AutoTokenizer
HUB, REV = "Qwen/Qwen3.5-9B", "c202236235762e1c871ad0ccb60c8ee5ba337b9a"
ASK = "\n\nThe description was written for a function of one author. Which result does the author's function return, A or B? Answer with one letter."


def main():
    stem, files = sys.argv[1], sys.argv[2:]; rows = [json.loads(l) for f in files for l in open(f)]; t0 = time.time(); tok = AutoTokenizer.from_pretrained(HUB, revision=REV)
    from transformers import AutoModelForImageTextToText, AutoModelForCausalLM
    try: model = AutoModelForCausalLM.from_pretrained(HUB, revision=REV, dtype=torch.bfloat16).to("cuda").eval()
    except ValueError: model = AutoModelForImageTextToText.from_pretrained(HUB, revision=REV, dtype=torch.bfloat16).to("cuda").eval()
    c = getattr(model.config, "text_config", None) or model.config; L, size = c.num_hidden_layers, c.hidden_size; depths = [round(L * x) for x in (.5, .75, .9, 1.0)]; print("layers", L, "size", size, "read at", depths, flush=True)
    def ids(r):
        x = tok.apply_chat_template([{"role": "user", "content": r["text"] + ASK}], tokenize=True, add_generation_prompt=True, enable_thinking=False); x = list(x["input_ids"]) if hasattr(x, "keys") else list(x); return (x + tok.encode("Answer:", add_special_tokens=False))[-4000:]
    J = sorted(((ids(r), r["id"]) for r in rows), key=lambda x: len(x[0])); letters = [[tok.encode(f, add_special_tokens=False)[0] for f in (l, " " + l)] for l in "AB"]; pad = tok.pad_token_id or 0; out = np.zeros((len(J), 4, size), np.float16); P = []
    text = next(m for n, m in model.named_modules() if hasattr(m, "layers") and hasattr(m, "norm") and len(m.layers) == L); got = {}  # only the states at the last token of every text are kept
    def hook(name):
        def f(module, inputs, output): h = output[0] if isinstance(output, tuple) else output; got[name] = h[got["k"], got["at"]].float()
        return f
    for d in depths: (text.norm if d == L else text.layers[d - 1]).register_forward_hook(hook(d))
    head = model.get_output_embeddings()
    with torch.inference_mode():
        s = 0
        while s < len(J):
            n = max(1, min(32, 12000 // len(J[min(s + 31, len(J) - 1)][0]))); b = J[s:s + n]; w = max(len(x) for x, _ in b); x = torch.tensor([q + [pad] * (w - len(q)) for q, _ in b], device="cuda"); m = torch.tensor([[1] * len(q) + [0] * (w - len(q)) for q, _ in b], device="cuda")
            got["at"] = torch.tensor([len(q) - 1 for q, _ in b], device="cuda"); got["k"] = torch.arange(len(b), device="cuda"); model(input_ids=x, attention_mask=m, use_cache=False, logits_to_keep=1)
            for i, d in enumerate(depths): out[s:s + len(b), i] = got[d].cpu().numpy()
            p = head(got[L].to(head.weight.dtype)).float().softmax(-1); P += [[float(p[i, t].sum()) for t in letters] for i in range(len(b))]; s += len(b)
            if (s // 320) != ((s - len(b)) // 320): print(f"{s}/{len(J)}, {(time.time() - t0) / 60:.1f} min", flush=True)
    np.save(stem + ".npy", out); json.dump({"ids": [i for _, i in J], "p": P, "depths": depths}, open(stem + ".json", "w")); print(f"done: {len(J)} texts, {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
