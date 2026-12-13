"""E95 generation: disagreement-guided regeneration.
A task is "low agreement" when, in a fixed V21-style candidate set (each model's first run: 1 greedy + 8 samples, 18
candidates), the biggest output group has at most 8 of 18 candidates and at least two output groups exist. For each such
task we run the two biggest groups' code on the task's inputs, find the first call where they return different
results, and show the model that call and both results (in a random order, without saying which group is bigger):
the V21 prompt, with this note added after the task. Each model then writes 1 greedy + 8 sampled (T=1.0) answers.
No expected output is shown; the note contains only results of the model's own earlier answers.

  gen44.py --prep <set> [<set> ...]          CPU: write outputs-44/feedback44_<set>.json
  gen44.py <seed-coder-8b|coder-7b> <set>...  GPU: write outputs-44/raw-44_<model>-<set>.jsonl (raw-21 format)
Sets: orig (original descriptions), rwA (E74 rewrites), rwD (E93 rewrites)."""
# Generative AI usage: written with help from Claude (Anthropic).
import json, random, sys, time, zlib
from collections import Counter
from pathlib import Path
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-42")
from nbfuncs import g, ROOT

O21 = ROOT / "outputs-21"; OUT = ROOT / "outputs-44"
REWRITES = {"rwA": ROOT / "outputs-31/rewrites31.json", "rwD": ROOT / "outputs-40/rewrites41.json"}
FIRST = {"orig": ("seed-coder-8b", "coder-7b-s0")}  # first run of each model (as in sel30.build_pools)
SEP = "\n\nImplement this Python function:"
LOW = 8
rows = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}


def load(tag):
    return {x["task_id"]: x for x in map(json.loads, open(O21 / f"raw-21_{tag}.jsonl"))}


def task_row(t, st):
    r = dict(rows[t])
    rw = json.loads(REWRITES[st].read_text()) if st in REWRITES else {}
    if t in rw:
        r["prompt"] = rw[t].strip() + SEP + r["prompt"].split(SEP, 1)[1]
    r["inputs"] = g["assert_inputs"](r) or []
    return r


def show(v, n=200):
    s = repr(v)
    return s if len(s) <= n else s[:n] + " ..."


def prep(st):
    sk, ck = FIRST.get(st, (f"seed-coder-8b-{st}-s0", f"coder-7b-{st}-s0"))
    S, C = load(sk), load(ck)
    out = {}
    for t in S:
        if t not in rows or t not in C:
            continue
        r = task_row(t, st)
        if not r["inputs"]:
            continue
        answers = S[t]["greedy"][:1] + C[t]["greedy"][:1] + S[t]["samples"][:8] + C[t]["samples"][:8]
        codes, outs = g["run_candidates"](r, answers)
        key = [json.dumps(g["canonical"](o), sort_keys=True) if o else None for o in outs]
        n = Counter(k for k in key if k is not None)
        top = n.most_common(2)
        if len(top) < 2 or top[0][1] > LOW:
            continue
        a, b = (json.loads(top[0][0]), json.loads(top[1][0]))
        j = next(i for i in range(len(a)) if a[i] != b[i])
        pair = [a[j], b[j]]
        random.Random(zlib.crc32(t.encode())).shuffle(pair)
        out[t] = dict(call=g["call_text"](r, r["inputs"][j]), results=[show(x) for x in pair],
                      top=[top[0][1], top[1][1]], groups=len(n), crashed=sum(k is None for k in key))
    (OUT / f"feedback44_{st}.json").write_text(json.dumps(out, indent=1))
    print(f"{st}: {len(out)} low-agreement tasks with two disagreeing groups", flush=True)


def note(fb):
    return (f"\n\nTwo earlier answers to this task disagree on the call `{fb['call']}`: one returns "
            f"`{fb['results'][0]}`, the other returns `{fb['results'][1]}`. At most one of them is right. Read the "
            f"description carefully, decide which result it asks for, and write the function."
            + (" (Tuples are shown as lists here.)" if any("[" in x for x in fb["results"]) else ""))


def generate(M, sets):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    hub = {"seed-coder-8b": "/workspace/hf_cache/models/Seed-Coder-8B-Instruct",
           "coder-7b": "Qwen/Qwen2.5-Coder-7B-Instruct"}[M]
    spec = next(s for s in g["MODEL_SPECS"] if s["tag"] == M)
    tok = AutoTokenizer.from_pretrained(hub, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(hub, dtype=torch.bfloat16).to("cuda").eval(); model.requires_grad_(False)
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    for st in sets:
        t0 = time.time(); torch.manual_seed(2026)
        fb = json.loads((OUT / f"feedback44_{st}.json").read_text())
        jobs = []
        for t, f in fb.items():
            msgs = g["chat_messages"](task_row(t, st))
            msgs[-1] = dict(msgs[-1], content=msgs[-1]["content"] + note(f))
            jobs.append((t, tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True,
                                                    **spec["template_kwargs"])))
        res = {}
        for i in range(0, len(jobs), 2):
            b = jobs[i:i + 2]
            enc = tok([p for _, p in b], padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
            L = enc.input_ids.shape[1]
            with torch.inference_mode():
                gr = model.generate(**enc, do_sample=False, max_new_tokens=512, pad_token_id=tok.pad_token_id)
                sm = model.generate(**enc, do_sample=True, temperature=1.0, top_p=1.0, top_k=0, num_return_sequences=8,
                                    max_new_tokens=512, pad_token_id=tok.pad_token_id)
            gt = tok.batch_decode(gr[:, L:], skip_special_tokens=True)
            stx = tok.batch_decode(sm[:, L:], skip_special_tokens=True)
            for k, (t, _) in enumerate(b):
                res[t] = dict(task_id=t, greedy=[gt[k]], samples=stx[8 * k:8 * k + 8])
        with (OUT / f"raw-44_{M}-{st}.jsonl").open("w") as f:
            for x in res.values():
                f.write(json.dumps(x) + "\n")
        print(f"{M} {st}: {len(jobs)} tasks in {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "--prep":
        for st in sys.argv[2:]:
            prep(st)
    else:
        generate(sys.argv[1], sys.argv[2:])
