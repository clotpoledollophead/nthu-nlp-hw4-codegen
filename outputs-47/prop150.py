"""E150 step 1: property generation (property-based testing, He et al. 2025 PGS, arXiv 2506.18315).
For every offline and test task, the model writes prop_check(args, result) from the task description only: checks
that any correct result must satisfy (type, length, order, bounds, invariants, relations to the arguments), without
re-implementing the solution. Greedy, 1 per task, no expected outputs anywhere.
Output: outputs-47/prop150_<model>.json {task: {"raw": text, "code": extracted source}}
Usage: prop150.py seed-coder-8b|coder-7b"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, re, sys, time, random, os
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-42")
from nbfuncs import g, ROOT

M = sys.argv[1]
HUB = {"seed-coder-8b": "/workspace/hf_cache/models/Seed-Coder-8B-Instruct", "coder-7b": "Qwen/Qwen2.5-Coder-7B-Instruct"}[M]
FILE = {"seed-coder-8b": "sc", "coder-7b": "c7"}[M]
BATCH = 8
shots = {s["task_id"] for s in random.Random(2026).sample(g["train_rows"], 3)}
rows = {}
for r in g["dev_rows"] + [r for r in g["train_rows"] if r["task_id"] not in shots]:
    i = g["assert_inputs"](r)
    if i: rows[r["task_id"]] = dict(r, inputs=i)
for l in open(ROOT / "data/test.jsonl"):
    r = json.loads(l); rows[r["task_id"]] = r

PROMPT = """Here is a Python programming task.

{task}
The function is called like this:
```python
{calls}
```

Write a Python function `prop_check(args, result)`. `args` is the tuple of arguments of one call and `result` is the value the function returned for that call. `prop_check` must return False if `result` is certainly wrong for this task, and True otherwise.

Check properties that every correct result must have, such as its type, its length, ordering, membership of its elements in the input, bounds, invariants, or how it relates to the arguments. Do NOT re-implement the task or compute the exact expected answer. Only check what the description makes certain: if you are not sure a property must hold, leave it out. Do not modify `args`. Return only the Python source of `prop_check` (with any imports inside it)."""

def task_text(row):
    return row["prompt"].split("\nImplement this Python function:")[0].strip() + "\n\nSignature:\n" + \
        row["prompt"].split("Implement this Python function:")[-1].strip() + "\n" if "prompt" in row else row["text"] + "\n"

def msgs(row):
    calls = "\n".join(g["call_text"](row, a) for a in row["inputs"])
    return [{"role": "user", "content": PROMPT.format(task=task_text(row), calls=calls)}]

def extract(text):
    m = re.findall(r"```(?:python)?\n(.*?)```", text, re.S)
    src = max(m, key=len) if m else text
    return src if "def prop_check" in src else ""

tok = AutoTokenizer.from_pretrained(HUB, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(HUB, dtype=torch.bfloat16).to("cuda").eval(); model.requires_grad_(False)
if tok.pad_token_id is None: tok.pad_token = tok.eos_token
EOS = model.generation_config.eos_token_id
EOS = list(EOS) if isinstance(EOS, (list, tuple)) else [EOS if EOS is not None else tok.eos_token_id]
for _t in ("<|im_end|>", "<|EOT|>", "<|endoftext|>", "<|end_of_text|>", "<|eot_id|>"):
    _i = tok.convert_tokens_to_ids(_t)
    if isinstance(_i, int) and _i != tok.unk_token_id: EOS.append(_i)
EOS = list(dict.fromkeys(e for e in EOS if e is not None))

LIM = int(os.environ.get("LIM", "0"))
tids = list(rows)[:LIM] if LIM else list(rows)
t0 = time.time(); res = {}
prompts = [tok.apply_chat_template(msgs(rows[t]), tokenize=False, add_generation_prompt=True) for t in tids]
for i in range(0, len(prompts), BATCH):
    enc = tok(prompts[i:i + BATCH], padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
    with torch.inference_mode():
        o = model.generate(**enc, do_sample=False, max_new_tokens=512, pad_token_id=tok.pad_token_id, eos_token_id=EOS)
    for t, text in zip(tids[i:i + BATCH], tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)):
        res[t] = {"raw": text, "code": extract(text)}
    if i % 80 == 0: print(f"{i + BATCH}/{len(tids)} {time.time() - t0:.0f}s", flush=True)
out = ROOT / f"outputs-47/prop150_{FILE}{'_lim' if LIM else ''}.json"
out.write_text(json.dumps(res))
print(f"wrote {out} ({sum(bool(v['code']) for v in res.values())}/{len(res)} with prop_check) in {(time.time() - t0) / 60:.1f} min")
