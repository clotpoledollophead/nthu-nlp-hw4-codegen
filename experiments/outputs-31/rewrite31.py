"""E74 step 1: rewrite the train/dev task descriptions in the style of the test descriptions.

The data shows that the 600 test descriptions were rewritten to state the return format, ordering and edge cases
(34% use such wording vs 10-18% in dev/train, e.g. "return 'Matched!' if ..., otherwise 'Not Matched!'"), while
dev/train keep the original, vaguer MBPP text. Our offline benchmark therefore did not look like test, and gains on it
(v23, v24) did not transfer. Here Seed-Coder-8B-Instruct (inference only, already one of the system's two models)
rewrites each dev/train description, seeing the reference solution and asserts, in the style of 8 test descriptions.
This only changes evaluation tasks (and few-shot candidates), never test data.
Output: outputs-31/rewrites31.json {task_id: new description}
"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, random, re, time
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); OUT = ROOT / "outputs-31"; OUT.mkdir(exist_ok=True)
SEP = "\n\nImplement this Python function:"
load = lambda n: [json.loads(l) for l in open(ROOT / f"data/{n}.jsonl")]
train, dev, test = load("train"), load("dev"), load("test")
desc = lambda r: r["prompt"].split(SEP)[0].strip()
style = [desc(r) for r in random.Random(2026).sample(test, 8)]

SYSTEM = ("You rewrite programming task descriptions. Keep the task the same, but make the description precise enough "
          "that a programmer can write a function passing the hidden tests without seeing them: state the exact return "
          "type and format (list, tuple, string, bool, number, dict), ordering, which constant or convention to use, "
          "and what to return in special cases, whenever the reference solution and tests depend on it. "
          "Do NOT quote the test inputs or their expected outputs. Write one or two sentences in the same style as "
          "these examples:\n" + "\n".join(f"- {s}" for s in style) +
          "\nReply with only the rewritten description.")


def user(r):
    return (f"Original description: {desc(r)}\n\nFunction signature: {r['prompt'].split(SEP)[1].strip()}\n\n"
            f"Reference solution:\n```python\n{r['code'].expandtabs(4).strip()}\n```\n\nTests:\n" + "\n".join(r["test_list"]))


hub = "/workspace/hf_cache/models/Seed-Coder-8B-Instruct"
tok = AutoTokenizer.from_pretrained(hub, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(hub, dtype=torch.bfloat16).to("cuda").eval()
model.requires_grad_(False)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token
rows = dev + train
out, t0 = {}, time.time()
for i in range(0, len(rows), 8):
    b = rows[i:i + 8]
    prompts = [tok.apply_chat_template([{"role": "system", "content": SYSTEM}, {"role": "user", "content": user(r)}],
                                       tokenize=False, add_generation_prompt=True) for r in b]
    enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
    with torch.inference_mode():
        o = model.generate(**enc, do_sample=False, max_new_tokens=160, pad_token_id=tok.pad_token_id)
    for r, t in zip(b, tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)):
        t = t.strip().strip('"').splitlines()[0].strip() if t.strip() else desc(r)
        out[r["task_id"]] = t
(OUT / "rewrites31.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
kw = lambda s: bool(re.search(r"\b(return|returns|preserv|order|as a (list|tuple|string)|if no|otherwise|sorted|inclusive|exclusive)\b", s, re.I))
print(f"rewrote {len(out)} descriptions in {(time.time() - t0) / 60:.1f} min; "
      f"format wording: before {sum(kw(desc(r)) for r in rows)}/{len(rows)}, after {sum(kw(v) for v in out.values())}/{len(rows)}")
leak = [t for t in out if any(re.search(r"==\s*(.+)$", a) and re.search(r"==\s*(.+)$", a).group(1).strip() in out[t]
                              for a in next(r for r in rows if r["task_id"] == t)["test_list"]
                              if len(re.search(r"==\s*(.+)$", a).group(1).strip()) > 3) ]
print("rewrites that quote an expected value:", len(leak), leak[:10])
for r in rows[:6]:
    print("-", desc(r), "\n  ->", out[r["task_id"]])
