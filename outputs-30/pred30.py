"""E73: better output predictions for the vote bonus (V23/E42), on the 131 labelled tasks.
A model predicts the return value of every assert call from the task description alone (no code, no expected
values); the vote then adds mu x (share of predictions equal to each output group). Variants:
  direct  E42's prompt (3 few-shot tasks x 2 asserts, answer = a Python literal), 1 greedy + --samples sampled
  --cot   zero-shot step-by-step: short reasoning, then a last line "Answer: <literal>" (more tokens)
Models: Seed-Coder-8B and Coder-7B (already in V21) or a third model used only as a predictor (3 models max).
Usage: pred30.py <tag> <hub> [--samples 4] [--cot] [--sample-seed 2026] [--max-new 160] [--batch 8] [--trust]
       [--think-off]
Output: outputs-30/pred30_<tag>.jsonl (same format as outputs-26/pred26_<model>.jsonl);
        with --split test: outputs-30/pred30test_<tag>.jsonl (task_id, call, texts, parsed)
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, ast, json, os, random, re, time
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); OUT = ROOT / "outputs-30"
ap = argparse.ArgumentParser()
ap.add_argument("tag"); ap.add_argument("hub")
ap.add_argument("--samples", type=int, default=4); ap.add_argument("--cot", action="store_true")
ap.add_argument("--sample-seed", type=int, default=2026); ap.add_argument("--max-new", type=int, default=0)
ap.add_argument("--batch", type=int, default=8); ap.add_argument("--trust", action="store_true")
ap.add_argument("--think-off", action="store_true", help="pass enable_thinking=False to the chat template")
ap.add_argument("--temperature", type=float, default=0.7); ap.add_argument("--top-p", type=float, default=0.95)
ap.add_argument("--split", default="label", choices=["label", "test"],
                help="test: the test calls of tasks whose version 21 candidates disagree (version 23's prediction jobs)")
args = ap.parse_args()
MAX_NEW = args.max_new or (512 if args.cot else 160)

os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(OUT)
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text()); g = {}
src = lambda i: "".join(nb["cells"][i]["source"])
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
SEED = 2026
SHOTS = random.Random(SEED).sample(g["train_rows"], 3)
shot_ids = {s["task_id"] for s in SHOTS}
ROWS = list(g["dev_rows"]) + [r for r in g["train_rows"] if r["task_id"] not in shot_ids]


def simple_asserts(row):
    res = []
    for t in row["test_list"]:
        try:
            node = ast.parse(t).body[0]
        except SyntaxError:
            continue
        if not isinstance(node, ast.Assert) or not isinstance(node.test, ast.Compare):
            continue
        c = node.test
        if len(c.ops) == 1 and isinstance(c.ops[0], ast.Eq) and isinstance(c.left, ast.Call) \
                and isinstance(c.left.func, ast.Name) and c.left.func.id == row["entry_point"]:
            try:
                ast.literal_eval(c.comparators[0])
            except Exception:
                continue
            res.append((ast.unparse(c.left), ast.unparse(c.comparators[0])))
    return res


PRED_SYSTEM = ("You predict the exact return value of a Python function from its task description. "
               "Reply with only the returned value as a Python literal.")
COT_SYSTEM = ("You predict the exact return value of a Python function from its task description. "
              "First work it out briefly step by step. Then write the final line as: Answer: <the returned value "
              "as a Python literal>.")


def question(row, call):
    return f"{row['prompt'].rstrip()}\n\nWhat does `{call}` return?"


def messages(row, call):
    if args.cot:
        return [{"role": "system", "content": COT_SYSTEM}, {"role": "user", "content": question(row, call)}]
    m = [{"role": "system", "content": PRED_SYSTEM}]
    for s in SHOTS:
        for c, e in simple_asserts(s)[:2]:
            m += [{"role": "user", "content": question(s, c)}, {"role": "assistant", "content": e}]
    return m + [{"role": "user", "content": question(row, call)}]


def normalize(v):
    if type(v) in (list, tuple):
        return [normalize(x) for x in v]
    if type(v) in (set, frozenset):
        return sorted((normalize(x) for x in v), key=lambda x: json.dumps(x, sort_keys=True))
    if type(v) is dict:
        return {k: normalize(x) for k, x in v.items()}
    return v


def literal(t):
    try:
        return json.dumps(g["canonical"](normalize(ast.literal_eval(t))), sort_keys=True)
    except Exception:
        return None


def parse_pred(text):
    t = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    if args.cot:
        found = re.findall(r"Answer:\s*(.+)", t)
        if found:
            ans = found[-1].strip().strip("`").strip()
            if ans.endswith("."):
                ans = ans[:-1]
            return literal(ans)
        blocks = re.findall(r"\x60{3}(?:python|py)?\s*\n?(.*?)\x60{3}", t, re.S)
        return literal(blocks[-1].strip()) if blocks else None
    m = re.search(r"\x60{3}(?:python|py)?\s*\n?(.*?)\x60{3}", t, re.S)
    if m:
        t = m.group(1).strip()
    t = t.strip("`").strip()
    for cand in (t, t.splitlines()[0] if t else t):
        v = literal(cand)
        if v is not None:
            return v
    return None


import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig
tok = AutoTokenizer.from_pretrained(args.hub, padding_side="left", trust_remote_code=args.trust)
model = AutoModelForCausalLM.from_pretrained(args.hub, dtype=torch.bfloat16, trust_remote_code=args.trust).to("cuda").eval()
model.requires_grad_(False)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token
eos = model.generation_config.eos_token_id
eos = list(eos) if isinstance(eos, (list, tuple)) else [eos if eos is not None else tok.eos_token_id]
for t in ("<|im_end|>", "<|endoftext|>", "<|eot_id|>", "<|EOT|>", "<|user|>", "<|observation|>"):
    tid = tok.convert_tokens_to_ids(t)
    if isinstance(tid, int) and tid != tok.unk_token_id:
        eos.append(tid)
eos = [e for e in dict.fromkeys(eos) if e is not None]
model.generation_config = GenerationConfig(do_sample=False, max_new_tokens=MAX_NEW, pad_token_id=tok.pad_token_id,
                                           eos_token_id=eos)
kw = {"enable_thinking": False} if args.think_off else {}
torch.manual_seed(args.sample_seed)
jobs = []
if args.split == "test":
    test_rows = {r["task_id"]: r for r in g["questions"]}
    for rec in map(json.loads, open(ROOT / "outputs-v23/predictions-23_seed-coder-8b.jsonl")):
        if rec["split"] == "test":
            jobs.append((rec["task_id"], None, rec["call"], test_rows[rec["task_id"]]))
else:
    for r in ROWS:
        for i, a in enumerate(g["assert_inputs"](r) or []):
            inner = a.strip()[1:-1].rstrip()
            inner = inner[:-1] if inner.endswith(",") else inner
            jobs.append((r["task_id"], i, f"{r['entry_point']}({inner})", r))


@torch.inference_mode()
def gen(prompts, n=0):
    enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
    extra = dict(do_sample=True, num_return_sequences=n, temperature=args.temperature, top_p=args.top_p, top_k=0) if n else {}
    o = model.generate(input_ids=enc.input_ids, attention_mask=enc.attention_mask, **extra)
    texts = tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
    k = n or 1
    return [texts[i * k:(i + 1) * k] for i in range(len(prompts))]


t0 = time.time(); parsed = total = 0
with open(OUT / (f"pred30test_{args.tag}.jsonl" if args.split == "test" else f"pred30_{args.tag}.jsonl"), "w") as log:
    for i in range(0, len(jobs), args.batch):
        b = jobs[i:i + args.batch]
        prompts = [tok.apply_chat_template(messages(r, call), tokenize=False, add_generation_prompt=True, **kw)
                   for _, _, call, r in b]
        gr = gen(prompts); sa = gen(prompts, args.samples) if args.samples else [[] for _ in b]
        for (tid, k, call, _), x, y in zip(b, gr, sa):
            texts = x + y
            ps = [parse_pred(t) for t in texts]
            parsed += sum(p is not None for p in ps); total += len(ps)
            log.write(json.dumps({"task_id": tid, "i": k, "call": call, "texts": texts, "parsed": ps}) + "\n")
        if i % (args.batch * 10) == 0:
            print(f"  {i}/{len(jobs)} calls, {(time.time() - t0) / 60:.1f} min", flush=True)
print(f"pred30 {args.tag}: {len(jobs)} calls, parsed {parsed}/{total}, {(time.time() - t0) / 60:.1f} min", flush=True)
