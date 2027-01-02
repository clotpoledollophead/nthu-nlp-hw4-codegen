"""E162: self-debugging with recalled tests (Self-Debugging, Chen et al., ICLR 2024; Reflexion, Shinn et al., NeurIPS 2023;
LDB, Zhong et al., ACL 2024 - all repair code from unit-test feedback). We have no tests, but the Qwen2.5-Coder-7B base
model's confident predictions (pred160_c7b_lp.json, lowest token log-prob > MINLP; E160c: 76-100% correct) act as tests.
For one model and one E120 seed: cluster the Seed + 7B pool by outputs; if no cluster agrees with every confident
prediction of the task, the representatives of the 2 largest clusters that disagree are sent back to the model with
the failing asserts ("your function returns X, the tests expect Y"), ROUNDS times or until they agree.
Output: outputs-47/rep162_<file>_s<seed>.json {task: {code: {"rounds": [raw, ...], "final": code}}}
Usage: rep162.py <seed-coder-8b|coder-7b> SEED [SEED ...]"""
# Generative AI usage: written with help from Claude (Anthropic).
import ast, collections, json, sys, time, random
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-42")
from nbfuncs import g, ROOT

M, SEEDS = sys.argv[1], [int(s) for s in sys.argv[2:]]
ROUNDS, MINLP, TOPC = 2, -0.5, 2
O21 = ROOT / "outputs-21"; OUT = ROOT / "outputs-47"
HUB = {"seed-coder-8b": "/workspace/hf_cache/models/Seed-Coder-8B-Instruct", "coder-7b": "Qwen/Qwen2.5-Coder-7B-Instruct"}[M]
FILE = {"seed-coder-8b": "sc", "coder-7b": "c7"}[M]
SPEC = next(s for s in g["MODEL_SPECS"] if s["tag"] == M)
BATCH = 4 if M == "seed-coder-8b" else 8

shots = {s["task_id"] for s in random.Random(2026).sample(g["train_rows"], 3)}
rows = {}
for r in g["dev_rows"] + [r for r in g["train_rows"] if r["task_id"] not in shots]:
    i = g["assert_inputs"](r)
    if i: rows[r["task_id"]] = dict(r, inputs=i)
for l in open(ROOT / "data/test.jsonl"):
    r = json.loads(l); rows[r["task_id"]] = r


def key(v):
    return json.dumps(g["canonical"](v), sort_keys=True, default=repr)
def nb(v):
    if isinstance(v, bool): return int(v)
    if isinstance(v, (list, tuple)): return [nb(x) for x in v]
    if isinstance(v, dict): return {k: nb(x) for k, x in v.items()}
    return v
def kb(v):
    try: return key(nb(v))
    except Exception: return None


PRED = {}  # task -> {call index: (predicted text, key)} for confident predictions only
for t, v in json.loads((OUT / "pred160_c7b_lp.json").read_text()).items():
    d = {}
    for j, (txt, _s, _n, mn) in enumerate(v):
        if mn <= MINLP: continue
        try: d[j] = (txt, kb(ast.literal_eval(txt)))
        except Exception: pass
    PRED[t] = d


def fails(row, outs):
    """[(call text, got, expected text)] for the confident predictions this candidate's outputs disagree with."""
    p = PRED.get(row["task_id"], {})
    return [(g["call_text"](row, row["inputs"][j]), outs[j] if j < len(outs) else None, txt)
            for j, (txt, k) in p.items() if not (j < len(outs) and kb(outs[j]) == k)]


def message(fl):
    shown = "\n".join(f"assert {c} == {e}   # your function returns {repr(o)[:80]}" for c, o, e in fl)
    return ("Your function does not pass these tests:\n```python\n" + shown + "\n```\n"
            "Explain briefly why it gives a different result, then rewrite the function so it passes the tests and still "
            "does what the description asks. End with the complete corrected function in one Python code block.")


tok = AutoTokenizer.from_pretrained(HUB, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(HUB, dtype=torch.bfloat16).to("cuda").eval(); model.requires_grad_(False)
if tok.pad_token_id is None:
    tok.pad_token = tok.eos_token


def generate(msgs):
    prompts = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True, **SPEC["template_kwargs"]) for m in msgs]
    out = []
    for i in range(0, len(prompts), BATCH):
        enc = tok(prompts[i:i + BATCH], padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        with torch.inference_mode():
            o = model.generate(**enc, do_sample=False, max_new_tokens=768, pad_token_id=tok.pad_token_id)
        out += tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
    return out


for seed in SEEDS:
    t0 = time.time()
    pool = [{json.loads(l)["task_id"]: json.loads(l) for l in open(O21 / f"raw-21_v21t-{f}-s{seed}.jsonl")} for f in ("sc", "c7")]
    jobs = []  # [task, row, original code, messages so far, rounds]
    ntask = 0
    for t, row in rows.items():
        if not PRED.get(t) or any(t not in p for p in pool): continue
        codes, outs = g["run_candidates"](row, [x for p in pool for x in p[t]["greedy"] + p[t]["samples"]])
        cl, rep = collections.Counter(), {}
        for c, o in zip(codes, outs):
            if not o: continue
            k = key(o); cl[k] += 1; rep.setdefault(k, (c, o))
        if not cl or any(not fails(row, rep[k][1]) for k in cl): continue
        ntask += 1
        for k, _ in cl.most_common(TOPC):
            c, o = rep[k]
            msgs = g["chat_messages"](row, None) + [{"role": "assistant", "content": g["format_answer"](c)},
                                                   {"role": "user", "content": message(fails(row, o))}]
            jobs.append([t, row, c, msgs, []])
    print(f"{M} s{seed}: {ntask} tasks, {len(jobs)} codes to repair in {time.time() - t0:.0f} s", flush=True)
    res, live = {}, jobs
    for rnd in range(ROUNDS):
        texts = generate([j[3] for j in live]); nxt = []
        for j, text in zip(live, texts):
            t, row, c = j[0], j[1], j[2]; j[4].append(text)
            new = g["clean_code"](text, row)
            outs = g["collect_outputs"](row, new) if new.strip() else []
            fl = fails(row, outs) if outs else [("", None, "")]
            res.setdefault(t, {})[c] = {"rounds": j[4], "final": new if new.strip() else None, "ok": not fl}
            if fl and outs and rnd + 1 < ROUNDS:
                j[3] = j[3] + [{"role": "assistant", "content": text}, {"role": "user", "content": message(fl)}]; nxt.append(j)
        print(f"  round {rnd + 1}: {len(live)} sent, {sum(1 for j in live if res[j[0]][j[2]]['ok'])} now agree", flush=True)
        live = nxt
    (OUT / f"rep162_{FILE}_s{seed}.json").write_text(json.dumps(res))
    print(f"{M} s{seed}: wrote {len(res)} tasks in {(time.time() - t0) / 60:.1f} min", flush=True)
