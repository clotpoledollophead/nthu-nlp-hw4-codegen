"""E59: average several merged LoRA checkpoints of the same base model. Each is W + D_k, so the average is
W + mean_k D_k: the mean of the LoRA updates (task-arithmetic merge with weight 1/K). Copies the non-weight files.
Usage: python avg_ckpt.py <out dir> <ckpt dir> <ckpt dir> ...
"""
# Generative AI usage: written with help from Claude (Anthropic).
import shutil, sys
from pathlib import Path

import torch
from safetensors.torch import load_file, save_file

out, srcs = Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]]
files = sorted(p.name for p in srcs[0].glob("*.safetensors"))
out.mkdir(parents=True, exist_ok=True)
for f in files:
    parts = [load_file(s / f) for s in srcs]
    avg = {k: (sum(p[k].float() for p in parts) / len(parts)).to(parts[0][k].dtype) for k in parts[0]}
    save_file(avg, out / f, metadata={"format": "pt"})
for p in srcs[0].iterdir():
    if p.is_file() and not p.name.endswith(".safetensors"):
        shutil.copy(p, out / p.name)
print(f"averaged {len(srcs)} checkpoints ({len(files)} weight files) -> {out}")
