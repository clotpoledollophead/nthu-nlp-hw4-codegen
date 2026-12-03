"""E32 / V23: full inference (test 600 + dev 31) with one small code model, optionally with an E30/E31 LoRA adapter.

Same prompt as V3 (system prompt + 3 fixed few-shot examples), 1 greedy + 8 samples at T = 1.0, sandbox execution
and voting (ties go to the greedy answer). Writes submission-23_<tag>.csv in the competition format.
Usage: python infer23.py <tag> <hub id> [--adapter DIR] [--trust] [--think-off] [--batch 8]
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, csv, json, os, random, re, time
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
OUT = ROOT / "outputs-23"
ap = argparse.ArgumentParser()
ap.add_argument("tag"); ap.add_argument("hub_id")
ap.add_argument("--adapter"); ap.add_argument("--trust", action="store_true")
ap.add_argument("--think-off", action="store_true"); ap.add_argument("--batch", type=int, default=8)
ap.add_argument("--limit", type=int, default=0)
args = ap.parse_args()

os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data"))
os.environ.setdefault("HW4_OUTPUT_DIR", str(OUT))
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)

import torch, transformers
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig


def nominal_size_b(name):
    """Size in billions written in the model name; the assignment's limit is judged by this nominal size."""
    sizes = re.findall(r"(\d+(?:\.\d+)?)[bB](?![a-zA-Z])", name.split("/")[-1])
    assert sizes, f"no size in the model name {name!r}"
    return float(sizes[-1])


SEED = 2026
SYSTEM_PROMPT = (
    "Return only concise Python source. Define the requested function with its exact name. "
    "Include any required standard-library imports. Follow all rules and edge cases. "
    "Do not include a docstring, test or explanation."
)
SHOTS = random.Random(SEED).sample(g["train_rows"], 3)
questions, dev_rows = g["questions"], g["dev_rows"]
if args.limit:
    questions, dev_rows = questions[: args.limit], dev_rows[: args.limit]


def chat(row):
    m = [{"role": "system", "content": SYSTEM_PROMPT}]
    for s in SHOTS:
        m += [{"role": "user", "content": s["prompt"]},
              {"role": "assistant", "content": "```python\n" + s["code"].expandtabs(4).strip() + "\n```"}]
    return m + [{"role": "user", "content": row["prompt"]}]


tok = AutoTokenizer.from_pretrained(args.hub_id, padding_side="left", trust_remote_code=args.trust)
dtype_kw = "dtype" if int(transformers.__version__.split(".")[0]) >= 5 else "torch_dtype"
model = AutoModelForCausalLM.from_pretrained(args.hub_id, **{dtype_kw: torch.bfloat16},
                                             trust_remote_code=args.trust).to("cuda")
if args.adapter:
    from peft import PeftModel
    model = PeftModel.from_pretrained(model, args.adapter).merge_and_unload()
model.eval(); model.requires_grad_(False)
n_params = sum(p.numel() for p in model.parameters())
limit = 2 if args.adapter else 10  # a fine-tuned model must be at most 2B by name; inference-only under 10B
assert nominal_size_b(args.hub_id) <= limit, f"{args.hub_id} is over the {limit}B limit by name"
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token
eos = model.generation_config.eos_token_id
eos = list(eos) if isinstance(eos, (list, tuple)) else [eos if eos is not None else tok.eos_token_id]
im_end = tok.convert_tokens_to_ids("<|im_end|>")
if isinstance(im_end, int) and im_end != tok.unk_token_id:
    eos.append(im_end)
eos = list(dict.fromkeys(e for e in eos if isinstance(e, int)))
model.generation_config = GenerationConfig(do_sample=False, max_new_tokens=512, pad_token_id=tok.pad_token_id,
                                           eos_token_id=eos)
kw = {"enable_thinking": False} if args.think_off else {}
print(f"{args.tag}: {args.hub_id} adapter={args.adapter} nominal {nominal_size_b(args.hub_id)}B, "
      f"counted {n_params:,} params, eos {eos}", flush=True)


@torch.inference_mode()
def gen(batch, n=0):
    prompts = [tok.apply_chat_template(chat(r), tokenize=False, add_generation_prompt=True, **kw) for r in batch]
    enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
    extra = dict(do_sample=True, num_return_sequences=n, temperature=1.0, top_p=1.0, top_k=0) if n else {}
    out = model.generate(input_ids=enc.input_ids, attention_mask=enc.attention_mask, **extra)
    texts = tok.batch_decode(out[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
    k = n or 1
    return [texts[i * k:(i + 1) * k] for i in range(len(batch))]


def generate_split(rows, split):
    torch.manual_seed(SEED)
    raw = {}
    with open(OUT / f"raw-23_{args.tag}_{split}.jsonl", "w") as log:
        for i in range(0, len(rows), args.batch):
            b = rows[i:i + args.batch]
            for r, x, y in zip(b, gen(b), gen(b, 8)):
                raw[r["task_id"]] = x + y
                log.write(json.dumps({"task_id": r["task_id"], "greedy": x, "samples": y}) + "\n")
    return raw


t0 = time.time()
dev_raw = generate_split(dev_rows, "dev")
test_raw = generate_split(questions, "test")
gen_min = (time.time() - t0) / 60

# Dev: greedy and voted accuracy.
dev = {"greedy": 0, "vote": 0, "coverage": 0}
for r in dev_rows:
    inputs = g["assert_inputs"](r)
    if inputs:
        codes, outs = g["run_candidates"](dict(r, inputs=inputs), dev_raw[r["task_id"]])
        w = g["vote"](outs)[0]
    else:
        codes, w = [g["clean_code"](a, r) for a in dev_raw[r["task_id"]]], 0
    passed = [g["passes_dev"](r, c) for c in codes]
    dev["greedy"] += passed[0]; dev["vote"] += passed[w]; dev["coverage"] += any(passed)

# Test: vote and write the submission.
sub = OUT / f"submission-23_{args.tag}.csv"
failed = changed = 0
with open(sub.with_suffix(".csv.tmp"), "w", newline="") as f:
    wr = csv.writer(f); wr.writerow(("task_id", "outputs"))
    for r in questions:
        codes, outs = g["run_candidates"](r, test_raw[r["task_id"]])
        w, _ = g["vote"](outs)
        failed += not outs[w]; changed += outs[w] != outs[0]
        wr.writerow((r["task_id"], json.dumps(outs[w], ensure_ascii=True, allow_nan=False)))
sub.with_suffix(".csv.tmp").replace(sub)

v3 = {x["task_id"]: x["outputs"] for x in csv.DictReader(open(ROOT / "outputs-3/submission-3.csv"))}
mine = {x["task_id"]: x["outputs"] for x in csv.DictReader(open(sub))}
same = sum(mine[t] == v3.get(t) for t in mine)
result = {"tag": args.tag, "hub_id": args.hub_id, "adapter": args.adapter, "counted_params": n_params,
          "generation_min": round(gen_min, 1), "dev": dev, "test_failed": failed, "test_vote_changed_greedy": changed,
          "test_same_as_v3": same, "n_test": len(questions)}
(OUT / f"results-23_{args.tag}.json").write_text(json.dumps(result, indent=1))
print(f"{args.tag}: dev greedy {dev['greedy']}/{len(dev_rows)} vote {dev['vote']}/{len(dev_rows)} "
      f"cover {dev['coverage']}/{len(dev_rows)} | test failed {failed}/{len(questions)}, same as V3 {same}/{len(questions)} "
      f"| {gen_min:.1f} min -> {sub.name}", flush=True)
