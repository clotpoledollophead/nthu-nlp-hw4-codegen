"""E169: Universal Self-Consistency (Chen et al., arXiv 2311.17311, Google DeepMind): the LLM itself picks the most
consistent / correct response among the candidates. For one E120 seed, every task whose Seed + 7B pool has >= 2
clusters: the representatives of the top 4 clusters by 53c score (44f weights + 2 per call matching pred153_c7b)
are shown to Seed-Coder-8B-Instruct with their results on the task's calls; it answers with a letter. We keep the
next-token probabilities of the letters.
Output: outputs-47/usc169_s<seed>.json {task: {cluster key: probability}}
Usage: usc169.py SEED [SEED ...]"""
# Generative AI usage: written with help from Claude (Anthropic).
import ast, collections, json, sys, time, random
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-42")
from nbfuncs import g, ROOT

SEEDS = [int(s) for s in sys.argv[1:]]
O21 = ROOT / "outputs-21"; OUT = ROOT / "outputs-47"; SEP = "Implement this Python function:"
HUB = "/workspace/hf_cache/models/Seed-Coder-8B-Instruct"
SPEC = next(s for s in g["MODEL_SPECS"] if s["tag"] == "seed-coder-8b")
LET = "ABCD"

shots = {s["task_id"] for s in random.Random(2026).sample(g["train_rows"], 3)}
rows = {}
for r in g["dev_rows"] + [r for r in g["train_rows"] if r["task_id"] not in shots]:
    i = g["assert_inputs"](r)
    if i: rows[r["task_id"]] = dict(r, inputs=i)
for l in open(ROOT / "data/test.jsonl"):
    r = json.loads(l); rows[r["task_id"]] = r


def key(v): return json.dumps(g["canonical"](v), sort_keys=True, default=repr)
def nb(v):
    if isinstance(v, bool): return int(v)
    if isinstance(v, (list, tuple)): return [nb(x) for x in v]
    if isinstance(v, dict): return {k: nb(x) for k, x in v.items()}
    return v
def kb(v):
    try: return key(nb(v))
    except Exception: return None
def lit(t):
    try: return kb(ast.literal_eval(t))
    except Exception: return None
P153 = {t: [lit(x) for x in v] for t, v in json.loads((OUT / "pred153_c7b.json").read_text()).items()}


def rule_w(o):
    if len(o) >= 2 and len({key(v) for v in o}) == 1: return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1


tok = AutoTokenizer.from_pretrained(HUB, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(HUB, dtype=torch.bfloat16).to("cuda").eval(); model.requires_grad_(False)
if tok.pad_token_id is None: tok.pad_token = tok.eos_token
LID = [tok.encode(c, add_special_tokens=False)[0] for c in LET]


def prompt(row, reps):
    d, sig = row["prompt"].split(SEP)[0].strip(), row["prompt"].split(SEP)[-1].strip()
    parts = [f"Task description:\n{d}\n\nFunction signature:\n{sig}\n\nCandidate programs and their results on the "
             f"calls the function will receive:"]
    for c, (code, o) in zip(LET, reps):
        res = "\n".join(f"{g['call_text'](row, a)}  ->  {repr(v)[:100]}" for a, v in zip(row["inputs"], o))
        parts.append(f"Program {c}:\n```python\n{code.strip()}\n```\nResults:\n{res}")
    parts.append("Which program implements the task description most faithfully and consistently? "
                 "Answer with only the letter.")
    return [{"role": "user", "content": "\n\n".join(parts)}]


@torch.inference_mode()
def letter_probs(msgs, n_opts, bs=2):
    ps = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True, **SPEC["template_kwargs"]) for m in msgs]
    out = []
    for i in range(0, len(ps), bs):
        enc = tok(ps[i:i + bs], padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        logits = model(**enc).logits[:, -1, :].float()
        for r, n in zip(logits, n_opts[i:i + bs]):
            out.append(torch.softmax(r[LID[:n]], -1).tolist())
    return out


for seed in SEEDS:
    t0 = time.time()
    pool = [{json.loads(l)["task_id"]: json.loads(l) for l in open(O21 / f"raw-21_v21t-{f}-s{seed}.jsonl")} for f in ("sc", "c7")]
    jobs = []
    for t, row in rows.items():
        if any(t not in p for p in pool): continue
        codes, outs = g["run_candidates"](row, [x for p in pool for x in p[t]["greedy"] + p[t]["samples"]])
        cl, rep = collections.defaultdict(float), {}
        for c, o in zip(codes, outs):
            if not o: continue
            k = key(o); cl[k] += rule_w(o); rep.setdefault(k, (c, o))
        if len(cl) < 2: continue
        p = P153.get(t, [])
        sc = {k: cl[k] + 2 * sum(x is not None and kb(v) == x for v, x in zip(rep[k][1], p)) for k in cl}
        top = sorted(cl, key=lambda k: -sc[k])[:4]
        jobs.append((t, top, prompt(row, [rep[k] for k in top])))
    probs = letter_probs([j[2] for j in jobs], [len(j[1]) for j in jobs])
    res = {t: dict(zip(top, pr)) for (t, top, _), pr in zip(jobs, probs)}
    (OUT / f"usc169_s{seed}.json").write_text(json.dumps(res))
    print(f"s{seed}: {len(res)} tasks in {(time.time() - t0) / 60:.1f} min", flush=True)
