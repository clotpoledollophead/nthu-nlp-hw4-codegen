"""E167 phase 1: SpecFix-style description repair (Jia et al., "Automated Repair of Ambiguous Problem Descriptions for
LLM-Based Code Generation", arXiv 2505.07270). For one E120 seed:
  detect   cluster the Seed + 7B pool by outputs on the task's calls (44f weights); ambiguous if the second cluster
           has weight >= 2. SE = entropy of the cluster weights.
  select   SpecFix keeps the largest cluster passing the description's examples (EC = 1). We have no examples; the
           Qwen2.5-Coder-7B base model's confident recalled outputs (pred160_c7b_lp.json, min token lp > -0.5) stand
           in. Without such a cluster: the 53c winner (votes + 2 per call matching pred153_c7b). Rejected: the largest
           other cluster.
  repair   Coder-7B-Instruct contrasts the selected and rejected programs (code + their results) and minimally
           rewrites the description to specify the selected behaviour (no code, no example calls).
Phase 2 (queue78.sh) regenerates both pools from the repaired descriptions (bench21.py --rewrites); the validation
(SE' < SE and EC' >= EC) and the vote are in e167score47.py.
Output: outputs-47/spec167_rw_s<seed>.json {task: new description}, spec167_info_s<seed>.json
Usage: spec167.py SEED [SEED ...]"""
# Generative AI usage: written with help from Claude (Anthropic).
import ast, collections, json, math, sys, time, random
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
sys.path.insert(0, "/home/S115065538/nthu-nlp-hw4-codegen/outputs-42")
from nbfuncs import g, ROOT

SEEDS = [int(s) for s in sys.argv[1:]]
O21 = ROOT / "outputs-21"; OUT = ROOT / "outputs-47"
HUB = "Qwen/Qwen2.5-Coder-7B-Instruct"
SPEC = next(s for s in g["MODEL_SPECS"] if s["tag"] == "coder-7b")
SEP = "Implement this Python function:"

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


CONF = {t: {j: lit(x[0]) for j, x in enumerate(v) if x[3] > -0.5 and lit(x[0]) is not None}
        for t, v in json.loads((OUT / "pred160_c7b_lp.json").read_text()).items()}
P153 = {t: [lit(x) for x in v] for t, v in json.loads((OUT / "pred153_c7b.json").read_text()).items()}


def rule_w(row, o):  # 44f rules (E138 degenerate filter + partial None)
    vals = [key(v) for v in o]
    if len(o) >= 2 and len(set(vals)) == 1: return 0.1
    if o and 0 < sum(v is None for v in o) < len(o): return 0.5
    return 1


def clusters(row, texts):
    codes, outs = g["run_candidates"](row, texts)
    cl, rep = collections.defaultdict(float), {}
    for c, o in zip(codes, outs):
        if not o: continue
        k = key(o); cl[k] += rule_w(row, o); rep.setdefault(k, (c, o))
    return cl, rep


def entropy(cl):
    t = sum(cl.values()); return -sum(w / t * math.log(w / t) for w in cl.values()) if t else 0.0


def ec(row, o):
    c = CONF.get(row["task_id"], {})
    return sum(j < len(o) and kb(o[j]) == k for j, k in c.items()) / len(c) if c else None


def results(row, o):
    return "\n".join(f"{g['call_text'](row, a)}  ->  {repr(v)[:100]}" for a, v in zip(row["inputs"], o))


def prompt(row, a, b):
    d, sig = row["prompt"].split(SEP)[0].strip(), row["prompt"].split(SEP)[-1].strip()
    return [{"role": "user", "content":
             "The following programming task description is ambiguous: different programs interpret it differently.\n\n"
             f"Description:\n{d}\n\nFunction signature:\n{sig}\n\n"
             f"Interpretation A (intended):\n```python\n{a[0].strip()}\n```\nIts results:\n{results(row, a[1])}\n\n"
             f"Interpretation B (not intended):\n```python\n{b[0].strip()}\n```\nIts results:\n{results(row, b[1])}\n\n"
             "Rewrite the description minimally so that it clearly specifies the behaviour of interpretation A and "
             "rules out interpretation B. Keep the same task and the same function signature, and state the exact "
             "output type or format if A and B differ in it. Do not mention the interpretations or programs, do not "
             "include code, and do not list the calls or their results. Reply with only the new description."}]


tok = AutoTokenizer.from_pretrained(HUB, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(HUB, dtype=torch.bfloat16).to("cuda").eval(); model.requires_grad_(False)


def generate(msgs, bs=8):
    ps = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True, **SPEC["template_kwargs"]) for m in msgs]
    out = []
    for i in range(0, len(ps), bs):
        enc = tok(ps[i:i + bs], padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        with torch.inference_mode():
            o = model.generate(**enc, do_sample=False, max_new_tokens=300, pad_token_id=tok.pad_token_id)
        out += tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
    return out


for seed in SEEDS:
    t0 = time.time()
    pool = [{json.loads(l)["task_id"]: json.loads(l) for l in open(O21 / f"raw-21_v21t-{f}-s{seed}.jsonl")} for f in ("sc", "c7")]
    jobs, info = [], {}
    for t, row in rows.items():
        if any(t not in p for p in pool): continue
        cl, rep = clusters(row, [x for p in pool for x in p[t]["greedy"] + p[t]["samples"]])
        if len(cl) < 2: continue
        order = sorted(cl, key=lambda k: -cl[k])
        if cl[order[1]] < 2: continue
        ok = [k for k in order if ec(row, rep[k][1]) == 1]
        if ok: sel, how = ok[0], "ec"
        else:
            p = P153.get(t, [])
            bon = lambda o: sum(x is not None and kb(v) == x for v, x in zip(o, p))
            sel, how = max(order, key=lambda k: cl[k] + 2 * bon(rep[k][1])), "53c"
        rej = next(k for k in order if k != sel)
        info[t] = {"se": entropy(cl), "how": how, "sel_w": cl[sel], "rej_w": cl[rej],
                   "ec": ec(row, rep[sel][1]), "n_clusters": len(cl)}
        jobs.append((t, prompt(row, rep[sel], rep[rej])))
    print(f"s{seed}: {len(jobs)} ambiguous tasks ({sum(v['how'] == 'ec' for v in info.values())} selected by EC) "
          f"in {time.time() - t0:.0f} s", flush=True)
    texts = generate([j[1] for j in jobs])
    rw = {}
    for (t, _), x in zip(jobs, texts):
        x = x.strip().strip("`").strip()
        if x.lower().startswith("description:"): x = x[len("description:"):].strip()
        if x and "def " not in x: rw[t] = x
    (OUT / f"spec167_rw_s{seed}.json").write_text(json.dumps(rw, indent=1))
    (OUT / f"spec167_info_s{seed}.json").write_text(json.dumps(info))
    print(f"s{seed}: {len(rw)} descriptions rewritten in {(time.time() - t0) / 60:.1f} min", flush=True)
