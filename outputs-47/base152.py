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
SEQ = "--seq" in sys.argv
HARNESS = "--harness" in sys.argv  # E159: MBPP evaluation-harness prompt (Austin et al. 2021 format)
LPF = "--lp" in sys.argv  # E160: also keep the log-probability of each greedy prediction line
NS = int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 0
SEEDS = [int(a) for i, a in enumerate(sys.argv[3:], 3) if not a.startswith("--") and sys.argv[i - 1] != "--n"]
HUB = {"scb": "/workspace/hf_cache/models/Seed-Coder-8B-Base", "c7b": "/workspace/hf_cache/models/Qwen2.5-Coder-7B",
       "sc2": "/workspace/hf_cache/models/starcoder2-7b",
       "dsb": "/workspace/hf_cache/models/deepseek-coder-6.7b-base"}[M]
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
if M == "dsb":  # E159: this transformers loads DeepSeek's byte-level BPE as a SentencePiece Llama tokenizer
    from transformers import PreTrainedTokenizerFast  # (drops spaces/newlines); use tokenizer.json directly
    _c = json.load(open(HUB + "/tokenizer_config.json")); _s = lambda x: x["content"] if isinstance(x, dict) else x
    tok = PreTrainedTokenizerFast(tokenizer_file=HUB + "/tokenizer.json", bos_token=_s(_c["bos_token"]), eos_token=_s(_c["eos_token"]))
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
    # E157: --seq   each call's prompt also holds the model's own earlier asserts of the same task (like the
    #               original test file), calls predicted in order
    #       --n K   K samples per call (T=0.8, top-p 0.95) instead of greedy: {task: [[text]*K per input]}
    FEWT = "".join(head(r) + "\n".join(r["test_list"]) + "\n\n\n" for r in shot_rows)
    HP = lambda r: f"You are an expert Python programmer, and here is your task: {desc(r)} Your code should pass these tests:\n\n"
    if HARNESS:  # E159: shots in the harness format, target = header + its asserts (sequential)
        FEWT = "".join(HP(r) + "\n".join(r["test_list"]) + "\n[BEGIN]\n" + r["code"].strip().replace("\r\n", "\n") + "\n[DONE]\n"
                       for r in shot_rows)
        head = HP; SEQ = True
    tok.padding_side = "left"; t0 = time.time(); torch.manual_seed(0)
    out = O47 / f"pred{160 if LPF else 159 if HARNESS else 157 if (SEQ or NS) else 153}_{M}{'_harness' if HARNESS else '_seq' if SEQ else ''}{f'_n{NS}' if NS else ''}{'_lp' if LPF else ''}.json"
    res = {t: [None] * len(rows[t]["inputs"]) for t in rows}
    def run(items, bs):
        outs = []
        if M == "dsb": items = [tok.bos_token + x for x in items]; bs = min(bs, 4)
        if LPF: bs = min(bs, 4)
        for i in range(0, len(items), bs):
            enc = tok(items[i:i + bs], return_tensors="pt", padding=True, add_special_tokens=False).to("cuda")
            kw = dict(do_sample=True, temperature=0.8, top_p=0.95, num_return_sequences=NS) if NS else dict(do_sample=False)
            with torch.inference_mode():
                o = model.generate(**enc, max_new_tokens=160, pad_token_id=tok.pad_token_id, **kw,
                                   **(dict(return_dict_in_generate=True, output_scores=True) if LPF else {}))
            if LPF:  # [text, sum logprob, n tokens, min token logprob] over the tokens of the first line
                ts = model.compute_transition_scores(o.sequences, o.scores, normalize_logits=True).float().cpu()
                gen_ids = o.sequences[:, enc.input_ids.shape[1]:].cpu()
                for r in range(gen_ids.shape[0]):
                    lps, txt = [], ""
                    for k, tid_ in enumerate(gen_ids[r].tolist()):
                        if tid_ == tok.pad_token_id or tid_ == tok.eos_token_id: break
                        piece = tok.decode([tid_]); lps.append(float(ts[r, k]))
                        if "\n" in piece: break
                    full = tok.decode(gen_ids[r], skip_special_tokens=True).split("\n")[0].strip()
                    outs.append([full, sum(lps), len(lps), min(lps) if lps else 0.0])
                continue
            dec = [x.split("\n")[0].strip() for x in tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)]
            outs += [dec[j * NS:(j + 1) * NS] for j in range(len(dec) // NS)] if NS else dec
        return outs
    if SEQ:
        done = {t: "" for t in rows}
        for j in range(max(len(r["inputs"]) for r in rows.values())):
            ts = [t for t in rows if j < len(rows[t]["inputs"])]
            call = lambda t: "assert " + g["call_text"](rows[t], rows[t]["inputs"][j]) + " == "
            got = run([FEWT + head(rows[t]) + done[t] + call(t) for t in ts], 16 if not NS else 4)
            for t, x in zip(ts, got):
                res[t][j] = x; done[t] += call(t) + (x if not NS else x[0]) + "\n"
    else:
        items = [(t, j, FEWT + head(rows[t]) + "assert " + g["call_text"](rows[t], a) + " == ")
                 for t in rows for j, a in enumerate(rows[t]["inputs"])]
        got = run([x[2] for x in items], 16 if not NS else 4)
        for (t, j, _), x in zip(items, got): res[t][j] = x
    out.write_text(json.dumps(res)); print(f"pred {M} -> {out.name} in {(time.time() - t0) / 60:.1f} min", flush=True)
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
