"""E131 consensus step of FunCoder (Chen et al., NeurIPS 2024, arXiv 2405.20092), for V21's models (weights unchanged).

Input: a bench21.py raw file made with --system funcs (each answer = small helper functions with docstrings + the
requested function). For every candidate:
  1. run it on the task's inputs and record the arguments each helper receives (up to 6 distinct calls);
  2. ask the same model to re-implement each helper from its signature + docstring only (M samples, T=1.0);
  3. functional consensus: among the original helper and the M new ones, keep the one whose outputs on the recorded
     arguments agree with the most others (ties keep the original); append it to the candidate (a later definition
     replaces the earlier one at call time).
Output: a raw file in the same format (greedy + samples), ready for the usual voting / scoring.
Usage: python funcon47.py IN_RAW OUT_RAW MODEL [--m 4] [--batch 16] [--test]
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, ast, json, os, random, sys, time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out"); ap.add_argument("model")
ap.add_argument("--m", type=int, default=4); ap.add_argument("--batch", type=int, default=16)
ap.add_argument("--max-new", type=int, default=384); ap.add_argument("--test", action="store_true")
ap.add_argument("--seed", type=int, default=2026)
args = ap.parse_args()

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", "/tmp")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text()); src = lambda i: "".join(nb["cells"][i]["source"])
g = {}; exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)

rows = {}
for r in g["dev_rows"] + g["train_rows"]:
    i = g["assert_inputs"](r)
    if i: rows[r["task_id"]] = dict(r, inputs=i)
if args.test:
    for q in g["questions"]: rows[q["task_id"]] = q

TRACE_RUNNER = """
import ast, contextlib, json, sys
class Quiet:
    def write(self, t): return len(t)
    def flush(self): pass
def run(payload):
    source, entry, helpers, inputs = payload
    ns = {"__name__": "__submission__"}
    seen = {h: [] for h in helpers}
    emit = sys.stdout.write
    with contextlib.redirect_stdout(Quiet()), contextlib.redirect_stderr(Quiet()):
        exec(compile(source, "<submission>", "exec", dont_inherit=True), ns)
        def wrap(name, f):
            def w(*a):
                r = repr(a)
                if len(seen[name]) < 6 and r not in seen[name] and len(r) < 2000:
                    try:
                        if ast.literal_eval(r) == a: seen[name].append(r)
                    except Exception:
                        pass
                return f(*a)
            return w
        for h in helpers:
            if callable(ns.get(h)): ns[h] = wrap(h, ns[h])
        for arg in inputs:
            try: ns[entry](*ast.literal_eval(arg))
            except Exception: pass
    emit(json.dumps(seen))
run(json.loads(sys.argv[1]))
"""

EVAL_RUNNER = """
import ast, contextlib, json, sys
class Quiet:
    def write(self, t): return len(t)
    def flush(self): pass
def norm(v):
    if type(v) in (list, tuple): return [norm(x) for x in v]
    if type(v) in (set, frozenset): return sorted((norm(x) for x in v), key=lambda x: json.dumps(x, sort_keys=True))
    if type(v) is dict: return {k: norm(x) for k, x in v.items()}
    return v
def run(payload):
    base, impl, name, calls = payload
    ns = {"__name__": "__submission__"}
    out = []
    emit = sys.stdout.write
    with contextlib.redirect_stdout(Quiet()), contextlib.redirect_stderr(Quiet()):
        exec(compile(base, "<base>", "exec", dont_inherit=True), ns)
        exec(compile(impl, "<impl>", "exec", dont_inherit=True), ns)
        for c in calls:
            try: out.append(json.dumps(norm(ns[name](*ast.literal_eval(c))), sort_keys=True))
            except Exception as e: out.append("ERR")
    emit(json.dumps(out))
run(json.loads(sys.argv[1]))
"""


def sandbox(runner, payload):
    res = g["run_in_sandbox"](["-c", runner, json.dumps(payload, ensure_ascii=True)], deadline_s=4.0,
                              fuel=200_000_000, memory_bytes=256 * 1024 * 1024, output_bytes=512 * 1024)
    if res.exit_code != 0 or res.trapped or res.truncated:
        return None
    try:
        return json.loads(res.stdout)
    except ValueError:
        return None


def helpers_of(code, entry):
    """Top-level helper functions with a docstring: name -> (signature line, docstring, source)."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return {}
    lines = code.splitlines()
    out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name != entry:
            doc = ast.get_docstring(node)
            if doc:
                out[node.name] = (lines[node.lineno - 1].strip(), doc.strip(),
                                  "\n".join(lines[node.lineno - 1 - len(node.decorator_list): node.end_lineno]))
    return out


# ---- load candidates -------------------------------------------------------------------------------------------
raw = {json.loads(l)["task_id"]: json.loads(l) for l in open(args.inp)}
cands = {}  # tid -> list of code
for tid, d in raw.items():
    if tid in rows:
        cands[tid] = [g["clean_code"](t, rows[tid]) for t in d["greedy"] + d["samples"]]

# ---- 1. trace helper arguments --------------------------------------------------------------------------------
t0 = time.time()
jobs = []  # (tid, ci, name, sig, doc, src, calls)
from concurrent.futures import ThreadPoolExecutor
def trace(item):
    tid, ci, code = item
    hs = helpers_of(code, rows[tid]["entry_point"])
    if not hs: return []
    seen = sandbox(TRACE_RUNNER, [code, rows[tid]["entry_point"], list(hs), rows[tid]["inputs"]])
    if not seen: return []
    return [(tid, ci, n, hs[n][0], hs[n][1], hs[n][2], seen.get(n, [])) for n in hs if seen.get(n)]
items = [(tid, ci, c) for tid, cs in cands.items() for ci, c in enumerate(cs) if c]
with ThreadPoolExecutor(8) as ex:
    for r in ex.map(trace, items): jobs += r
n_cand_with = len({(j[0], j[1]) for j in jobs})
print(f"candidates {len(items)}, with traced helpers {n_cand_with}, helpers {len(jobs)} ({time.time()-t0:.0f}s)", flush=True)

# ---- 2. re-implement each helper from its signature + docstring -----------------------------------------------
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
tok = AutoTokenizer.from_pretrained(args.model, padding_side="left")
if tok.pad_token_id is None: tok.pad_token = tok.eos_token
model = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.bfloat16).to("cuda").eval()
SYS = ("Return only concise Python source. Define the requested function with its exact name. "
       "Include any required standard-library imports. Do not include tests or explanation.")
TQ = '"' * 3
prompts = {}
for j in jobs:
    key = (j[3], j[4])
    if key not in prompts:
        msg = [{"role": "system", "content": SYS},
               {"role": "user", "content": "Implement this Python function:\n" + j[3] + "\n    " + TQ + j[4] + TQ + "\n"}]
        prompts[key] = tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)
keys = list(prompts)
torch.manual_seed(args.seed)
gen = {}
with torch.inference_mode():
    for i in range(0, len(keys), args.batch):
        b = keys[i:i + args.batch]
        enc = tok([prompts[k] for k in b], padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        out = model.generate(**enc, do_sample=True, temperature=1.0, top_p=1.0, top_k=0, num_return_sequences=args.m,
                             max_new_tokens=args.max_new, pad_token_id=tok.pad_token_id)
        texts = tok.batch_decode(out[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
        for bi, k in enumerate(b):
            gen[k] = texts[bi * args.m:(bi + 1) * args.m]
print(f"helper prompts {len(keys)}, generated ({time.time()-t0:.0f}s)", flush=True)
del model; torch.cuda.empty_cache()


def extract(text, name):
    for snip in g["FENCED_CODE"].findall(text) or [text]:
        try:
            ast.parse(snip)
        except SyntaxError:
            continue
        if f"def {name}(" in snip:
            return snip.strip()
    return None


# ---- 3. functional consensus ----------------------------------------------------------------------------------
def consensus(j):
    tid, ci, name, sig, doc, hsrc, calls = j
    code = cands[tid][ci]
    impls = [hsrc] + [x for x in (extract(t, name) for t in gen[(sig, doc)]) if x]
    outs = [sandbox(EVAL_RUNNER, [code, im, name, calls]) for im in impls]
    vec = [json.dumps(o) if o and "ERR" not in o else None for o in outs]
    score = [sum(1 for b in vec if a is not None and b == a) for a in vec]
    best = max(range(len(impls)), key=lambda i: (score[i], i == 0))
    return (tid, ci, name, impls[best] if best else None, best != 0)
with ThreadPoolExecutor(8) as ex:
    picks = list(ex.map(consensus, jobs))
changed = sum(p[4] for p in picks)
new = {tid: list(cs) for tid, cs in cands.items()}
for tid, ci, name, impl, ch in picks:
    if ch: new[tid][ci] = new[tid][ci].rstrip() + "\n\n\n" + impl + "\n"
n_changed_cands = sum(1 for tid in new for a, b in zip(new[tid], cands[tid]) if a != b)
with open(args.out, "w") as fh:
    for tid, cs in new.items():
        wrap = ["```python\n" + c + "```" if c else "" for c in cs]
        fh.write(json.dumps({"task_id": tid, "greedy": wrap[:1], "samples": wrap[1:]}) + "\n")
print(f"E131 consensus: helpers {len(jobs)}, replaced {changed}, candidates changed {n_changed_cands}; "
      f"wrote {args.out} ({time.time()-t0:.0f}s)", flush=True)
