"""E29 / V21 step 1: benchmark frozen code models under 2B on the assignment's own MBPP tasks.

Same prompt as V3 (system prompt + the 3 fixed few-shot examples), 1 greedy + 8 samples at T = 1.0 per task,
execution voting, scored with the tasks' asserts. Tasks: the 31 dev tasks + the 100 training tasks that are not
few-shot examples (no model is trained here, so the training tasks are fair evaluation data).
Usage: python bench21.py <tag> <hub id> [--trust] [--cache DIR] [--think-off]
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, re, gc, json, os, sys, time
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
OUT = ROOT / "outputs-21"
ap = argparse.ArgumentParser()
ap.add_argument("tag"); ap.add_argument("hub_id")
ap.add_argument("--trust", action="store_true"); ap.add_argument("--cache")
ap.add_argument("--think-off", action="store_true"); ap.add_argument("--batch", type=int, default=8)
ap.add_argument("--limit", type=int, default=0)
# Reasoning models (e.g. DeepCoder): longer answers, the vendor's sampling settings, no system role,
# and only the text after </think> is searched for code.
ap.add_argument("--max-new", type=int, default=512)
ap.add_argument("--inference-only", action="store_true", help="never trained: the limit is 10B by name")
ap.add_argument("--temperature", type=float, default=1.0)
ap.add_argument("--top-p", type=float, default=1.0)
ap.add_argument("--no-system", action="store_true")
ap.add_argument("--strip-think", action="store_true")
ap.add_argument("--sample-seed", type=int, default=None, help="torch seed for sampling (default: SEED); few-shot examples unchanged")
# E40 hard prompt search: system prompt wording and few-shot examples (inference only).
ap.add_argument("--vlm", action="store_true",
                help="multimodal checkpoint (e.g. Ministral-3): load with AutoModelForImageTextToText, text input only")
ap.add_argument("--generic-tokenizer", action="store_true",
                help="load tokenizer.json with PreTrainedTokenizerFast (CodeQwen1.5: transformers 5 maps it to the wrong class)")
ap.add_argument("--system", default="base", help="system prompt variant, see SYSTEM_PROMPTS")
ap.add_argument("--n-shots", type=int, default=3, help="number of few-shot examples")
ap.add_argument("--shot-seed", type=int, default=None,
                help="draw all examples with this seed (default: the V3 examples, then extra ones from seed 1)")
ap.add_argument("--rewrites", default=None, help="E74: JSON {task_id: description} replacing the description of tasks and shots")
ap.add_argument("--orig-shots", action="store_true", help="E74: with --rewrites, keep the original few-shot descriptions")
ap.add_argument("--shot-ids", default=None, help="E74: comma-separated train task ids used as the few-shot examples")
ap.add_argument("--beams", type=int, default=0,
                help="E50: beam search with this many beams replaces greedy; the top beam is candidate 0, all beams are saved")
ap.add_argument("--think-on", action="store_true", help="pass enable_thinking=True (Bolt E4B's template defaults to off)")
ap.add_argument("--think-marker", default="</think>", help="text that ends the reasoning, for --strip-think")
ap.add_argument("--keep-special", action="store_true", help="decode with special tokens (needed when the marker is one)")
args = ap.parse_args()

os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data"))
os.environ.setdefault("HW4_OUTPUT_DIR", str(OUT))
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)

def nominal_size_b(name):
    """Size in billions written in the model name, e.g. 'Qwen3-1.7B' -> 1.7. The assignment's size limit is
    judged by this nominal size, not by the counted parameters."""
    sizes = re.findall(r"(\d+(?:\.\d+)?)[bB](?![a-zA-Z])", name.split("/")[-1])
    assert sizes, f"no size in the model name {name!r}"
    return float(sizes[-1])


import random, torch
from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig

SEED = 2026
BASE = ("Return only concise Python source. Define the requested function with its exact name. "
        "Include any required standard-library imports. Follow all rules and edge cases. "
        "Do not include a docstring, test or explanation.")
SYSTEM_PROMPTS = {
    "base": BASE,
    "edge": BASE + " Handle edge cases such as empty inputs, zero, negative numbers and duplicates. "
            "Return exactly the type the task implies (bool, int, float, str, list, tuple or dict).",
    "style": BASE + " Match the conventions of the examples: return the result instead of printing it, "
             "keep the given signature, and prefer the simplest direct solution.",
    "literal": BASE + " When the description is ambiguous, choose its most literal and most common "
               "interpretation, as a standard textbook exercise would.",
    "expert": "You are an expert Python programmer solving short programming exercises. " + BASE,
    "minimal": "Write the requested Python function. Reply with one Python code block only.",
    "full": "You are an expert Python programmer solving short programming exercises. " + BASE +
            " Handle edge cases such as empty inputs, zero, negative numbers and duplicates. "
            "Return exactly the type the task implies. When the description is ambiguous, choose its most "
            "literal and most common interpretation.",
}
SYSTEM_PROMPT = SYSTEM_PROMPTS[args.system]
V3_SHOTS = random.Random(SEED).sample(g["train_rows"], 3)
if args.shot_seed is not None:
    SHOTS = random.Random(args.shot_seed).sample(g["train_rows"], args.n_shots)
else:  # the V3 examples first; extra examples are drawn from the remaining tasks with seed 1
    rest = [r for r in g["train_rows"] if r not in V3_SHOTS]
    SHOTS = (V3_SHOTS + random.Random(1).sample(rest, max(0, args.n_shots - 3)))[: args.n_shots]
if args.shot_ids:
    by_id = {r["task_id"]: r for r in g["train_rows"]}
    SHOTS = [by_id[t] for t in args.shot_ids.split(",")]
if args.rewrites:  # replace only the description; keep "Implement this Python function:" and the signature
    _rw = json.loads(Path(args.rewrites).read_text())
    _sep = "\n\nImplement this Python function:"

    def _apply(r):
        if r["task_id"] not in _rw or _sep not in r["prompt"]:
            return r
        return dict(r, prompt=_rw[r["task_id"]].strip() + _sep + r["prompt"].split(_sep, 1)[1])
    if not args.orig_shots:
        SHOTS = [_apply(s) for s in SHOTS]
# Never score a task that is a few-shot example in this run or in V3 (so results stay comparable).
shot_ids = {s["task_id"] for s in SHOTS} | {s["task_id"] for s in V3_SHOTS}
print("system:", args.system, "| shots:", [s["task_id"] for s in SHOTS], flush=True)
rows = [dict(r, split="dev") for r in g["dev_rows"]] + \
       [dict(r, split="train") for r in g["train_rows"] if r["task_id"] not in shot_ids]
if args.rewrites:
    rows = [_apply(r) for r in rows]
if args.limit:
    rows = rows[: args.limit]


def chat(row):
    m = [] if args.no_system else [{"role": "system", "content": SYSTEM_PROMPT}]
    for s in SHOTS:
        m += [{"role": "user", "content": s["prompt"]},
              {"role": "assistant", "content": "```python\n" + s["code"].expandtabs(4).strip() + "\n```"}]
    m += [{"role": "user", "content": row["prompt"]}]
    if args.no_system:  # put the instructions in the first user turn instead
        m[0] = dict(m[0], content=SYSTEM_PROMPT + "\n\n" + m[0]["content"])
    return m


if args.strip_think:
    _clean = g["clean_code"]

    def _clean_after_think(raw, row):
        # keep only the final answer after the reasoning; an unfinished reasoning gives no answer
        if args.think_marker not in raw:
            return ""
        return _clean(raw.rsplit(args.think_marker, 1)[1], row)

    g["clean_code"] = _clean_after_think
    exec("pass", g)  # run_candidates looks clean_code up in g at call time


opts = dict(trust_remote_code=args.trust)
if args.cache:
    opts["cache_dir"] = args.cache
if args.generic_tokenizer:
    from transformers import PreTrainedTokenizerFast
    tok = PreTrainedTokenizerFast.from_pretrained(args.hub_id, padding_side="left", **opts)
else:
    tok = AutoTokenizer.from_pretrained(args.hub_id, padding_side="left", **opts)
import transformers
dtype_kw = "dtype" if int(transformers.__version__.split(".")[0]) >= 5 else "torch_dtype"
if args.vlm:
    from transformers import AutoModelForImageTextToText as _Auto
else:
    _Auto = AutoModelForCausalLM
model = _Auto.from_pretrained(args.hub_id, **{dtype_kw: torch.bfloat16}, **opts).to("cuda")
model.eval(); model.requires_grad_(False)
n_params = sum(p.numel() for p in model.parameters())
size_limit = 10 if args.inference_only else 2  # inference-only models: under 10B; trained: at most 2B
assert nominal_size_b(args.hub_id) <= size_limit, f"{args.hub_id} is over {size_limit}B by name"
print(f"nominal size {nominal_size_b(args.hub_id)}B, counted {n_params:,} parameters", flush=True)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token
eos = model.generation_config.eos_token_id
eos = list(eos) if isinstance(eos, (list, tuple)) else [eos if eos is not None else tok.eos_token_id]
for t in ("<|im_end|>", "<|EOT|>", "<|endoftext|>", "<|end_of_text|>", "<|eot_id|>", "<|im_end|>"):
    tid = tok.convert_tokens_to_ids(t)
    if isinstance(tid, int) and tid != tok.unk_token_id and tid is not None:
        eos.append(tid)
eos = list(dict.fromkeys(e for e in eos if e is not None))
model.generation_config = GenerationConfig(do_sample=False, max_new_tokens=args.max_new, pad_token_id=tok.pad_token_id,
                                           eos_token_id=eos)
kw = {"enable_thinking": False} if args.think_off else ({"enable_thinking": True} if args.think_on else {})
print(f"{args.tag}: {args.hub_id} {n_params:,} params, eos {eos}", flush=True)


@torch.inference_mode()
def gen(batch, n=0):
    prompts = [tok.apply_chat_template(chat(r), tokenize=False, add_generation_prompt=True, **kw) for r in batch]
    enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
    extra = dict(do_sample=True, num_return_sequences=n, temperature=args.temperature, top_p=args.top_p, top_k=0) if n else {}
    if not n and args.beams:
        extra = dict(num_beams=args.beams, num_return_sequences=args.beams, early_stopping=True)
    out = model.generate(input_ids=enc.input_ids, attention_mask=enc.attention_mask, **extra)
    texts = tok.batch_decode(out[:, enc.input_ids.shape[1]:], skip_special_tokens=not args.keep_special)
    k = n or (args.beams or 1)
    return [texts[i * k:(i + 1) * k] for i in range(len(batch))]


torch.manual_seed(SEED if args.sample_seed is None else args.sample_seed)
t0 = time.time()
raw = {}
with open(OUT / f"raw-21_{args.tag}.jsonl", "w") as log:
    for i in range(0, len(rows), args.batch):
        b = rows[i:i + args.batch]
        gr = gen(b); sa = gen(b, 8)
        for r, x, y in zip(b, gr, sa):
            raw[r["task_id"]] = x[:1] + y
            rec = {"task_id": r["task_id"], "greedy": x[:1], "samples": y}
            if args.beams:
                rec["beams"] = x
            log.write(json.dumps(rec) + "\n")
gen_min = (time.time() - t0) / 60
del model; gc.collect(); torch.cuda.empty_cache()

score = {s: {"greedy": 0, "vote": 0, "coverage": 0, "pass_at_1": 0.0, "n": 0} for s in ("dev", "train", "all")}
per_task = {}
for r in rows:
    inputs = g["assert_inputs"](r)
    codes, outs = g["run_candidates"](dict(r, inputs=inputs or []), raw[r["task_id"]]) if inputs else \
        ([g["clean_code"](a, r) for a in raw[r["task_id"]]], [[]] * 9)
    passed = [g["passes_dev"](r, c) for c in codes]
    w = g["vote"](outs)[0] if inputs else 0
    per_task[r["task_id"]] = {"split": r["split"], "passed": passed, "winner": w}
    for s in (r["split"], "all"):
        sc = score[s]; sc["n"] += 1
        sc["greedy"] += passed[0]; sc["vote"] += passed[w]; sc["coverage"] += any(passed)
        sc["pass_at_1"] += sum(passed) / len(passed)
for sc in score.values():
    sc["pass_at_1"] = round(sc["pass_at_1"] / max(sc["n"], 1), 4)
result = {"tag": args.tag, "hub_id": args.hub_id, "params": n_params, "generation_min": round(gen_min, 1),
          "score": score, "per_task": per_task}
(OUT / f"results-21_{args.tag}.json").write_text(json.dumps(result, indent=1))
a = score["all"]
print(f"{args.tag}: greedy {a['greedy']}/{a['n']} vote {a['vote']}/{a['n']} coverage {a['coverage']}/{a['n']} "
      f"pass@1 {a['pass_at_1']:.1%} | dev vote {score['dev']['vote']}/31 | {gen_min:.1f} min", flush=True)
