"""E146: cross-model debate on disagreeing tasks (3 models, after the 44f filter).
For each task: each model's candidates are voted separately with the 44f rule weights (degenerate -> 0.1,
partial None -> 0.5). If the three models' winning outputs are not all the same (and at least two models have a
runnable answer), each model is shown its own winning code plus the other two models' winning code, with the
outputs of all three on every call (no expected values), and asked to re-read the description and write the final
function. 1 greedy + 4 samples (T=1.0) per model per disagreeing task.
Covers the 131 offline tasks for E120 seeds, or the 600 test tasks for seed 'test' (V21's own test answers +
the E145 OxCoder test run).
Output: outputs-47/deb146_<model>_s<seed>.json {task: [raw, ...]}
Usage: deb146.py <seed-coder-8b|coder-7b|ox> SEED|test ..."""
# Generative AI usage: written with help from Claude (Anthropic).
import ast, json, os, sys, time, random
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-42")
from nbfuncs import g, ROOT

M, SEEDS = sys.argv[1], sys.argv[2:]
O21 = ROOT / "outputs-21"; OUT = ROOT / "outputs-47"; V = ROOT / "outputs-v21"
HUB = {"seed-coder-8b": "/workspace/hf_cache/models/Seed-Coder-8B-Instruct", "coder-7b": "Qwen/Qwen2.5-Coder-7B-Instruct",
       "ox": "/workspace/hf_cache/models/OxCoder-9B"}[M]
FILE = {"seed-coder-8b": "sc", "coder-7b": "c7", "ox": "ox"}[M]
SPEC = next((s for s in g["MODEL_SPECS"] if s["tag"] == M), {"template_kwargs": {"enable_thinking": False}})
BATCH = {"seed-coder-8b": 2, "coder-7b": 4, "ox": 1}[M]
NS = 4

shots = {s["task_id"] for s in random.Random(2026).sample(g["train_rows"], 3)}
offline = {}
for r in g["dev_rows"] + [r for r in g["train_rows"] if r["task_id"] not in shots]:
    i = g["assert_inputs"](r)
    if i: offline[r["task_id"]] = dict(r, inputs=i)
test = {json.loads(l)["task_id"]: json.loads(l) for l in open(ROOT / "data/test.jsonl")}


def key(v):
    return json.dumps(g["canonical"](v), sort_keys=True, default=repr)


def degen(row, vals):
    if not vals or len(vals) < 3 or len(set(row["inputs"])) < 3: return False
    if len({key(v) for v in vals}) == 1: return True
    try: firsts = [ast.literal_eval(i)[0] for i in row["inputs"]]
    except Exception: return False
    return all(key(v) == key(f) for v, f in zip(vals, firsts))


def rule_w(row, o):
    if degen(row, o): return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1


def top(row, texts):
    codes, outs = g["run_candidates"](row, texts)
    c, first = {}, {}
    for i, o in enumerate(outs):
        if o:
            k = key(o); c[k] = c.get(k, 0) + rule_w(row, o); first.setdefault(k, i)
    if not c: return None
    b = max(c, key=lambda k: (c[k], -first[k])); i = first[b]
    return codes[i], outs[i], rule_w(row, outs[i]) < 1


def load(p):
    return {json.loads(l)["task_id"]: json.loads(l) for l in open(p)}


def files(seed):
    if seed == "test":
        return [V / "raw-21_seed-coder-8b_test.jsonl", V / "raw-21_coder-7b_test.jsonl", O21 / "raw-21_e145-ox-test.jsonl"]
    return [O21 / f"raw-21_v21t-sc-s{seed}.jsonl", O21 / f"raw-21_v21t-c7-s{seed}.jsonl", O21 / f"raw-21_e145-ox-s{seed}.jsonl"]


ME = {"seed-coder-8b": 0, "coder-7b": 1, "ox": 2}[M]
NAMES = ["A", "B", "C"]


def debate_messages(row, tops):
    order = [ME] + [i for i in range(3) if i != ME]
    lab = {i: NAMES[j] for j, i in enumerate(order)}
    calls = [g["call_text"](row, a) for a in row["inputs"]]
    lines = []
    for ci, call in enumerate(calls):
        lines.append(call)
        for i in order:
            lines.append(f"    solution {lab[i]}: " + (repr(tops[i][1][ci])[:100] if tops[i] else "fails to run"))
    codes = "\n\n".join(f"Solution {lab[i]}:\n```python\n{tops[i][0].strip()}\n```" for i in order[1:] if tops[i])
    fb = ("Two other programmers also solved this task. Your solution is A. The three solutions disagree on these calls:\n"
          "```\n" + "\n".join(lines) + "\n```\n" + codes + "\n\n"
          "At most one behaviour can be right. Re-read the task description carefully and decide which behaviour it asks "
          "for: yours, another one, or none of them. Then write the final function. Return only the Python source.")
    own = tops[ME][0] if tops[ME] else ""
    return g["chat_messages"](row, None) + [{"role": "assistant", "content": g["format_answer"](own)}, {"role": "user", "content": fb}]


if M == "ox":
    from transformers import AutoModelForImageTextToText as _Auto
else:
    _Auto = AutoModelForCausalLM
tok = AutoTokenizer.from_pretrained(HUB, padding_side="left")
model = _Auto.from_pretrained(HUB, dtype=torch.bfloat16).to("cuda").eval(); model.requires_grad_(False)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token
EOS = model.generation_config.eos_token_id
EOS = list(EOS) if isinstance(EOS, (list, tuple)) else [EOS if EOS is not None else tok.eos_token_id]
for _t in ("<|im_end|>", "<|EOT|>", "<|endoftext|>", "<|end_of_text|>", "<|eot_id|>"):
    _i = tok.convert_tokens_to_ids(_t)
    if isinstance(_i, int) and _i != tok.unk_token_id: EOS.append(_i)
EOS = list(dict.fromkeys(e for e in EOS if e is not None))


def generate(msgs, sample):
    prompts = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True, **SPEC["template_kwargs"]) for m in msgs]
    out = []
    for i in range(0, len(prompts), BATCH):
        enc = tok(prompts[i:i + BATCH], padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        kw = dict(do_sample=True, temperature=1.0, top_p=1.0, top_k=0, num_return_sequences=NS) if sample else dict(do_sample=False)
        with torch.inference_mode():
            o = model.generate(**enc, max_new_tokens=512, pad_token_id=tok.pad_token_id, eos_token_id=EOS, **kw)
        dec = tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
        n = NS if sample else 1
        out += [dec[j * n:(j + 1) * n] for j in range(len(dec) // n)]
    return out


for seed in SEEDS:
    t0 = time.time(); torch.manual_seed(2026)
    raws = [load(f) for f in files(seed)]
    rows = test if seed == "test" else offline
    jobs = []
    for t, row in rows.items():
        if not all(t in r for r in raws): continue
        tops = [top(row, r[t]["greedy"] + r[t]["samples"]) for r in raws]
        ok = [x for x in tops if x]
        if len(ok) >= 2 and len({key(x[1]) for x in ok}) > 1:
            jobs.append((t, debate_messages(row, tops)))
    print(f"{M} s{seed}: {len(jobs)} disagreeing tasks ({time.time() - t0:.0f} s)", flush=True)
    gr = generate([m for _, m in jobs], False); sa = generate([m for _, m in jobs], True)
    res = {t: a + b for (t, _), a, b in zip(jobs, gr, sa)}
    (OUT / f"deb146_{FILE}_s{seed}.json").write_text(json.dumps(res))
    print(f"{M} s{seed}: wrote {len(res)} tasks in {(time.time() - t0) / 60:.1f} min", flush=True)
