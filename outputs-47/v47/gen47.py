"""V47 steps 1 and 2 candidate sampling (REPRODUCE.md "生成", transformers).
  step1: Qwen2.5-Coder-1.5B-Instruct + the best SFT adapter merged, system + task, 10 samples per task
  step2: Qwen2.5-Coder-7B-Instruct, Jaccard 3-shot + call list, 20 samples per task
bf16, left padding, GenerationConfig with pad/eos only, do_sample T=0.8 top_p 0.95, 512 new tokens, one task per
generate call; random.seed / torch.manual_seed(--seed) right before the model load.
Tasks: dev 31 + test 600 (or --part i/k for a split across GPUs). Output jsonl {task_id, samples}, resumable.
Usage: python gen47.py step1|step2 OUT.jsonl --seed S [--adapter DIR] [--part 0/2] [--limit N] [--dry]"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, json, random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common47 import TASKS, chat_15b, chat_7b

ap = argparse.ArgumentParser(); ap.add_argument("step", choices=["step1", "step2"]); ap.add_argument("out")
ap.add_argument("--seed", type=int, required=True); ap.add_argument("--adapter")
ap.add_argument("--part", default="0/1"); ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--dry", action="store_true")
ap.add_argument("--ids", help="E-val: only the task ids listed in this file (one per line)")
args = ap.parse_args()

i, k = map(int, args.part.split("/"))
rows = TASKS[i::k] if k > 1 else TASKS
if args.ids:
    keep = set(Path(args.ids).read_text().split())
    rows = [r for r in rows if r["task_id"] in keep]
rows = rows[: args.limit] if args.limit else rows
done = {json.loads(l)["task_id"] for l in open(args.out)} if Path(args.out).exists() else set()
rows = [r for r in rows if r["task_id"] not in done]
chat, N = (chat_15b, 10) if args.step == "step1" else (chat_7b, 20)

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig

HUB = {"step1": "Qwen/Qwen2.5-Coder-1.5B-Instruct", "step2": "Qwen/Qwen2.5-Coder-7B-Instruct"}[args.step]
tok = AutoTokenizer.from_pretrained(HUB, padding_side="left")
if args.dry:
    print(tok.apply_chat_template(chat(rows[0]), tokenize=False, add_generation_prompt=True)); raise SystemExit
assert args.step == "step2" or args.adapter, "step1 needs the SFT adapter"
random.seed(args.seed); torch.manual_seed(args.seed)
model = AutoModelForCausalLM.from_pretrained(HUB, torch_dtype=torch.bfloat16).to("cuda")
if args.adapter:
    from peft import PeftModel
    model = PeftModel.from_pretrained(model, args.adapter).merge_and_unload()
model.eval()
GC = GenerationConfig(pad_token_id=tok.pad_token_id, eos_token_id=tok.eos_token_id)
print(f"{args.step} {HUB} seed {args.seed} part {args.part}: {len(rows)} tasks to do ({len(done)} done)", flush=True)
t0 = time.time()
with open(args.out, "a") as f:
    for j, r in enumerate(rows):
        p = tok.apply_chat_template(chat(r), tokenize=False, add_generation_prompt=True)
        enc = tok([p], add_special_tokens=False, return_tensors="pt").to("cuda")
        with torch.inference_mode():
            out = model.generate(**enc, generation_config=GC, do_sample=True, temperature=0.8, top_p=0.95,
                                 max_new_tokens=512, num_return_sequences=N)
        texts = tok.batch_decode(out[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
        f.write(json.dumps({"task_id": r["task_id"], "samples": texts}) + "\n"); f.flush()
        if j % 25 == 0:
            print(f"{j + 1}/{len(rows)} {(time.time() - t0) / 60:.1f} min", flush=True)
print(f"done {len(rows)} tasks in {(time.time() - t0) / 60:.1f} min", flush=True)
