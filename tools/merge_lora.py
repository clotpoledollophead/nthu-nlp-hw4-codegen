"""Merge a PEFT LoRA adapter into its base model by hand (W += alpha/r * B @ A) and save a full model folder.

Avoids peft version mismatches. Usage: python merge_lora.py <adapter dir> <base hub id> <out dir>
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, shutil, sys
from pathlib import Path

import torch
from safetensors import safe_open
from transformers import AutoModelForCausalLM

adapter, base, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
cfg = json.loads((adapter / "adapter_config.json").read_text())
assert not cfg.get("use_dora") and not cfg.get("use_rslora") and not cfg.get("rank_pattern") and not cfg.get("alpha_pattern")
scale = cfg["lora_alpha"] / cfg["r"]
model = AutoModelForCausalLM.from_pretrained(base, dtype=torch.float32)
params = dict(model.named_parameters())
f = safe_open(adapter / "adapter_model.safetensors", "pt")
n = 0
for k in f.keys():
    if ".lora_A." not in k:
        continue
    A, B = f.get_tensor(k).float(), f.get_tensor(k.replace(".lora_A.", ".lora_B.")).float()
    name = k.replace("base_model.model.", "", 1).replace(".lora_A.weight", ".weight")
    with torch.no_grad():
        params[name].add_(scale * (B @ A))
    n += 1
print(f"merged {n} LoRA pairs (scale {scale}) into {base}")
model.to(torch.bfloat16).save_pretrained(out)
for p in adapter.iterdir():  # tokenizer + chat template from the adapter repo
    if p.name not in ("adapter_model.safetensors", "adapter_config.json", "README.md") and p.is_file():
        shutil.copy(p, out / p.name)
(out / ".source").write_text(f"{base} + LoRA {adapter}\n")
print("saved", out)
