"""E168: search over interpretations. Semantic collapse (Richter & Papadakis, arXiv 2607.01953): on >10% of MBPP tasks
models commit to one wrong reading of an underspecified description, so all samples agree and sampling more does not
help (E164). PlanSearch (Wang et al., ICLR 2025): diversify over ideas in natural language, not over samples.
  list   Coder-7B-Instruct lists up to 3 clearly different readings of each description (greedy).
         Output interp168_list.json {task: [reading, ...]}
  code   MODEL writes one greedy program per reading with the V21 few-shot chat; the user turn is the description +
         "Interpret the task this way: <reading>" + the signature. Seed-independent (greedy).
         Output interp168_code_<file>.json {task: [code text, ...]}
Usage: interp168.py list | interp168.py code <coder-7b|seed-coder-8b>"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, re, sys, random
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-42")
from nbfuncs import g, ROOT

MODE = sys.argv[1]; M = sys.argv[2] if len(sys.argv) > 2 else "coder-7b"
OUT = ROOT / "outputs-47"; SEP = "Implement this Python function:"
HUB = {"seed-coder-8b": "/workspace/hf_cache/models/Seed-Coder-8B-Instruct", "coder-7b": "Qwen/Qwen2.5-Coder-7B-Instruct"}[M]
FILE = {"seed-coder-8b": "sc", "coder-7b": "c7"}[M]
SPEC = next(s for s in g["MODEL_SPECS"] if s["tag"] == M)
BATCH = 4 if M == "seed-coder-8b" else 8

shots = {s["task_id"] for s in random.Random(2026).sample(g["train_rows"], 3)}
rows = {}
for r in g["dev_rows"] + [r for r in g["train_rows"] if r["task_id"] not in shots]:
    if g["assert_inputs"](r): rows[r["task_id"]] = r
for l in open(ROOT / "data/test.jsonl"):
    r = json.loads(l); rows[r["task_id"]] = r

tok = AutoTokenizer.from_pretrained(HUB, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(HUB, dtype=torch.bfloat16).to("cuda").eval(); model.requires_grad_(False)
if tok.pad_token_id is None: tok.pad_token = tok.eos_token


def generate(msgs, n_tok):
    ps = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True, **SPEC["template_kwargs"]) for m in msgs]
    out = []
    for i in range(0, len(ps), BATCH):
        enc = tok(ps[i:i + BATCH], padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        with torch.inference_mode():
            o = model.generate(**enc, do_sample=False, max_new_tokens=n_tok, pad_token_id=tok.pad_token_id)
        out += tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
    return out


if MODE == "list":
    tids = list(rows)
    msgs = [[{"role": "user", "content":
              "Here is a short programming task description:\n\n" + rows[t]["prompt"].split(SEP)[0].strip() +
              "\n\nFunction signature: " + rows[t]["prompt"].split(SEP)[-1].strip() +
              "\n\nShort descriptions like this are often ambiguous. List up to 3 clearly different ways to read it "
              "that would make a correct function return different results for some inputs (for example: inclusive or "
              "exclusive bounds, what exactly is counted or returned, the output type or format, order, edge cases). "
              "Put the most natural reading first. Write each reading as one precise sentence on its own line starting "
              "with '1.', '2.', '3.'. No code and no other text."}] for t in tids]
    res = {}
    for t, x in zip(tids, generate(msgs, 250)):
        res[t] = [m.strip() for m in re.findall(r"^\s*\d\.\s*(.+)$", x, re.M)][:3]
    (OUT / "interp168_list.json").write_text(json.dumps(res, indent=1))
    print(f"listed readings for {len(res)} tasks, mean {sum(map(len, res.values())) / len(res):.2f}", flush=True)
else:
    L = json.loads((OUT / "interp168_list.json").read_text())
    jobs = []
    for t, reads in L.items():
        row = rows[t]; d, sig = row["prompt"].split(SEP)[0].strip(), row["prompt"].split(SEP)[-1].strip()
        for rd in reads:
            r2 = dict(row, prompt=f"{d}\nInterpret the task this way: {rd}\n\n{SEP}\n{sig}\n")
            jobs.append((t, g["chat_messages"](r2, None)))
    res = {}
    for (t, _), x in zip(jobs, generate([j[1] for j in jobs], 512)):
        res.setdefault(t, []).append(x)
    (OUT / f"interp168_code_{FILE}.json").write_text(json.dumps(res))
    print(f"{M}: {len(jobs)} programs for {len(res)} tasks", flush=True)
