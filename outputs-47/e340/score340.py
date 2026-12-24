"""E340b: scores programs with an open reward model for code (CodeScaler; inference only). Text as on its model card: user = task description, function and calls, assistant = program. Usage: score340.py IN.jsonl OUT.json HUB. Written with Claude."""
import json, sys, time
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer


def main():
    source, target, hub = sys.argv[1:4]; rows = [json.loads(l) for l in open(source)]; tok = AutoTokenizer.from_pretrained(hub); model = AutoModelForSequenceClassification.from_pretrained(hub, dtype=torch.bfloat16).to("cuda").eval(); t0 = time.time()
    if tok.pad_token_id is None: tok.pad_token = tok.eos_token
    model.config.pad_token_id = tok.pad_token_id; tok.padding_side = "right"
    J = [(i, tok.apply_chat_template([{"role": "user", "content": r["question"]}, {"role": "assistant", "content": p.strip("\n")}], tokenize=False)) for r in rows for i, p in zip(r["ids"], r["programs"])]; J.sort(key=lambda x: len(x[1])); out = {}
    with torch.inference_mode():
        for s in range(0, len(J), 32):
            b = J[s:s + 32]; x = tok([t for _, t in b], return_tensors="pt", padding=True, truncation=True, max_length=2048, add_special_tokens=False).to("cuda"); v = model(**x).logits[:, 0].float().tolist(); out.update({i: round(a, 4) for (i, _), a in zip(b, v)})
            if s // 32 % 50 == 0: print(f"{s + len(b)}/{len(J)}, {(time.time() - t0) / 60:.1f} min", flush=True)
    json.dump(out, open(target, "w")); print("done", len(out), f"{(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
