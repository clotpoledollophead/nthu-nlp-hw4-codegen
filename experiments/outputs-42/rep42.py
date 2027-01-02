"""E94 generation: repair every crashing candidate (not only tasks where all 18 crash, as in V24/25a).
For each task of an evaluation set, every distinct candidate of the given model that crashes on the task's calls gets
one greedy repair from the same model, with the notebook's repair prompt (V21 prompt + the failing code + the calls
and the first error message). Output: outputs-42/repairs42_<model>_<set>.json {task: {crashing code: repaired raw}}.
Sets: orig (original descriptions), rwA (E74 rewrites), rwD (E93 rewrites).
Usage: rep42.py <seed-coder-8b|coder-7b> <set> [<set> ...]"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys, time
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-42")
from nbfuncs import g, ROOT

M, SETS = sys.argv[1], sys.argv[2:]
O21 = ROOT / "outputs-21"; OUT = ROOT / "outputs-42"
HUB = {"seed-coder-8b": "/workspace/hf_cache/models/Seed-Coder-8B-Instruct", "coder-7b": "Qwen/Qwen2.5-Coder-7B-Instruct"}[M]
SPEC = next(s for s in g["MODEL_SPECS"] if s["tag"] == M)
REWRITES = {"rwA": ROOT / "outputs-31/rewrites31.json", "rwD": ROOT / "outputs-40/rewrites41.json"}
SEP = "\n\nImplement this Python function:"
rows = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}


def tags(st):
    if st == "orig":
        return ["seed-coder-8b"] + [f"seed-coder-8b-s{k}" for k in range(1, 7)] if M == "seed-coder-8b" else [f"coder-7b-s{k}" for k in range(6)]
    return [f"{M}-{st}-s{k}" for k in range(8) if (O21 / f"results-21_{M}-{st}-s{k}.json").exists()]


tok = AutoTokenizer.from_pretrained(HUB, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(HUB, dtype=torch.bfloat16).to("cuda").eval(); model.requires_grad_(False)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token
torch.manual_seed(2026)
for st in SETS:
    t0 = time.time(); rw = json.loads(REWRITES[st].read_text()) if st in REWRITES else {}
    raw = [{x["task_id"]: x for x in map(json.loads, open(O21 / f"raw-21_{tag}.jsonl"))} for tag in tags(st)]
    tasks = [t for t in raw[0] if t in rows and all(t in r for r in raw)]
    jobs = []
    for t in tasks:
        r = dict(rows[t])
        if t in rw:
            r["prompt"] = rw[t].strip() + SEP + r["prompt"].split(SEP, 1)[1]
        r["inputs"] = g["assert_inputs"](r) or []
        if not r["inputs"]:
            continue
        answers = [a for x in raw for a in x[t]["greedy"][:1] + x[t]["samples"]]
        codes, outs = g["run_candidates"](r, answers)
        for code in dict.fromkeys(c for c, o in zip(codes, outs) if not o and c.strip()):
            jobs.append((t, r, code))
    print(f"{M} {st}: {len(tags(st))} sets, {len(tasks)} tasks, {len(jobs)} distinct crashing codes "
          f"({time.time() - t0:.0f} s to execute)", flush=True)
    out = {}
    for i in range(0, len(jobs), 8):
        b = jobs[i:i + 8]
        prompts = [tok.apply_chat_template(g["repair_messages"](r, code), tokenize=False, add_generation_prompt=True,
                                           **SPEC["template_kwargs"]) for _, r, code in b]
        enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        with torch.inference_mode():
            o = model.generate(**enc, do_sample=False, max_new_tokens=512, pad_token_id=tok.pad_token_id)
        for (t, _, code), text in zip(b, tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)):
            out.setdefault(t, {})[code] = text
    (OUT / f"repairs42_{M}_{st}.json").write_text(json.dumps(out))
    print(f"{M} {st}: repaired {len(jobs)} codes in {(time.time() - t0) / 60:.1f} min", flush=True)
