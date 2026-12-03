"""Does Seed-Coder-8B behave in fp16 (Kaggle T4 has no bf16)? Greedy on the 31 dev tasks, V3 prompt, vs bf16."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, os, sys
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-21.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(ROOT / "outputs-v21/fp16")
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
# the prompt helpers from cell 5 without loading anything
cell5 = src(5)
g.update(random=__import__("random"), SEED=2026)
exec(cell5[cell5.index("SYSTEM_PROMPT ="):cell5.index("def find_attached")], g)

name = "ByteDance-Seed/Seed-Coder-8B-Instruct"
tok = AutoTokenizer.from_pretrained(name, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float16, device_map="cuda:0").eval()
bf16 = {r["task_id"]: r["greedy"][0] for r in map(json.loads, open(ROOT / "outputs-21/raw-21_seed-coder-8b.jsonl"))}
same = ok16 = ok_bf = bad = 0
rows = g["dev_rows"]
for i in range(0, len(rows), 8):
    b = rows[i:i + 8]
    prompts = [tok.apply_chat_template(g["chat_messages"](r), tokenize=False, add_generation_prompt=True) for r in b]
    enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda:0")
    with torch.inference_mode():
        out = model.generate(**enc, do_sample=False, max_new_tokens=512, pad_token_id=tok.pad_token_id or tok.eos_token_id)
    texts = tok.batch_decode(out[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
    for r, t in zip(b, texts):
        same += t.strip() == bf16[r["task_id"]].strip()
        bad += ("```" not in t) or ("def " not in t)
        ok16 += g["passes_dev"](r, g["clean_code"](t, r))
        ok_bf += g["passes_dev"](r, g["clean_code"](bf16[r["task_id"]], r))
print(f"fp16 greedy dev {ok16}/31 vs bf16 {ok_bf}/31; identical text {same}/31; malformed {bad}/31")
