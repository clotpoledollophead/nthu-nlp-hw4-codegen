"""E141: debugger-in-the-loop repair before voting.
For one model and one E120 seed, every distinct candidate that fails the rule-based debugger gets fed back to the
same model with the debugger's message, up to ROUNDS times, until it passes. Debugger checks:
  crash      : the candidate does not run on the task's calls (message: call + first error, as in E94)
  degenerate : it runs but returns the same value for every (distinct) call, or returns its first argument unchanged
The model may keep a degenerate answer if it decides the constant result is correct (we then accept it).
Covers the 131 offline tasks (original descriptions) and the 600 test tasks of that seed's run.
Output: outputs-47/rep141_<model>_s<seed>.json {task: {code: {"kind": ..., "rounds": [raw, ...], "final": code|null}}}
Usage: rep145.py <seed-coder-8b|coder-7b|ox|k2-low> SEED [SEED ...]
E145: also OxCoder-9B and K2-Horizon-7B (repairs in K2 no-think mode: think block closed by a prefill)."""
# Generative AI usage: written with help from Claude (Anthropic).
import ast, json, sys, time, random
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-42")
from nbfuncs import g, ROOT

M, SEEDS = sys.argv[1], [int(s) for s in sys.argv[2:]]
ROUNDS = 2
O21 = ROOT / "outputs-21"; OUT = ROOT / "outputs-47"
HUB = {"seed-coder-8b": "/workspace/hf_cache/models/Seed-Coder-8B-Instruct", "coder-7b": "Qwen/Qwen2.5-Coder-7B-Instruct",
       "ox": "/workspace/hf_cache/models/OxCoder-9B", "k2-low": "/workspace/hf_cache/models/K2-Horizon-7B"}[M]
RAW = {"seed-coder-8b": "raw-21_v21t-sc-s{}", "coder-7b": "raw-21_v21t-c7-s{}", "ox": "raw-21_e145-ox-s{}",
       "k2-low": "raw-21_e145-k2-low-s{}"}[M]
FILE = {"seed-coder-8b": "sc", "coder-7b": "c7", "ox": "ox", "k2-low": "k2"}[M]
TKW = {"ox": {"enable_thinking": False}, "k2-low": {"reasoning_effort": "low"}}.get(M)
SPEC = next((s for s in g["MODEL_SPECS"] if s["tag"] == M), {"template_kwargs": TKW})
PREFILL = "</ifm|think_faster>" if M == "k2-low" else ""
BATCH = {"seed-coder-8b": 4, "coder-7b": 8, "ox": 2, "k2-low": 2}[M]
MK = ["</ifm|think_faster>", "</ifm|think_fast>", "</ifm|think>"]
def strip_think(raw):
    if M != "k2-low": return raw
    hits = [(raw.rfind(m), m) for m in MK if m in raw]
    if not hits: return ""
    pos, m = max(hits); return raw[pos + len(m):]
def shot_think(msgs):
    return [dict(x, think_faster="") if M == "k2-low" and x["role"] == "assistant" else x for x in msgs]

shots = {s["task_id"] for s in random.Random(2026).sample(g["train_rows"], 3)}
rows = {}
for r in g["dev_rows"] + [r for r in g["train_rows"] if r["task_id"] not in shots]:
    i = g["assert_inputs"](r)
    if i: rows[r["task_id"]] = dict(r, inputs=i)
for l in open(ROOT / "data/test.jsonl"):
    r = json.loads(l); rows[r["task_id"]] = r


def key(v):
    return json.dumps(g["canonical"](v), sort_keys=True, default=repr)


def debugger(row, code, outs):
    """None if the candidate passes, else (kind, message for the model)."""
    calls = "\n".join(g["call_text"](row, a) for a in row["inputs"])
    if not outs:
        return "crash", (f"Your function fails on the real calls. The tests call it like this:\n```python\n{calls}\n```\n"
                         f"Error: {g['error_message'](row, code)}\n"
                         "Look at the argument types in these calls, which may differ from the description. "
                         "Rewrite the function so it works for these calls and still does what the description asks. "
                         "Return only the corrected Python source.")
    if len(outs) < 3 or len(set(row["inputs"])) < 3:
        return None
    shown = "\n".join(f"{g['call_text'](row, a)}  ->  {repr(o)[:80]}" for a, o in zip(row["inputs"], outs))
    if len({key(o) for o in outs}) == 1:
        why = "returns the same value for every call"
    else:
        try:
            firsts = [ast.literal_eval(a)[0] for a in row["inputs"]]
        except Exception:
            return None
        if not all(key(o) == key(f) for o, f in zip(outs, firsts)):
            return None
        why = "returns its first argument unchanged for every call"
    return "degenerate", (f"Your function runs, but it {why}:\n```python\n{shown}\n```\n"
                          "Different inputs usually give different results, so this may be a bug (for example an early "
                          "return, a condition that is never true, or an input that is never changed). Check the function "
                          "against the description. If it is wrong, rewrite it; if these results really are correct, return "
                          "the same function unchanged. Return only the Python source.")


if M == "ox":
    from transformers import AutoModelForImageTextToText as _Auto
else:
    _Auto = AutoModelForCausalLM
tok = AutoTokenizer.from_pretrained(HUB, padding_side="left", trust_remote_code=(M == "k2-low"))
model = _Auto.from_pretrained(HUB, dtype=torch.bfloat16, trust_remote_code=(M == "k2-low")).to("cuda").eval(); model.requires_grad_(False)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token


EOS = model.generation_config.eos_token_id
EOS = list(EOS) if isinstance(EOS, (list, tuple)) else [EOS if EOS is not None else tok.eos_token_id]
for _t in ("<|im_end|>", "<|EOT|>", "<|endoftext|>", "<|end_of_text|>", "<|eot_id|>"):
    _i = tok.convert_tokens_to_ids(_t)
    if isinstance(_i, int) and _i != tok.unk_token_id: EOS.append(_i)
EOS = list(dict.fromkeys(e for e in EOS if e is not None))


def generate(msgs):
    prompts = [tok.apply_chat_template(shot_think(m), tokenize=False, add_generation_prompt=True, **SPEC["template_kwargs"]) + PREFILL
               for m in msgs]
    out = []
    for i in range(0, len(prompts), BATCH):
        enc = tok(prompts[i:i + BATCH], padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        with torch.inference_mode():
            o = model.generate(**enc, do_sample=False, max_new_tokens=512, pad_token_id=tok.pad_token_id, eos_token_id=EOS)
        out += tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
    return out


import os
LIM = int(os.environ.get("LIM", "0"))  # smoke test: only the first LIM failing codes
for seed in SEEDS:
    t0 = time.time()
    raw = {json.loads(l)["task_id"]: json.loads(l) for l in open(O21 / (RAW.format(seed) + ".jsonl"))}
    jobs = []  # [task, row, original code, messages so far, kind, rounds]
    for t, row in rows.items():
        if t not in raw: continue
        codes, outs = g["run_candidates"](row, [strip_think(x) for x in raw[t]["greedy"] + raw[t]["samples"]])
        seen = set()
        for c, o in zip(codes, outs):
            if not c.strip() or c in seen: continue
            seen.add(c); d = debugger(row, c, o)
            if d:
                msgs = g["chat_messages"](row, None) + [{"role": "assistant", "content": g["format_answer"](c)},
                                                       {"role": "user", "content": d[1]}]
                jobs.append([t, row, c, msgs, d[0], []])
    if LIM: jobs = jobs[:LIM]
    print(f"{M} s{seed}: {len(jobs)} distinct failing codes ({sum(j[4] == 'crash' for j in jobs)} crash) "
          f"in {time.time() - t0:.0f} s", flush=True)
    res, live = {}, jobs
    for rnd in range(ROUNDS):
        texts = generate([j[3] for j in live]); nxt = []
        for j, text in zip(live, texts):
            t, row, c = j[0], j[1], j[2]; j[5].append(text)
            new = g["clean_code"](text, row); outs = g["collect_outputs"](row, new) if new.strip() else []
            d = debugger(row, new, outs)
            if d and d[0] == "degenerate" and key(outs) and new.strip() == c.strip():
                d = None  # the model kept the same code: it says the constant result is correct
            if d is None:
                res.setdefault(t, {})[c] = {"kind": j[4], "rounds": j[5], "final": new}
            elif rnd + 1 < ROUNDS:
                j[3] = j[3] + [{"role": "assistant", "content": text}, {"role": "user", "content": d[1]}]; nxt.append(j)
            else:
                res.setdefault(t, {})[c] = {"kind": j[4], "rounds": j[5], "final": None}
        print(f"  round {rnd + 1}: {len(live)} sent, {len(live) - len(nxt)} done", flush=True)
        live = nxt
    (OUT / f"rep145_{FILE}_s{seed}.json").write_text(json.dumps(res))
    print(f"{M} s{seed}: wrote {len(res)} tasks in {(time.time() - t0) / 60:.1f} min", flush=True)
