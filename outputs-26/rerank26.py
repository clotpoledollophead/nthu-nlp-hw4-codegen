"""E42: better choice among V21's candidates (Seed-Coder-8B + Coder-7B, 1 greedy + 8 samples each).

On the 131 benchmark tasks the execution vote picks a correct answer in 108, and 117 have at least one correct
candidate, so at most 9 tasks can be gained by choosing better. Two signals from the same two models (no new model):

  logp     <hub> <tag>  how likely the model finds each answer given the V21 prompt (mean token log-prob),
                        and a "reviewer" score: log-prob of the task description given the code.
  predict  <hub> <tag>  the model predicts the return value of each test call from the description alone;
                        candidates whose outputs match the prediction get extra votes (no expected values used).
  prep                  run every candidate in the sandbox once (outputs, and correctness for scoring only).
  score                 offline simulation of each rule; choose on train (100), confirm on dev (31).
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, ast, json, os, random, re, sys, time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
OUT = ROOT / "outputs-26"
ap = argparse.ArgumentParser()
ap.add_argument("mode", choices=["prep", "logp", "predict", "score"])
ap.add_argument("hub", nargs="?")
ap.add_argument("tag", nargs="?")
ap.add_argument("--batch", type=int, default=6)
ap.add_argument("--samples", type=int, default=4)
ap.add_argument("--limit", type=int, default=0)
args = ap.parse_args()

nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
os.environ["HW4_DATA_DIR"] = str(ROOT / "data"); os.environ["HW4_OUTPUT_DIR"] = str(OUT)
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)

SEED = 2026
SYSTEM_PROMPT = ("Return only concise Python source. Define the requested function with its exact name. "
                 "Include any required standard-library imports. Follow all rules and edge cases. "
                 "Do not include a docstring, test or explanation.")
SHOTS = random.Random(SEED).sample(g["train_rows"], 3)
shot_ids = {s["task_id"] for s in SHOTS}
ROWS = [dict(r, split="dev") for r in g["dev_rows"]] + \
       [dict(r, split="train") for r in g["train_rows"] if r["task_id"] not in shot_ids]
if args.limit:
    ROWS = ROWS[: args.limit]


def load(*paths):
    d = {}
    for p in paths:
        for r in map(json.loads, open(ROOT / p)):
            d[r["task_id"]] = r
    return d


SEEDC = load("outputs-21/raw-21_seed-coder-8b.jsonl")
C7 = load("outputs-3/raw-3_coder-7b_dev.jsonl", "outputs-7/raw-7_coder-7b_fit.jsonl", "outputs-7/raw-7_coder-7b_holdout.jsonl")


def cands(tid):
    # V21 order: Seed greedy, 7B greedy, Seed samples, 7B samples.
    s, c = SEEDC[tid], C7[tid]
    return s["greedy"] + c["greedy"] + s["samples"] + c["samples"]


def gen_messages(row):
    m = [{"role": "system", "content": SYSTEM_PROMPT}]
    for s in SHOTS:
        m += [{"role": "user", "content": s["prompt"]},
              {"role": "assistant", "content": "```python\n" + s["code"].expandtabs(4).strip() + "\n```"}]
    return m + [{"role": "user", "content": row["prompt"]}]


def description(row):
    return row["prompt"].split("\n\nImplement this Python function:")[0].strip()


def simple_asserts(row):
    # (call source, expected source) for asserts of the form  assert f(...) == literal
    res = []
    for t in row["test_list"]:
        try:
            node = ast.parse(t).body[0]
        except SyntaxError:
            continue
        if not isinstance(node, ast.Assert) or not isinstance(node.test, ast.Compare):
            continue
        c = node.test
        if len(c.ops) == 1 and isinstance(c.ops[0], ast.Eq) and isinstance(c.left, ast.Call) \
                and isinstance(c.left.func, ast.Name) and c.left.func.id == row["entry_point"]:
            try:
                ast.literal_eval(c.comparators[0])
            except Exception:
                continue
            res.append((ast.unparse(c.left), ast.unparse(c.comparators[0])))
    return res


PRED_SYSTEM = ("You predict the exact return value of a Python function from its task description. "
               "Reply with only the returned value as a Python literal.")


def pred_question(row, call):
    return f"{row['prompt'].rstrip()}\n\nWhat does `{call}` return?"


def pred_messages(row, call):
    m = [{"role": "system", "content": PRED_SYSTEM}]
    for s in SHOTS:
        for c, e in simple_asserts(s)[:2]:
            m += [{"role": "user", "content": pred_question(s, c)}, {"role": "assistant", "content": e}]
    return m + [{"role": "user", "content": pred_question(row, call)}]


def normalize(v):  # same as the sandbox runner's normalize
    if type(v) in (list, tuple):
        return [normalize(x) for x in v]
    if type(v) in (set, frozenset):
        return sorted((normalize(x) for x in v), key=lambda x: json.dumps(x, sort_keys=True))
    if type(v) is dict:
        return {k: normalize(x) for k, x in v.items()}
    return v


def parse_pred(text):
    t = text.strip()
    m = re.search(r"\x60{3}(?:python|py)?\s*\n?(.*?)\x60{3}", t, re.S)
    if m:
        t = m.group(1).strip()
    t = t.strip("`").strip()
    for cand in (t, t.splitlines()[0] if t else t):
        try:
            v = normalize(ast.literal_eval(cand))
            return json.dumps(g["canonical"](v), sort_keys=True)
        except Exception:
            pass
    return None


def load_model(hub):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(hub, padding_side="left")
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(hub, dtype=torch.bfloat16).to("cuda").eval()
    model.requires_grad_(False)
    return tok, model


if args.mode == "prep":
    ev = {}
    t0 = time.time()
    for r in ROWS:
        inputs = g["assert_inputs"](r)
        raws = cands(r["task_id"])
        if inputs:
            codes, outs = g["run_candidates"](dict(r, inputs=inputs), raws)
        else:
            codes, outs = [g["clean_code"](a, r) for a in raws], [[]] * len(raws)
        ok_by_code = {c: g["passes_dev"](r, c) for c in dict.fromkeys(codes)}
        ev[r["task_id"]] = {"split": r["split"], "inputs": inputs,
                            "out": [json.dumps(g["canonical"](o), sort_keys=True) if o else None for o in outs],
                            "per_input": [[json.dumps(g["canonical"](x), sort_keys=True) for x in o] if o else None
                                          for o in outs],
                            "ok": [ok_by_code[c] for c in codes]}
    (OUT / "ev26.json").write_text(json.dumps(ev))
    print(f"prep: {len(ev)} tasks, {time.time() - t0:.0f}s")

elif args.mode == "logp":
    import torch
    tok, model = load_model(args.hub)

    @torch.inference_mode()
    def score_pairs(pairs):
        # pairs: (prefix text, continuation text) -> (sum log-prob, n tokens) of the continuation
        res = []
        for i in range(0, len(pairs), args.batch):
            chunk = pairs[i:i + args.batch]
            seqs, ns = [], []
            for pre, cont in chunk:
                a = tok(pre, add_special_tokens=False).input_ids
                b = tok(cont, add_special_tokens=False).input_ids or [tok.eos_token_id]
                seqs.append(a + b); ns.append(len(b))
            L = max(map(len, seqs))
            ids = torch.full((len(seqs), L), tok.pad_token_id, dtype=torch.long)
            att = torch.zeros((len(seqs), L), dtype=torch.long)
            for j, s in enumerate(seqs):
                ids[j, L - len(s):] = torch.tensor(s); att[j, L - len(s):] = 1
            ids, att = ids.cuda(), att.cuda()
            k = max(ns) + 1
            logits = model(input_ids=ids, attention_mask=att, logits_to_keep=k).logits.float()
            lp = torch.log_softmax(logits, -1)
            for j, n in enumerate(ns):
                tgt = ids[j, L - n:]
                pred = lp[j, k - n - 1:k - 1]
                res.append((pred.gather(1, tgt[:, None]).sum().item(), n))
        return res

    out, t0 = {}, time.time()
    for r in ROWS:
        raws = cands(r["task_id"])
        uniq = list(dict.fromkeys(raws))
        pre = tok.apply_chat_template(gen_messages(r), tokenize=False, add_generation_prompt=True)
        fw = dict(zip(uniq, score_pairs([(pre, a) for a in uniq])))
        codes = [g["clean_code"](a, r) for a in raws]
        ucodes = list(dict.fromkeys(codes))
        rev_pairs = []
        for c in ucodes:
            m = [{"role": "user", "content": "```python\n" + c.strip() + "\n```\n\nWrite the one-sentence task "
                                             "description that this Python function solves."}]
            rev_pairs.append((tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True), description(r)))
        rv = dict(zip(ucodes, score_pairs(rev_pairs)))
        out[r["task_id"]] = {"fw": [fw[a] for a in raws], "rev": [rv[c] for c in codes]}
    (OUT / f"logp26_{args.tag}.json").write_text(json.dumps(out))
    print(f"logp {args.tag}: {len(out)} tasks, {(time.time() - t0) / 60:.1f} min", flush=True)

elif args.mode == "predict":
    import torch
    from transformers import GenerationConfig
    tok, model = load_model(args.hub)
    eos = model.generation_config.eos_token_id
    eos = list(eos) if isinstance(eos, (list, tuple)) else [eos]
    for t in ("<|im_end|>", "<|endoftext|>", "<|eot_id|>"):
        tid = tok.convert_tokens_to_ids(t)
        if isinstance(tid, int) and tid != tok.unk_token_id:
            eos.append(tid)
    eos = [e for e in dict.fromkeys(eos) if e is not None]
    model.generation_config = GenerationConfig(do_sample=False, max_new_tokens=160, pad_token_id=tok.pad_token_id,
                                               eos_token_id=eos)
    torch.manual_seed(SEED)
    jobs = []
    for r in ROWS:
        for i, a in enumerate(g["assert_inputs"](r) or []):
            jobs.append((r["task_id"], i, f"{r['entry_point']}{a[:-3] + ')' if a.endswith(', )') else a}", r))

    @torch.inference_mode()
    def gen(prompts, n=0):
        enc = tok(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to("cuda")
        extra = dict(do_sample=True, num_return_sequences=n, temperature=0.7, top_p=0.95, top_k=0) if n else {}
        o = model.generate(input_ids=enc.input_ids, attention_mask=enc.attention_mask, **extra)
        texts = tok.batch_decode(o[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
        k = n or 1
        return [texts[i * k:(i + 1) * k] for i in range(len(prompts))]

    out, t0 = defaultdict(dict), time.time()
    bs = args.batch
    with open(OUT / f"pred26_{args.tag}.jsonl", "w") as log:
        for i in range(0, len(jobs), bs):
            b = jobs[i:i + bs]
            prompts = [tok.apply_chat_template(pred_messages(r, call), tokenize=False, add_generation_prompt=True)
                       for _, _, call, r in b]
            gr = gen(prompts); sa = gen(prompts, args.samples) if args.samples else [[] for _ in b]
            for (tid, k, call, _), x, y in zip(b, gr, sa):
                texts = x + y
                rec = {"task_id": tid, "i": k, "call": call, "texts": texts, "parsed": [parse_pred(t) for t in texts]}
                log.write(json.dumps(rec) + "\n")
    print(f"predict {args.tag}: {len(jobs)} calls, {(time.time() - t0) / 60:.1f} min", flush=True)

else:  # score
    ev = json.loads((OUT / "ev26.json").read_text())
    LP = {t: json.loads((OUT / f"logp26_{t}.json").read_text()) for t in ("seed", "c7")
          if (OUT / f"logp26_{t}.json").exists()}
    PR = {}
    for t in ("seed", "c7"):
        p = OUT / f"pred26_{t}.jsonl"
        if p.exists():
            d = defaultdict(dict)
            for rec in map(json.loads, open(p)):
                d[rec["task_id"]][rec["i"]] = rec["parsed"]
            PR[t] = d
    print("logp:", list(LP), "| predictions:", list(PR))
    # prediction accuracy (greedy prediction == output of a correct candidate)
    for t, d in PR.items():
        hit = tot = parsed = 0
        for tid, e in ev.items():
            good = next((pi for pi, ok in zip(e["per_input"], e["ok"]) if ok and pi), None)
            for i, ps in d.get(tid, {}).items():
                tot += 1; parsed += ps[0] is not None
                hit += good is not None and ps[0] == good[i]
        print(f"pred {t}: greedy prediction equals a correct candidate's output {hit}/{tot} calls "
              f"(parsed {parsed}/{tot})")

    def feats(tid, e):
        # clusters of candidates with the same outputs on every input
        cl = defaultdict(list)
        for j, o in enumerate(e["out"]):
            if o is not None:
                cl[o].append(j)
        F = {}
        for key, mem in cl.items():
            f = {"n": len(mem), "first": mem[0], "ok": e["ok"][mem[0]]}
            for t, d in LP.items():
                fw = [d[tid]["fw"][j] for j in mem]; rv = [d[tid]["rev"][j] for j in mem]
                f[f"fw_{t}"] = sum(s / n for s, n in fw) / len(fw)
                f[f"rev_{t}"] = sum(s / n for s, n in rv) / len(rv)
                f[f"pw_{t}"] = sum(2.718281828 ** (s / n) for s, n in fw)  # probability-weighted vote
            pi = e["per_input"][mem[0]]
            for t, d in PR.items():
                preds = d.get(tid, {})
                f[f"pg_{t}"] = sum(ps[0] is not None and ps[0] == pi[i] for i, ps in preds.items())
                f[f"ps_{t}"] = sum(sum(p == pi[i] for p in ps) / len(ps) for i, ps in preds.items())
            F[key] = f
        return F

    FE = {tid: feats(tid, e) for tid, e in ev.items()}
    n_dev = sum(e["split"] == "dev" for e in ev.values())

    def evaluate(keyfn):
        sc = {"dev": 0, "train": 0, "correct": set()}
        for tid, e in ev.items():
            F = FE[tid]
            if not e["inputs"] or not F:
                ok = e["ok"][0]
            else:
                ok = max(F.values(), key=keyfn)["ok"]
            if ok:
                sc[e["split"]] += 1; sc["correct"].add(tid)
        return sc

    rules = {"vote (V21)": lambda f: (f["n"], -f["first"])}
    for t in LP:
        for x in ("fw", "rev"):
            rules[f"vote, ties by {x}_{t}"] = (lambda x, t: lambda f: (f["n"], f[f"{x}_{t}"]))(x, t)
            for lam in (1, 2, 4, 8, 16):
                rules[f"vote + {lam}*{x}_{t}"] = (lambda x, t, lam: lambda f: (f["n"] + lam * f[f"{x}_{t}"], -f["first"]))(x, t, lam)
        rules[f"prob-weighted vote {t}"] = (lambda t: lambda f: (f[f"pw_{t}"], -f["first"]))(t)
    if len(LP) == 2:
        for lam in (1, 2, 4, 8):
            rules[f"vote + {lam}*(fw_seed+fw_c7)/2"] = (lambda lam: lambda f: (f["n"] + lam * (f["fw_seed"] + f["fw_c7"]) / 2, -f["first"]))(lam)
    for t in PR:
        for x in ("pg", "ps"):
            rules[f"vote, ties by {x}_{t}"] = (lambda x, t: lambda f: (f["n"], f[f"{x}_{t}"], -f["first"]))(x, t)
            for mu in (0.5, 1, 2, 3, 5, 10):
                rules[f"vote + {mu}*{x}_{t}"] = (lambda x, t, mu: lambda f: (f["n"] + mu * f[f"{x}_{t}"], -f["first"]))(x, t, mu)
    if len(PR) == 2:
        for mu in (1, 2, 3, 5):
            rules[f"vote + {mu}*(ps_seed+ps_c7)"] = (lambda mu: lambda f: (f["n"] + mu * (f["ps_seed"] + f["ps_c7"]), -f["first"]))(mu)
    if "seed" in PR and "seed" in LP:
        for mu in (1, 2, 3):
            for lam in (2, 4, 8):
                rules[f"vote + {mu}*ps_seed + {lam}*fw_seed"] = (lambda mu, lam: lambda f: (f["n"] + mu * f["ps_seed"] + lam * f["fw_seed"], -f["first"]))(mu, lam)

    base = evaluate(rules["vote (V21)"])
    oracle = sum(any(e["ok"]) for e in ev.values())
    print(f"{len(ev)} tasks ({n_dev} dev); any correct candidate: {oracle}")
    print(f"{'rule':40s} {'train':>5s} {'dev':>4s} {'all':>4s}  vs V21")
    res = {}
    for name, fn in rules.items():
        sc = evaluate(fn)
        res[name] = {"train": sc["train"], "dev": sc["dev"], "gain": sorted(sc["correct"] - base["correct"]),
                     "loss": sorted(base["correct"] - sc["correct"])}
        print(f"{name:40s} {sc['train']:5d} {sc['dev']:4d} {sc['train'] + sc['dev']:4d}  "
              f"+{len(sc['correct'] - base['correct'])} -{len(base['correct'] - sc['correct'])}")
    (OUT / "score26.json").write_text(json.dumps(res, indent=1))
