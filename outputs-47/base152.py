"""E151 / E152: base (pre-trained, not instruction-tuned) code models.
Base models were pre-trained on GitHub-style code (MBPP may be in it, allowed here) and were never taught to follow a
reworded description, so their code may track the original MBPP behaviour that the grader seems to follow.
  lp  SEED...   E151: for every distinct V21 candidate (Seed + 7B) of the offline tasks (and test with --test),
                score the code by its token log-probability under the base model, given the description as a
                docstring. Output outputs-47/lp151_<model>.json {task: {code: [sum_logprob, n_tokens]}} (cumulative).
  gen SEED...   E152: the base model writes candidates in completion format (3 shots = V21's few-shot tasks,
                description as a docstring, then the signature); 1 greedy + 8 samples (T=0.8, top-p 0.95).
                Output outputs-21/raw-21_e152-<model>-s<seed>.jsonl in the bench21 format.
Usage: base152.py scb|c7b lp|gen SEED... [--test]"""
# Generative AI usage: written with help from Claude (Anthropic).
import json, sys, time, random, os
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-42")
from nbfuncs import g, ROOT

M, MODE = sys.argv[1], sys.argv[2]
TEST = "--test" in sys.argv
SEEDS = [int(a) for a in sys.argv[3:] if a != "--test"]
HUB = {"scb": "/workspace/hf_cache/models/Seed-Coder-8B-Base", "c7b": "/workspace/hf_cache/models/Qwen2.5-Coder-7B"}[M]
O21 = ROOT / "outputs-21"; O47 = ROOT / "outputs-47"
shot_rows = random.Random(2026).sample(g["train_rows"], 3)
shots = {s["task_id"] for s in shot_rows}
rows = {}
for r in g["dev_rows"] + [r for r in g["train_rows"] if r["task_id"] not in shots]:
    i = g["assert_inputs"](r)
    if i: rows[r["task_id"]] = dict(r, inputs=i)
offline = set(rows)
if TEST:
    for l in open(ROOT / "data/test.jsonl"):
        r = json.loads(l); rows[r["task_id"]] = r

def desc(row):
    return row["prompt"].split("Implement this Python function:")[0].strip()
def sig(row):
    return row["prompt"].split("Implement this Python function:")[-1].strip()
def head(row):
    return '"""\n' + desc(row) + '\n"""\n'
FEW = "".join(head(r) + r["code"].strip().replace("\r\n", "\n") + "\n\n\n" for r in shot_rows)

tok = AutoTokenizer.from_pretrained(HUB)
model = AutoModelForCausalLM.from_pretrained(HUB, dtype=torch.bfloat16).to("cuda").eval(); model.requires_grad_(False)
if tok.pad_token_id is None: tok.pad_token = tok.eos_token

if MODE == "lp":
    out = O47 / f"lp151_{M}.json"
    LP = json.loads(out.read_text()) if out.exists() else {}
    @torch.inference_mode()
    def score(prefix, code):
        a = tok(prefix, add_special_tokens=False).input_ids; b = tok(code, add_special_tokens=False).input_ids
        ids = torch.tensor([a + b], device="cuda")
        lp = torch.log_softmax(model(ids).logits[0, len(a) - 1:-1].float(), -1)
        return [float(lp.gather(1, ids[0, len(a):, None]).sum()), len(b)]
    for s in SEEDS:
        t0 = time.time(); n = 0
        pools = [{json.loads(l)["task_id"]: json.loads(l) for l in open(O21 / f"raw-21_v21t-{m}-s{s}.jsonl")} for m in ("sc", "c7")]
        for tid, row in rows.items():
            texts = [a for p in pools for a in p[tid]["greedy"] + p[tid]["samples"]]
            d = LP.setdefault(tid, {})
            for c in dict.fromkeys(g["clean_code"](t, row) for t in texts):
                if c and c not in d: d[c] = score(FEW + head(row), c.strip() + "\n"); n += 1
        out.write_text(json.dumps(LP)); print(f"lp {M} s{s}: {n} new codes in {time.time() - t0:.0f}s", flush=True)
    sys.exit()

if MODE == "pred":
    # E153: the base model completes MBPP-format test lines "assert f(args) == " (greedy, one line). Shots: the
    # 3 few-shot tasks with their real MBPP asserts. Output outputs-47/pred153_<model>.json {task: [text per input]}
    FEWT = "".join(head(r) + "\n".join(r["test_list"]) + "\n\n\n" for r in shot_rows)
    tok.padding_side = "left"; out = O47 / f"pred153_{M}.json"; t0 = time.time()
    items = [(t, j, FEWT + head(rows[t]) + "assert " + g["call_text"](rows[t], a) + " == ")
             for t in rows for j, a in enumerate(rows[t]["inputs"])]
    res = {t: [None] * len(rows[t]["inputs"]) for t in rows}
    for i in range(0, len(items), 16):
        b = items[i:i + 16]
        enc = tok([x[2] for x in b], return_tensors="pt", padding=True, add_special_tokens=False).to("cuda")
        with torch.inference_mode():
            o = model.generate(**enc, do_sample=False, max_new_tokens=160, pad_token_id=tok.pad_token_id)
        for (t, j, _), txt in zip(b, tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)):
            res[t][j] = txt.split("\n")[0].strip()
    out.write_text(json.dumps(res)); print(f"pred {M}: {len(items)} calls in {(time.time() - t0) / 60:.1f} min", flush=True)
    sys.exit()

STOPS = ['\n"""', "\n\n\n", "\nassert ", "\nprint(", "\nif __name__", "\n# Test", "\n# Example"]
class Stop(StoppingCriteria):
    def __init__(self, n): self.n = n
    def __call__(self, ids, scores, **kw):
        txt = tok.batch_decode(ids[:, self.n:])
        return torch.tensor([any(s in t for s in STOPS) or tok.eos_token in t for t in txt], device=ids.device)
def cut(t):
    for s in STOPS: t = t.split(s)[0]
    return t
def gen(prompts, sample, n):
    res = []
    B = 2 if sample else 8
    for i in range(0, len(prompts), B):
        enc = tok(prompts[i:i + B], return_tensors="pt", padding=True, add_special_tokens=False).to("cuda")
        L = enc.input_ids.shape[1]
        kw = dict(do_sample=True, temperature=0.8, top_p=0.95) if sample else dict(do_sample=False)
        with torch.inference_mode():
            o = model.generate(**enc, max_new_tokens=400, pad_token_id=tok.pad_token_id, num_return_sequences=n,
                               stopping_criteria=[Stop(L)], **kw)
        dec = tok.batch_decode(o[:, L:], skip_special_tokens=True)
        res += [[cut(dec[j * n + k]) for k in range(n)] for j in range(len(dec) // n)]
    return res
tok.padding_side = "left"
for s in SEEDS:
    t0 = time.time(); torch.manual_seed(s); random.seed(s)
    tids = [t for t in rows if TEST or t in offline]
    prompts = [FEW + head(rows[t]) + sig(rows[t]) + "\n" for t in tids]
    gr = gen(prompts, False, 1); sm = gen(prompts, True, 8)
    tag = f"e152-{M}-{'test-' if TEST else ''}s{s}"
    with open(O21 / f"raw-21_{tag}.jsonl", "w") as f:
        for t, a, b in zip(tids, gr, sm):
            f.write(json.dumps({"task_id": t, "greedy": [sig(rows[t]) + "\n" + x for x in a],
                                "samples": [sig(rows[t]) + "\n" + x for x in b]}) + "\n")
    print(f"gen {M} s{s}: {len(tids)} tasks in {(time.time() - t0) / 60:.1f} min", flush=True)
