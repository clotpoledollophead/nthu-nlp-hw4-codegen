"""E230: downloads a public model without an account token (weights as safetensors, configs, tokenizer; no code is executed). Usage: get230.py REPO. Written with Claude."""
import sys, time
from huggingface_hub import HfApi, snapshot_download
r = sys.argv[1]; t = time.time(); rev = HfApi(token=False).model_info(r).sha
p = snapshot_download(r, revision=rev, token=False, allow_patterns=["*.safetensors", "*.json", "*.txt", "*.jinja", "*.model", "README.md", "LICENSE*"], ignore_patterns=["*onnx*", "consolidated*", "original/*"], max_workers=6); print(r, rev, p, f"{(time.time() - t) / 60:.1f} min")
