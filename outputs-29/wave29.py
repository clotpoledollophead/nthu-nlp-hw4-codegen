"""E61 (training in waves) and E62 (line-by-line examples) on Qwen2.5-Coder-1.5B-Instruct.

Data comes only from the 80 fit tasks of the type-balanced split (no external data; the 51 evaluation tasks are
never used):
  gen   - write the reference solution (the bench21/V21 prompt: system prompt + 3 few-shot examples) = E57 'uniform'
  aux   - four practice tasks built from the same 80 tasks by parsing and executing their reference solutions:
          predict  : reference code + one call from its asserts -> the return value (Python literal)
          describe : reference code -> the task description
          tests    : task description + signature -> its assert statements (MBPP's output conventions)
          repair   : a failing answer of the untrained 1.5B model (bench21 run) -> the reference solution
  line  - E62: every reference solution split into one example per line: the prompt + the earlier lines
          -> the next line (loss on that line only), so every line has equal weight
Schedules (each stage = LoRA r 16, alpha 32, all linear layers, lr 1e-4, merged into the weights before the next):
  aux1-gen3          aux 1 epoch, then gen 3 epochs
  waves              aux 1, gen 2, aux 1, gen 2
  mix3               aux + gen shuffled together, 3 epochs
  line3              line 3 epochs
Baseline 'gen only' = E57 uniform (reweight28even-uniform-q15).

  data                     -> outputs-29/wave_{gen,aux,line}.jsonl
  train --run R --stage K  -> /workspace/hf_cache/models/wave29/<R>-s<K>-q15-1.5b
  score                    -> outputs-29/wave29.log
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, ast, json, math, os, random, shutil, time
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen"); O21 = ROOT / "outputs-21"; O28 = ROOT / "outputs-28"
OUT = ROOT / "outputs-29"; SAVE = Path("/workspace/hf_cache/models/wave29")
BASE = "Qwen/Qwen2.5-Coder-1.5B-Instruct"; SEED = 2026
RUNS = {"aux1-gen3": [("aux", 1), ("gen", 3)], "waves": [("aux", 1), ("gen", 2), ("aux", 1), ("gen", 2)],
        "mix3": [("mix", 3)], "line3": [("line", 3)]}

ap = argparse.ArgumentParser()
ap.add_argument("cmd", choices=["data", "train", "score"])
ap.add_argument("--run", choices=list(RUNS)); ap.add_argument("--stage", type=int)
args = ap.parse_args()

os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data")); os.environ.setdefault("HW4_OUTPUT_DIR", str(OUT))
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
by_id = {r["task_id"]: r for r in g["dev_rows"] + g["train_rows"]}
split = json.loads((O28 / "split28_even.json").read_text())
FIT = split["fit"]; DEV = [r["task_id"] for r in g["dev_rows"]]; EVAL = DEV + split["holdout"]
assert not set(FIT) & set(EVAL)
code_of = lambda t: "\n".join(l.rstrip() for l in by_id[t]["code"].expandtabs(4).strip().splitlines())


def stage_dir(run, k):
    return SAVE / f"{run}-s{k}-q15-1.5b"


if args.cmd == "data":
    rng = random.Random(SEED)
    gen = [{"kind": "gen", "task_id": t, "code": code_of(t)} for t in FIT]
    aux, line = [], []
    base_raw = {x["task_id"]: x for x in map(json.loads, open(O21 / "raw-21_qwen2.5-coder-1.5b.jsonl"))}
    for t in FIT:
        r = by_id[t]; code = code_of(t); desc = r["prompt"].split("\n")[0].strip()
        calls = []
        for a in r["test_list"]:
            try:
                node = ast.parse(a).body[0]
                if isinstance(node, ast.Assert) and isinstance(node.test, ast.Compare) and \
                        isinstance(node.test.ops[0], ast.Eq):
                    calls.append((ast.unparse(node.test.left), ast.unparse(node.test.comparators[0])))
            except SyntaxError:
                pass
        for call, val in calls[:3]:
            aux.append({"kind": "chat", "user": f"Here is a Python function:\n```python\n{code}\n```\n"
                                                f"What does `{call}` return? Reply with the Python value only.",
                        "answer": val})
        aux.append({"kind": "chat", "user": f"Describe in one sentence what this function does:\n```python\n{code}\n```",
                    "answer": desc})
        aux.append({"kind": "chat", "user": r["prompt"].rstrip() + "\n\nWrite assert statements that test this "
                                                                    "function. Reply with a Python code block only.",
                    "answer": "```python\n" + "\n".join(r["test_list"]) + "\n```"})
        cands = base_raw[t]["greedy"] + base_raw[t]["samples"]
        bad = [g["clean_code"](a, r) for a in cands]
        bad = [c for c in dict.fromkeys(bad) if c and not g["passes_dev"](r, c)]
        if bad:
            aux.append({"kind": "chat", "user": r["prompt"].rstrip() + "\n\nThis attempt is wrong:\n```python\n" +
                        rng.choice(bad).strip() + "\n```\nWrite a correct solution. Reply with a Python code block only.",
                        "answer": "```python\n" + code + "\n```"})
        lines = code.split("\n")
        for i in range(len(lines)):
            line.append({"kind": "line", "task_id": t, "prefix": "\n".join(lines[:i]) + ("\n" if i else ""),
                         "line": lines[i] + ("\n```" if i == len(lines) - 1 else "\n"), "last": i == len(lines) - 1})
    for name, rows in (("gen", gen), ("aux", aux), ("line", line)):
        (OUT / f"wave_{name}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
    kinds = {}
    for x in aux:
        k = x["user"].split("\n")[0][:20]; kinds[k] = kinds.get(k, 0) + 1
    print(f"gen {len(gen)}, aux {len(aux)} (predict {sum('return?' in x['user'] for x in aux)}, describe "
          f"{sum(x['user'].startswith('Describe') for x in aux)}, tests {sum('assert statements' in x['user'] for x in aux)}, "
          f"repair {sum('attempt is wrong' in x['user'] for x in aux)}), line {len(line)}")

elif args.cmd == "train":
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from huggingface_hub import snapshot_download
    import peft
    kind, epochs = RUNS[args.run][args.stage - 1]
    start = Path(snapshot_download(BASE, local_files_only=True)) if args.stage == 1 else stage_dir(args.run, args.stage - 1)
    tok = AutoTokenizer.from_pretrained(start)
    model = AutoModelForCausalLM.from_pretrained(start, dtype=torch.bfloat16).to("cuda")
    torch.manual_seed(SEED + args.stage)
    net = peft.get_peft_model(model, peft.LoraConfig(r=16, lora_alpha=32, lora_dropout=0.0, target_modules=[
        "q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
    for p in net.parameters():
        if p.requires_grad:
            p.data = p.data.float()
    params = [p for p in net.parameters() if p.requires_grad]
    SYSTEM = ("Return only concise Python source. Define the requested function with its exact name. "
              "Include any required standard-library imports. Follow all rules and edge cases. "
              "Do not include a docstring, test or explanation.")
    SHOTS = random.Random(SEED).sample(g["train_rows"], 3)

    def bench_msgs(row):
        m = [{"role": "system", "content": SYSTEM}]
        for s in SHOTS:
            m += [{"role": "user", "content": s["prompt"]},
                  {"role": "assistant", "content": "```python\n" + s["code"].expandtabs(4).strip() + "\n```"}]
        return m + [{"role": "user", "content": row["prompt"]}]

    def encode(prompt_text, answer_text):
        p = tok(prompt_text, add_special_tokens=False).input_ids
        a = tok(answer_text, add_special_tokens=False).input_ids
        return (p + a)[:2048], ([-100] * len(p) + a)[:2048]

    def example(x):
        if x["kind"] == "chat":
            msgs = [{"role": "user", "content": x["user"]}]
        else:
            msgs = bench_msgs(by_id[x["task_id"]])
        prompt = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        if x["kind"] == "line":  # earlier lines are context; the loss is on the next line only
            full = tok.apply_chat_template(msgs + [{"role": "assistant", "content": "```python\n" + x["prefix"] +
                                                    x["line"]}], tokenize=False)
            ctx = prompt + "```python\n" + x["prefix"]
            assert full.startswith(ctx)
            ans = full[len(ctx):] if x["last"] else x["line"]
            return encode(ctx, ans)
        answer = x["answer"] if x["kind"] == "chat" else "```python\n" + x["code"] + "\n```"
        full = tok.apply_chat_template(msgs + [{"role": "assistant", "content": answer}], tokenize=False)
        assert full.startswith(prompt)
        return encode(prompt, full[len(prompt):])

    load = lambda n: [json.loads(l) for l in open(OUT / f"wave_{n}.jsonl")]
    data = load("gen") + load("aux") if kind == "mix" else load(kind)
    exs = [example(x) for x in data]
    BS, ACC = 4, 2
    steps = epochs * math.ceil(len(exs) / (BS * ACC))
    opt = torch.optim.AdamW(params, lr=1e-4, weight_decay=0.0)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / max(1, int(0.1 * steps))) *
                                              max(0.0, (steps - s) / steps))
    net.train(); model.gradient_checkpointing_enable(); model.enable_input_require_grads()
    t0, step = time.time(), 0
    for ep in range(epochs):
        order = list(range(len(exs))); random.Random(SEED + 10 * args.stage + ep).shuffle(order)
        tot, n = 0.0, 0
        for b in range(0, len(order), BS):
            batch = [exs[i] for i in order[b:b + BS]]
            width = max(len(i) for i, _ in batch)
            ids = torch.full((len(batch), width), tok.pad_token_id); lab = torch.full((len(batch), width), -100)
            att = torch.zeros((len(batch), width), dtype=torch.long)
            for k, (i, l) in enumerate(batch):
                ids[k, :len(i)] = torch.tensor(i); lab[k, :len(l)] = torch.tensor(l); att[k, :len(i)] = 1
            with torch.autocast("cuda", dtype=torch.bfloat16):
                loss = net(input_ids=ids.cuda(), attention_mask=att.cuda(), labels=lab.cuda()).loss
            (loss / ACC).backward(); tot += loss.item(); n += 1
            if n % ACC == 0 or b + BS >= len(order):
                torch.nn.utils.clip_grad_norm_(params, 1.0); opt.step(); sched.step(); opt.zero_grad(); step += 1
        print(f"{args.run} stage {args.stage} ({kind}) epoch {ep + 1}: mean loss {tot / n:.4f}", flush=True)
    model.gradient_checkpointing_disable(); net.eval()
    merged = net.merge_and_unload().to(torch.bfloat16)
    out = stage_dir(args.run, args.stage); out.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(out)
    for f in Path(start).iterdir():
        if f.is_file() and not f.name.endswith((".safetensors", ".bin")) and f.name != "config.json" \
                and not f.name.startswith("model.safetensors"):
            shutil.copy(f, out / f.name)
    print(f"{args.run} stage {args.stage} ({kind}, {len(exs)} examples x {epochs}): {step} steps in "
          f"{(time.time() - t0) / 60:.1f} min -> {out}", flush=True)

else:  # score
    from collections import Counter

    def vote(outs, inputs):
        if not inputs:
            return 0
        cnt = Counter(o for o in outs if o is not None)
        if not cnt:
            return 0
        first = {}
        for j, o in enumerate(outs):
            if o is not None:
                first.setdefault(o, j)
        return first[max(cnt, key=lambda o: (cnt[o], -first[o]))]

    tags = {"base": "qwen2.5-coder-1.5b", "gen only (E57 uniform)": "reweight28even-uniform-q15",
            **{r: f"wave29-{r}-q15" for r in RUNS}}
    lines = [f"E61/E62 waves and line-level training, Qwen2.5-Coder-1.5B, {len(EVAL)} unseen tasks",
             f"{'run':24s} {'greedy':>6s} {'vote':>4s} {'cover':>5s} {'dev':>4s} {'pass@1':>7s}"]
    for name, t in tags.items():
        p = O21 / f"raw-21_{t}.jsonl"
        if not p.exists():
            lines.append(f"{name:24s} (missing)"); continue
        raw = {x["task_id"]: x for x in map(json.loads, open(p))}
        c = Counter(); p1 = 0.0
        for tid in EVAL:
            r = by_id[tid]; inputs = g["assert_inputs"](r) or []
            texts = raw[tid]["greedy"] + raw[tid]["samples"]
            codes, outs = g["run_candidates"](dict(r, inputs=inputs), texts) if inputs else \
                ([g["clean_code"](a, r) for a in texts], [[]] * len(texts))
            ok = [g["passes_dev"](r, x) for x in codes]
            w = vote([json.dumps(g["canonical"](o), sort_keys=True) if o else None for o in outs], bool(inputs))
            c["greedy"] += ok[0]; c["vote"] += ok[w]; c["cover"] += any(ok); c["dev"] += ok[w] and tid in DEV
            p1 += sum(ok[1:]) / max(1, len(ok) - 1)
        lines.append(f"{name:24s} {c['greedy']:6d} {c['vote']:4d} {c['cover']:5d} {c['dev']:4d} {100 * p1 / len(EVAL):6.1f}%")
    print("\n".join(lines))
    (OUT / "wave29.log").write_text("\n".join(lines) + "\n")
