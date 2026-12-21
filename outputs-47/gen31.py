"""V31: candidate generation for the REPRODUCE.md method (steps 1, 2 and 4).

  step1  Qwen2.5-Coder-1.5B-Instruct + a V31 LoRA adapter, 0-shot (same system prompt sft24 trains with),
         10 samples at T=0.8 / top_p 0.95, at most 512 new tokens
  step2  Qwen2.5-Coder-7B-Instruct, inference only: 3 train examples retrieved by word-set Jaccard similarity of the
         descriptions, every prompt also lists the calls the function will get; 20 samples at T=0.8 / top_p 0.95,
         512 tokens; --seed 2026 or 2027
  step4  Qwen3-8B (revision b968826, bf16: the RTX 3090 has no FP8), inference only, thinking mode, 0-shot prompt
         with the call list; 4 samples at T=0.6 / top_p 0.95 / top_k 20; reasoning at most 6144 tokens (closed with
         </think> if it runs out), then the answer at most 1024 tokens; only the tasks in --tasks (step 3's routing)
Tasks: the 600 test tasks + dev 31 + the sft24 holdout 20 (the offline check); --tasks limits them to a list of ids.
Output: jsonl {"task_id", "greedy": [], "samples": [...]} (the sub142 / vote31 format), resumable (done ids skipped).
Usage: python gen31.py step1|step2|step4 OUT.jsonl [--adapter DIR] [--seed S] [--tasks ids.txt] [--limit N]
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, ast, json, os, re, sys, time
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
ap = argparse.ArgumentParser()
ap.add_argument("step", choices=["step1", "step2", "step4", "pred", "raw"]); ap.add_argument("out")
ap.add_argument("--adapter"); ap.add_argument("--seed", type=int, default=2026)
ap.add_argument("--tasks"); ap.add_argument("--limit", type=int, default=0); ap.add_argument("--batch", type=int, default=0)
ap.add_argument("--hub", help="smoke tests only: a smaller model with the same template")
ap.add_argument("--model", help="V37: step 2 with another model (e.g. Seed-Coder-8B-Instruct), same prompt and sampling")
ap.add_argument("--shots4", action="store_true", help="V40: step 4 with the Jaccard 3 shots (as step 2)")
ap.add_argument("--beams", type=int, default=0, help="V43: step 2 beam search (top beam saved as the greedy answer)")
ap.add_argument("--hint", help="V44: step 4 with a disagreement note per task (jsonl {task_id, hint})")
ap.add_argument("--dry", action="store_true", help="print the first prompt and exit (no model load)")
ap.add_argument("--prompts", help="raw: jsonl of {id, messages}; Qwen3-8B thinking, 1 answer each (V42 judge)")
ap.add_argument("--k", type=int, default=3, help="step 2: number of Jaccard-retrieved shots (5-shot check)")
ap.add_argument("--shots3", action="store_true", help="V33: step 1 with the V3 3-shot prompt (adapters trained as in V30)")
args = ap.parse_args()

os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", "/tmp")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text()); src = lambda i: "".join(nb["cells"][i]["source"])
g = {}; exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

SYSTEM_PROMPT = (  # = sft24.SYSTEM_PROMPT (the V3 prompt)
    "Return only concise Python source. Define the requested function with its exact name. "
    "Include any required standard-library imports. Follow all rules and edge cases. "
    "Do not include a docstring, test or explanation."
)
HOLDOUT = {"MBPP/726", "MBPP/611", "MBPP/781", "MBPP/767", "MBPP/606", "MBPP/735", "MBPP/800", "MBPP/630",
           "MBPP/615", "MBPP/759", "MBPP/801", "MBPP/784", "MBPP/631", "MBPP/629", "MBPP/799", "MBPP/626",
           "MBPP/740", "MBPP/809", "MBPP/802", "MBPP/745"}  # = sft24.HOLDOUT
train_rows = g["train_rows"]
import random
SHOTS3 = random.Random(2026).sample(train_rows, 3)  # = sft24.SHOTS (SEED 2026)
rows = list(g["questions"]) + list(g["dev_rows"]) + [r for r in train_rows if r["task_id"] in HOLDOUT]
if args.step == "raw":
    rows = [dict(task_id=x["id"], messages=x["messages"]) for x in map(json.loads, open(args.prompts))]
if args.tasks:
    keep = set(Path(args.tasks).read_text().split()); rows = [r for r in rows if r["task_id"] in keep]
if args.limit:
    rows = rows[: args.limit]
done = set()
if Path(args.out).exists():
    done = {json.loads(l)["task_id"] for l in open(args.out)}
rows = [r for r in rows if r["task_id"] not in done]


def desc(r):
    return r["prompt"].split("\n\nImplement")[0]


def calls(r):
    """The calls the function will get: test inputs, or the left side of each assert (never the expected value)."""
    out = []
    if "inputs" in r:
        for s in r["inputs"]:
            try:
                t = ast.parse(s, mode="eval").body
                a = ", ".join(ast.unparse(e) for e in t.elts) if isinstance(t, ast.Tuple) else ast.unparse(t)
            except SyntaxError:
                a = s
            out.append(f"{r['entry_point']}({a})")
    else:
        for s in r.get("test_list", []):
            try:
                t = ast.parse(s).body[0].test
                t = t.left if isinstance(t, ast.Compare) else t
                out.append(ast.unparse(t))
            except Exception:
                pass
    return out


def with_calls(r):
    c = calls(r)
    return r["prompt"].rstrip("\n") + ("\n\nIt will be called like this:\n" + "\n".join(c) if c else "")


WORDS = lambda s: set(re.findall(r"[a-z0-9]+", s.lower()))
def shots(r, k=3):
    w = WORDS(desc(r))
    pool = [t for t in train_rows if t["task_id"] != r["task_id"]]
    return sorted(pool, key=lambda t: -len(w & WORDS(desc(t))) / max(len(w | WORDS(desc(t))), 1))[:k]


def answer(code):
    return "```python\n" + code.expandtabs(4).strip() + "\n```"


def chat(r):
    if args.step == "step1":
        m = [{"role": "system", "content": SYSTEM_PROMPT}]
        for t in (SHOTS3 if args.shots3 else []):  # = sft24.chat with --shots 3
            m += [{"role": "user", "content": t["prompt"]}, {"role": "assistant", "content": answer(t["code"])}]
        return m + [{"role": "user", "content": r["prompt"]}]
    if args.step == "step2":
        m = [{"role": "system", "content": SYSTEM_PROMPT}]
        for s in shots(r, args.k):
            m += [{"role": "user", "content": with_calls(s)}, {"role": "assistant", "content": answer(s["code"])}]
        return m + [{"role": "user", "content": with_calls(r)}]
    if args.step == "pred":  # V41: Qwen3 predicts each call's return value
        return [{"role": "system", "content": PRED_PROMPT},
                {"role": "user", "content": desc(r) + "\n\nCalls:\n" + "\n".join(calls(r))}]
    if args.step == "raw":
        return r["messages"]
    m = [{"role": "system", "content": SYSTEM_PROMPT}]
    for s in (shots(r, 3) if args.shots4 else []):  # V40
        m += [{"role": "user", "content": with_calls(s)}, {"role": "assistant", "content": answer(s["code"])}]
    return m + [{"role": "user", "content": with_calls(r) + ("\n\n" + HINT[r["task_id"]] if r["task_id"] in HINT else "")}]


HINT = {x["task_id"]: x["hint"] for x in map(json.loads, open(args.hint))} if args.hint else {}


PRED_PROMPT = ("You work out exactly what a Python function described in words returns. For each call, reason about the "
               "exact return value (type, order, formatting). Then answer with one line per call, in the given order, "
               "exactly in the form: assert CALL == VALUE   where VALUE is a Python literal. Write nothing else after "
               "the assert lines.")


THINK = args.step in ("step4", "pred", "raw")  # Qwen3-8B thinking mode
hub = {"step1": "Qwen/Qwen2.5-Coder-1.5B-Instruct", "step2": "Qwen/Qwen2.5-Coder-7B-Instruct"}.get(args.step, "Qwen/Qwen3-8B")
rev = "b968826d9c46dd6066d109eabc6255188de91218" if THINK and not args.hub else None
hub = args.hub or args.model or hub
tok = AutoTokenizer.from_pretrained(hub, padding_side="left", revision=rev)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token
if args.dry:
    print(tok.apply_chat_template(chat(rows[0]), tokenize=False, add_generation_prompt=True, **(dict(enable_thinking=True) if THINK else {}))); raise SystemExit
model = AutoModelForCausalLM.from_pretrained(hub, torch_dtype=torch.bfloat16, revision=rev).to("cuda").eval()
if args.adapter:
    from peft import PeftModel
    model = PeftModel.from_pretrained(model, args.adapter).merge_and_unload()
assert args.step != "step1" or args.adapter, "step1 needs the trained adapter"
im_end = tok.convert_tokens_to_ids("<|im_end|>")  # Seed-Coder has no <|im_end|>: its turns end with the eos token
eos = list(dict.fromkeys([t for t in (im_end, tok.eos_token_id) if t is not None and t != tok.unk_token_id]))
torch.manual_seed(args.seed)
N = {"step1": 10, "step2": 20, "step4": 4}.get(args.step, 1)
B = args.batch or {"step1": 8, "step2": 2}.get(args.step, 1)
tkw = dict(enable_thinking=True) if THINK else {}
print(f"{args.step}: {hub} adapter={args.adapter} seed={args.seed} {len(rows)} tasks to do ({len(done)} done), "
      f"{N} samples, batch {B}", flush=True)


@torch.inference_mode()
def sample(prompts, n, max_new, stop, **kw):
    enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
    out = model.generate(input_ids=enc.input_ids, attention_mask=enc.attention_mask, max_new_tokens=max_new,
                         do_sample=True, num_return_sequences=n, eos_token_id=stop, pad_token_id=tok.pad_token_id,
                         use_cache=True, **kw)
    return out[:, enc.input_ids.shape[1]:]


def gen(batch):
    prompts = [tok.apply_chat_template(chat(r), tokenize=False, add_generation_prompt=True, **tkw) for r in batch]
    if args.beams:  # V43: deterministic beam search, the top beam only
        enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        with torch.inference_mode():
            out = model.generate(input_ids=enc.input_ids, attention_mask=enc.attention_mask, max_new_tokens=512,
                                 do_sample=False, num_beams=args.beams, num_return_sequences=1, eos_token_id=eos,
                                 pad_token_id=tok.pad_token_id, use_cache=True)
        return [[t] for t in tok.batch_decode(out[:, enc.input_ids.shape[1]:], skip_special_tokens=True)]
    if not THINK:
        ids = sample(prompts, N, 512, eos, temperature=0.8, top_p=0.95, top_k=0)
        texts = tok.batch_decode(ids, skip_special_tokens=True)
        return [texts[i * N:(i + 1) * N] for i in range(len(batch))]
    think_end = tok.convert_tokens_to_ids("</think>")
    kw = dict(temperature=0.6, top_p=0.95, top_k=20)
    ids = sample(prompts, N, 6144, [think_end] + eos, **kw)  # phase 1: reasoning, stops at </think>
    res = []
    for i in range(len(batch)):
        second, direct = [], {}
        for j in range(N):
            raw = ids[i * N + j].tolist()
            stop = next((k for k, t in enumerate(raw) if t in eos or t == think_end), None)
            seq = raw[:stop] if stop is not None else raw
            if stop is not None and raw[stop] == think_end:  # reasoning closed: the answer comes next
                second.append(prompts[i] + tok.decode(seq + [think_end], skip_special_tokens=False) + "\n\n")
            elif stop is not None:  # answered without closing the reasoning block
                direct[j] = tok.decode(seq, skip_special_tokens=True); second.append(None)
            else:  # out of reasoning budget: close it
                second.append(prompts[i] + tok.decode(seq, skip_special_tokens=False) + "\n</think>\n\n")
        todo = [p for p in second if p is not None]
        ans = iter(tok.batch_decode(sample(todo, 1, 1024, eos, **kw), skip_special_tokens=True)) if todo else iter([])
        res.append([direct[j] if second[j] is None else next(ans) for j in range(N)])  # phase 2: answer
    return res


t0 = time.time()
with open(args.out, "a") as f:
    for i in range(0, len(rows), B):
        b = rows[i:i + B]
        for r, texts in zip(b, gen(b)):
            f.write(json.dumps({"task_id": r["task_id"], "greedy": texts if args.beams else [],
                                "samples": [] if args.beams else texts}) + "\n")
        f.flush()
        print(f"{i + len(b)}/{len(rows)} tasks, {(time.time() - t0) / 60:.1f} min", flush=True)
print(f"{args.step} done: {len(rows)} tasks in {(time.time() - t0) / 60:.1f} min", flush=True)
