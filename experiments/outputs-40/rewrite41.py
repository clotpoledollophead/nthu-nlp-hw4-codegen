"""E93 step 1 (second version; the first copied the example qualifier ', preserving first-occurrence order' into 32
of 134 descriptions, so its runs "rwC" were stopped): rewrite the 131 offline descriptions so they look like the real test descriptions (E92 showed that the
E74 rewrites do not: 31 words and 1.9 sentences on average vs 15.7 words and 1.0 sentence in test).
Seed-Coder-8B-Instruct (inference only) sees the original description, the reference solution and the asserts
(train/dev data only) and keeps the original sentence almost word for word, adding at most one short qualifier
(a few words) where the reference solution depends on a detail, in the style of 12 test descriptions.
Rewrites that are not one sentence, grow by more than 10 words, or quote an expected value are retried with sampling
(up to 4 times) and otherwise fall back to the original description.
Output: outputs-40/rewrites41.json {task_id: description}; rewrites41_mixed.json = the same plus the V26 (E74)
few-shot descriptions for MBPP/623, 728, 757 (to rebuild V26 on this set)."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, random, re, time
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); OUT = ROOT / "outputs-40"
SEP = "\n\nImplement this Python function:"
load = lambda n: [json.loads(l) for l in open(ROOT / f"data/{n}.jsonl")]
train, dev, test = load("train"), load("dev"), load("test")
desc = lambda r: r["prompt"].split(SEP)[0].strip()
style = [desc(r) for r in random.Random(41).sample(test, 30)]
SYSTEM = ("You lightly edit programming task descriptions. Keep the original sentence almost word for word. Only if "
          "the reference solution and the tests depend on a detail that the sentence leaves open (for example the return "
          "type, the order of the result, a convention, or a special case), add ONE short qualifier of a few words to the "
          "same sentence that states exactly what the reference solution does. The qualifier must be true for this "
          "reference solution; do not copy phrases from the examples. If nothing important is unclear, return the "
          "sentence unchanged. Never add a second sentence, never start with 'The function should', and never quote test "
          "inputs or expected outputs. The result must read like these task descriptions:\n"
          + "\n".join(f"- {s}" for s in style) + "\nReply with only the edited description.")


def user(r):
    return (f"Original description: {desc(r)}\n\nFunction signature: {r['prompt'].split(SEP)[1].strip()}\n\n"
            f"Reference solution:\n```python\n{r['code'].expandtabs(4).strip()}\n```\n\nTests:\n" + "\n".join(r["test_list"]))


def ok(r, t):
    if not t or len(re.findall(r"[.!?](\s|$)", t.strip())) > 1 or t.lower().startswith("the function"):
        return False
    if len(t.split()) > len(desc(r).split()) + 10:
        return False
    for a in r["test_list"]:
        m = re.search(r"==\s*(.+)$", a)
        if m and len(m.group(1).strip()) > 3 and m.group(1).strip() in t:
            return False
    return True


hub = "/workspace/hf_cache/models/Seed-Coder-8B-Instruct"
tok = AutoTokenizer.from_pretrained(hub, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(hub, dtype=torch.bfloat16).to("cuda").eval(); model.requires_grad_(False)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token
rows = dev + train
BY = {r['task_id']: r for r in rows}
out, tries, t0 = {}, {}, time.time()
todo = rows
for attempt in range(5):
    torch.manual_seed(attempt)
    for i in range(0, len(todo), 8):
        b = todo[i:i + 8]
        prompts = [tok.apply_chat_template([{"role": "system", "content": SYSTEM}, {"role": "user", "content": user(r)}],
                                           tokenize=False, add_generation_prompt=True) for r in b]
        enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        gen = dict(do_sample=False) if attempt == 0 else dict(do_sample=True, temperature=0.7, top_p=0.95)
        with torch.inference_mode():
            o = model.generate(**enc, max_new_tokens=100, pad_token_id=tok.pad_token_id, **gen)
        for r, t in zip(b, tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)):
            t = t.strip().strip('"').splitlines()[0].strip() if t.strip() else ""
            if ok(r, t):
                out[r["task_id"]] = t; tries[r["task_id"]] = attempt
    from collections import Counter
    added = {t: v[len(desc(BY[t]).rstrip(".")):].strip(" ,.").lower() for t, v in out.items()
             if v.startswith(desc(BY[t]).rstrip(".")) and len(v) > len(desc(BY[t]).rstrip("."))}
    common = {a for a, c in Counter(added.values()).items() if c > 3 and a}
    for t in [t for t, a in added.items() if a in common]:
        del out[t]
    print(f"attempt {attempt}: accepted {len(out)}, repeated qualifiers removed: {sorted(common)}", flush=True)
    todo = [r for r in rows if r["task_id"] not in out]
for r in todo:
    out[r["task_id"]] = desc(r); tries[r["task_id"]] = -1
(OUT / "rewrites41.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
mixed = dict(out); old = json.loads((ROOT / "outputs-31/rewrites31.json").read_text())
for t in ("MBPP/623", "MBPP/728", "MBPP/757"):
    mixed[t] = old[t]
(OUT / "rewrites41_mixed.json").write_text(json.dumps(mixed, indent=1, ensure_ascii=False))
w = lambda xs: sum(len(x.split()) for x in xs) / len(xs)
print(f"{len(out)} descriptions in {(time.time() - t0) / 60:.1f} min; changed {sum(out[desc_id] != desc(r) for r in rows for desc_id in [r['task_id']])}; "
      f"fallback to original {sum(v < 0 for v in tries.values())}; words: original {w([desc(r) for r in rows]):.1f}, "
      f"rewrites {w(list(out.values())):.1f}, test {w([desc(r) for r in test]):.1f}")
for r in rows[:8]:
    print("-", desc(r), "\n  ->", out[r["task_id"]])
