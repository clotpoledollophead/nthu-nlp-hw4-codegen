"""Merge a saved peft LoRA adapter into its base model without peft (W <- W + alpha/r * B A) and save a plain
checkpoint with the base model's tokenizer files. Used for E56 (the E30 GRPO adapters).
Usage: python merge_lora.py <adapter dir> <out dir> [--trust]
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, shutil, sys
from pathlib import Path

import torch
from huggingface_hub import snapshot_download
from safetensors import safe_open
from transformers import AutoModelForCausalLM

adapter, out = Path(sys.argv[1]), Path(sys.argv[2])
trust = "--trust" in sys.argv
cfg = json.loads((adapter / "adapter_config.json").read_text())
assert not cfg.get("use_rslora") and not cfg.get("fan_in_fan_out")
scale = cfg["lora_alpha"] / cfg["r"]
base = cfg["base_model_name_or_path"]
base_dir = Path(base) if base.startswith("/") else Path(snapshot_download(base, local_files_only=True))
model = AutoModelForCausalLM.from_pretrained(base_dir, dtype=torch.bfloat16, trust_remote_code=trust)
mods = dict(model.named_modules())
n = 0
with safe_open(adapter / "adapter_model.safetensors", "pt") as f, torch.no_grad():
    for k in f.keys():
        if not k.endswith("lora_A.weight"):
            continue
        name = k[len("base_model.model."):-len(".lora_A.weight")]
        A = f.get_tensor(k).float(); B = f.get_tensor(k.replace("lora_A", "lora_B")).float()
        lin = mods[name]
        lin.weight += (B @ A * scale).to(lin.weight.dtype)
        n += 1
assert n == len([k for k in mods if any(k.endswith(t) for t in cfg["target_modules"])]), "not every target merged"
out.mkdir(parents=True, exist_ok=True)
model.save_pretrained(out)
for p in base_dir.iterdir():
    if p.is_file() and not p.name.endswith((".safetensors", ".bin")) and p.name != "config.json" \
            and not p.name.startswith("model.safetensors"):
        shutil.copy(p, out / p.name)
print(f"merged {n} LoRA layers (scale {scale}) from {adapter} into {base} -> {out}")
