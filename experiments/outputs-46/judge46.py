"""E98: an encoder-decoder judge (CodeT5+ 770M) that reweights the vote groups of <=2B code models.

The judge reads  task description + candidate code + the candidate's outputs on the task's inputs  and is trained
to answer "yes" (passes all asserts) or "no". Seq2seq: the score is P("yes") at the first decoder step.

  build : collect unique candidates per task from saved <=2B runs (outputs-21/raw-21_*.jsonl, E96 eval files), run
          them on the task inputs (outputs = what the judge sees) and label them with the asserts.
  cv    : 5-fold cross-validation BY TASK over the 131 offline tasks (31 dev + 100 non-example train). The judge
          that scores a task never saw that task in training, so the scores behave like scores on test tasks.
  select: compare plain voting with judge-weighted rules on fixed candidate pools (greedy + 8 samples).
"""
# Generative AI usage: written with help from Claude (Anthropic).
import argparse, glob, json, math, os, random, re, sys, time
from collections import defaultdict
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
OUT = ROOT / "outputs-46"
ap = argparse.ArgumentParser()
ap.add_argument("stage", choices=["build", "cv", "select"])
ap.add_argument("--model", default="/workspace/hf_cache/models/codet5p-770m")
ap.add_argument("--tag", default="770m")
ap.add_argument("--folds", type=int, default=5)
ap.add_argument("--epochs", type=int, default=2)
ap.add_argument("--lr", type=float, default=5e-5)
ap.add_argument("--batch", type=int, default=16)
ap.add_argument("--max-len", type=int, default=512)
ap.add_argument("--per-task", type=int, default=40, help="max training candidates per task (balanced yes/no)")
ap.add_argument("--no-outputs", action="store_true", help="E100 ablation: the judge sees task + code only")
args = ap.parse_args()

os.environ.setdefault("HW4_DATA_DIR", str(ROOT / "data"))
os.environ.setdefault("HW4_OUTPUT_DIR", str(OUT))
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-3.ipynb").read_text())
src = lambda i: "".join(nb["cells"][i]["source"])
g = {}
exec(src(3), g); exec(src(9), g); exec(src(10), g); exec(src(12).split("\n\ndef report")[0], g)
clean_code, vote, canonical = g["clean_code"], g["vote"], g["canonical"]

SEED = 2026
SHOTS = random.Random(SEED).sample(g["train_rows"], 3)          # same 3 examples as every bench21 / E96 run
shot_ids = {s["task_id"] for s in SHOTS}
ROWS = {}
for r in g["dev_rows"] + [r for r in g["train_rows"] if r["task_id"] not in shot_ids]:
    inputs = g["assert_inputs"](r)
    if inputs:
        ROWS[r["task_id"]] = dict(r, inputs=inputs)
TASKS = sorted(ROWS)
DATA = OUT / "judge_data.jsonl"

# Pools that the selection stage evaluates (greedy + 8 samples each, as in the submission).
POOLS = {
    "vgrpo": [ROOT / "outputs-45/ttrl-vgrpo/eval-epoch0.jsonl"],
    "yi": [ROOT / "outputs-45/ttrl-yi/eval-epoch0.jsonl"],
    "vgrpo+yi": [ROOT / "outputs-45/ttrl-vgrpo/eval-epoch0.jsonl", ROOT / "outputs-45/ttrl-yi/eval-epoch0.jsonl"],
    "vgrpo-ttrl3": [ROOT / "outputs-45/ttrl-vgrpo/eval-epoch3.jsonl"],
}


def read_raw(path):
    out = {}
    for line in open(path):
        d = json.loads(line)
        # greedy first, then every other list of answers (samples, beams, ...)
        out[d["task_id"]] = list(d.get("greedy", [])) + [t for k, v in d.items() if k not in ("task_id", "greedy")
                                                         and isinstance(v, list) for t in v if isinstance(t, str)]
    return out


def small_raw_files():
    keep = []
    for p in sorted(glob.glob(str(ROOT / "outputs-21/raw-21_*.jsonl"))):
        name = Path(p).stem
        if re.search(r"(\d+(\.\d+)?)b", name) and not re.search(r"(?<![\d.])(7|8|9)b", name) \
                and "deepcoder" not in name:  # <=2B coders only; DeepCoder answers carry reasoning text
            keep.append(Path(p))
    return keep


def describe(row, code, outs):
    task = row["prompt"].split("Implement this Python function:")[0].strip()
    if args.no_outputs:
        return f"Task: {task}\nCode:\n{code.strip()}\nDoes the code solve the task?"
    lines = []
    for arg, val in zip(row["inputs"], outs if outs else [None] * len(row["inputs"])):
        shown = "error" if not outs else json.dumps(val, ensure_ascii=True)[:120]
        lines.append(f"{row['entry_point']}{arg} -> {shown}")
    return f"Task: {task}\nCode:\n{code.strip()}\nResults:\n" + "\n".join(lines) + "\nDoes the code solve the task?"


# ---------------------------------------------------------------------------------------------------------------
if args.stage == "build":
    files = small_raw_files() + [p for ps in POOLS.values() for p in ps] + \
        [ROOT / f"outputs-45/ttrl-{m}/eval-epoch{e}.jsonl" for m in ("vgrpo", "yi") for e in (1, 2)]
    files = list(dict.fromkeys(files))
    print(f"{len(files)} candidate files:", *[f.name if f.parent.name == "outputs-21" else f"{f.parent.name}/{f.name}"
                                              for f in files], sep="\n  ", flush=True)
    codes = defaultdict(dict)   # task -> code -> set of sources
    for f in files:
        for tid, texts in read_raw(f).items():
            if tid in ROWS:
                for t in texts:
                    c = clean_code(t, ROWS[tid])
                    if c:
                        codes[tid].setdefault(c, set()).add(f.stem)
    t0, n = time.time(), 0
    with open(DATA, "w") as fh:
        for tid in TASKS:
            row = ROWS[tid]
            cs = list(codes[tid])
            outs = list(g["sandbox_pool"].map(lambda c: g["collect_outputs"](row, c), cs))
            labels = list(g["sandbox_pool"].map(lambda c: g["passes_dev"](row, c), cs))
            for c, o, y in zip(cs, outs, labels):
                fh.write(json.dumps({"task_id": tid, "code": c, "outs": o, "label": int(y),
                                     "sources": sorted(codes[tid][c])}) + "\n")
                n += 1
    print(f"wrote {n} candidates for {len(TASKS)} tasks in {(time.time() - t0) / 60:.1f} min", flush=True)
    sys.exit()

data = [json.loads(l) for l in open(DATA)]
by_task = defaultdict(list)
for d in data:
    by_task[d["task_id"]].append(d)
SCORES = OUT / f"judge_scores_{args.tag}.json"

# ---------------------------------------------------------------------------------------------------------------
if args.stage == "cv":
    import torch
    from transformers import AutoTokenizer, T5ForConditionalGeneration

    # CodeT5+'s tokenizer_config.json crashes in transformers 5; build the same RoBERTa byte-level BPE directly
    # (checked: 32,100 tokens, pad 0 / bos 1 / eos 2 as in config.json, exact round-trip on code).
    from tokenizers import ByteLevelBPETokenizer
    from tokenizers.processors import RobertaProcessing
    from transformers import PreTrainedTokenizerFast
    bpe = ByteLevelBPETokenizer.from_file(f"{args.model}/vocab.json", f"{args.model}/merges.txt")
    bpe.post_processor = RobertaProcessing(("</s>", 2), ("<s>", 1))
    tok = PreTrainedTokenizerFast(tokenizer_object=bpe._tokenizer, bos_token="<s>", eos_token="</s>", unk_token="<unk>",
                                  pad_token="<pad>", mask_token="<mask>")
    YES, NO = tok.encode("yes", add_special_tokens=False)[0], tok.encode("no", add_special_tokens=False)[0]
    print(f"label tokens yes={YES} no={NO}", flush=True)
    order = TASKS[:]; random.Random(SEED).shuffle(order)
    fold_of = {t: i % args.folds for i, t in enumerate(order)}
    scores = {}

    def batches(items, bs):
        for i in range(0, len(items), bs):
            yield items[i:i + bs]

    def encode(items):
        enc = tok([describe(ROWS[d["task_id"]], d["code"], d["outs"]) for d in items], max_length=args.max_len,
                  truncation=True, padding=True, return_tensors="pt").to("cuda")
        return enc

    for fold in range(args.folds):
        torch.manual_seed(SEED + fold)
        model = T5ForConditionalGeneration.from_pretrained(args.model, dtype=torch.float32).to("cuda")
        n_params = sum(p.numel() for p in model.parameters())
        if fold == 0:
            print(f"judge {args.model}: {n_params:,} parameters (name < 2B), full fine-tuning", flush=True)
        # Balanced training set: per task at most per_task/2 positives and per_task/2 negatives.
        rng = random.Random(SEED + fold)
        model.gradient_checkpointing_enable()
        model.config.use_cache = False
        train = []
        for t in TASKS:
            if fold_of[t] == fold:
                continue
            pos = [d for d in by_task[t] if d["label"]]; neg = [d for d in by_task[t] if not d["label"]]
            rng.shuffle(pos); rng.shuffle(neg)
            k = args.per_task // 2
            train += pos[:k] + neg[:k]
        opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
        steps = args.epochs * math.ceil(len(train) / args.batch)
        sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 20) * max(0.0, 1 - s / steps))
        model.train()
        t0, step = time.time(), 0
        for ep in range(args.epochs):
            rng.shuffle(train)
            tot = 0.0
            for b in batches(train, args.batch):
                enc = encode(b)
                labels = torch.tensor([[YES if d["label"] else NO] for d in b], device="cuda")
                with torch.autocast("cuda", dtype=torch.bfloat16):
                    loss = model(**enc, labels=labels).loss
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                opt.step(); sched.step(); opt.zero_grad(set_to_none=True)
                tot += loss.item(); step += 1
            print(f"fold {fold} epoch {ep + 1}: {len(train)} examples, loss {tot / math.ceil(len(train) / args.batch):.4f}, "
                  f"{(time.time() - t0) / 60:.1f} min", flush=True)
        model.eval()
        held = [d for t in TASKS if fold_of[t] == fold for d in by_task[t]]
        with torch.no_grad():
            for b in batches(held, 32):
                enc = encode(b)
                start = torch.full((len(b), 1), model.config.decoder_start_token_id, device="cuda")
                with torch.autocast("cuda", dtype=torch.bfloat16):
                    logits = model(**enc, decoder_input_ids=start).logits[:, 0, [YES, NO]].float()
                p = torch.softmax(logits, -1)[:, 0].tolist()
                for d, s in zip(b, p):
                    scores.setdefault(d["task_id"], {})[d["code"]] = s
        # held-out ranking quality: AUC over this fold's candidates
        ys = [d["label"] for d in held]; ss = [scores[d["task_id"]][d["code"]] for d in held]
        pos = [s for s, y in zip(ss, ys) if y]; neg = [s for s, y in zip(ss, ys) if not y]
        auc = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / max(len(pos) * len(neg), 1)
        print(f"fold {fold}: held-out {len(held)} candidates, AUC {auc:.3f}", flush=True)
        del model, opt
        torch.cuda.empty_cache()
    SCORES.write_text(json.dumps(scores))
    print(f"saved {SCORES}", flush=True)
    sys.exit()

# ---------------------------------------------------------------------------------------------------------------
scores = json.loads(SCORES.read_text())
label = {(d["task_id"], d["code"]): d["label"] for d in data}
ys = [d["label"] for d in data]; ss = [scores[d["task_id"]][d["code"]] for d in data]
pos = sorted(s for s, y in zip(ss, ys) if y); neg = [s for s, y in zip(ss, ys) if not y]
import bisect
auc = sum(len(pos) - bisect.bisect_right(pos, n) + 0.5 * (bisect.bisect_right(pos, n) - bisect.bisect_left(pos, n))
              for n in neg) / max(len(pos) * len(neg), 1)
print(f"judge {args.tag}: {len(data)} candidates, {sum(ys)} correct, overall held-out AUC {auc:.3f}\n")


def pick(rule, lam, codes, outs):
    """Index of the chosen candidate. Groups = identical canonical outputs among candidates that ran."""
    groups = defaultdict(list)
    for i, o in enumerate(outs):
        if o:
            groups[json.dumps(canonical(o), sort_keys=True)].append(i)
    if not groups:
        return 0
    def p(i):
        return scores[TID][codes[i]]
    def val(members):
        n = len(members)
        mean = sum(p(i) for i in members) / n
        if rule == "vote":
            return n
        if rule == "soft":            # each vote weighted by the judge
            return sum(p(i) for i in members)
        if rule == "add":             # votes + lam * mean judge score
            return n + lam * mean
        if rule == "judge":           # judge only (mean over the group)
            return mean
        if rule == "low":             # judge decides only when the top group has < lam votes
            return n
    keyed = sorted(groups.values(), key=lambda m: (-val(m), m[0]))
    if rule == "low":
        top = keyed[0]
        if len(top) < lam:
            keyed = sorted(groups.values(), key=lambda m: (-sum(p(i) for i in m) / len(m), m[0]))
    best = keyed[0]
    return max(best, key=lambda i: p(i)) if rule != "vote" else best[0]


RULES = [("vote", 0), ("soft", 0), ("judge", 0)] + [("add", l) for l in (0.5, 1, 2, 4)] + [("low", l) for l in (3, 5)]
for pool, files in POOLS.items():
    raws = [read_raw(f) for f in files]
    res = {r: 0 for r in RULES}
    cover = 0
    for TID in TASKS:
        row = ROWS[TID]
        texts = [t for r in raws for t in r[TID][:1]] + [t for r in raws for t in r[TID][1:]]  # greedies first
        codes = [clean_code(t, row) for t in texts]
        outs = list(g["sandbox_pool"].map(lambda c: g["collect_outputs"](row, c) if c else [], codes))
        for c in codes:
            if c and c not in scores[TID]:
                raise SystemExit(f"missing judge score for a {pool} candidate of {TID}")
        cover += any(label.get((TID, c), 0) for c in codes)
        for r in RULES:
            res[r] += label.get((TID, codes[pick(r[0], r[1], codes, outs)]), 0)
    line = "  ".join(f"{r[0]}{'' if not r[1] else r[1]}={v}" for r, v in res.items())
    print(f"{pool:12s} (cover {cover}/131): {line}", flush=True)
