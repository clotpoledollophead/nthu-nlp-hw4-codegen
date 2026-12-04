"""Build NLP_HW4_NTHU_115065538-23.ipynb from version 21: same candidates, plus output prediction in the vote (E42)."""
# Generative AI usage: written with help from Claude (Anthropic).
import json
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-21.ipynb").read_text())
cells = nb["cells"]


def sub(i, old, new, count=1):
    s = "".join(cells[i]["source"])
    assert s.count(old) == count, (i, old, s.count(old))
    cells[i]["source"] = s.replace(old, new).splitlines(keepends=True)


def md(text):
    return {"cell_type": "markdown", "id": "v23-prediction-md", "metadata": {}, "source": text.splitlines(keepends=True)}


def code(text):
    return {"cell_type": "code", "id": "v23-prediction-code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.splitlines(keepends=True)}


sub(0, "# Code Generation (version 21: Coder-7B + Seed-Coder-8B)",
    "# Code Generation (version 23: Coder-7B + Seed-Coder-8B, vote with output prediction)")
sub(0, "Version 21 keeps version 3's setup and Qwen2.5-Coder-7B-Instruct, and replaces the second voter, Qwen3.5-9B, with Seed-Coder-8B-Instruct. **Both models are inference-only**; nothing is trained.",
    "Version 23 generates the same candidates as version 21 (Qwen2.5-Coder-7B-Instruct + Seed-Coder-8B-Instruct, "
    "public leaderboard 0.8950) and changes only how the winner is chosen. **Both models are inference-only**; nothing is trained "
    "and no other model is used.\n\n"
    "**Output prediction (new in version 23).** When the candidates of a task disagree, both models are loaded again and asked "
    "to predict what the function returns for each test input, from the task description alone (1 greedy + 4 sampled "
    "predictions per input and model). Each output group's score is its number of votes plus 2 × the share of predictions "
    "that match its outputs, summed over inputs and models. The predictions never see the candidates' code or outputs, and no "
    "expected values are used. On the 131 labeled tasks, this chose a correct answer in 111 tasks, against 108 for version 21's "
    "plain vote (any weight from 1 to 5 gave at least 109).")
sub(0, "submission-21.csv", "submission-23.csv")
sub(1, "# Generative AI usage: version 21 (", "# Generative AI usage: version 23 = version 21 plus output prediction in the vote. Version 21 (")
sub(3, 'SUBMISSION_PATH = OUTPUT_DIR / "submission-21.csv"', 'SUBMISSION_PATH = OUTPUT_DIR / "submission-23.csv"')
sub(5, "submission-21.csv is always written", "submission-23.csv is always written")
sub(5, "raw-21_<model>_<split>.jsonl", "raw-23_<model>_<split>.jsonl")
sub(5, 'f"raw-21_{spec[\'tag\']}_{split}.jsonl"', 'f"raw-23_{spec[\'tag\']}_{split}.jsonl"')
sub(5, "HARD_STOP_HOURS = 11.3", "HARD_STOP_HOURS = 11.3\n# Output prediction stops after PRED_STOP_HOURS; tasks without predictions keep the plain vote.\nPRED_STOP_HOURS = 11.0")

# Local runs only: reuse saved candidates instead of generating them again (not set on Kaggle).
sub(7, """    model, tokenizer = load_model(spec)
    raw[spec["tag"]] = {
        "dev": generate_all(model, tokenizer, spec, dev_rows, "dev"),
        "test": generate_all(model, tokenizer, spec, questions, "test"),
    }
    del model
    unload()""", """    reuse = os.environ.get("HW4_REUSE_RAW")  # local runs only, e.g. "outputs-v21/raw-21_{tag}_{split}.jsonl"
    if reuse:
        raw[spec["tag"]] = {}
        for split, rows in (("dev", dev_rows), ("test", questions)):
            saved = [json.loads(line) for line in open(reuse.format(tag=spec["tag"], split=split), encoding="utf-8")]
            saved = {r["task_id"]: {"greedy": r["greedy"], "samples": r["samples"]} for r in saved}
            raw[spec["tag"]][split] = {row["task_id"]: saved[row["task_id"]] for row in rows}
        print(f"{spec['tag']}: reused saved candidates from {reuse}")
        continue
    model, tokenizer = load_model(spec)
    raw[spec["tag"]] = {
        "dev": generate_all(model, tokenizer, spec, dev_rows, "dev"),
        "test": generate_all(model, tokenizer, spec, questions, "test"),
    }
    del model
    unload()""")
sub(12, '(version 21)"', '(version 21 plain vote)"')

PRED_MD = """## 6. Output prediction for tasks whose candidates disagree

Every candidate is run once on its task's inputs (dev: the call arguments from the assertions; test: the given inputs). For tasks with more than one output group, each model is loaded again and predicts the return value of each call from the task description alone. The prompt has the same three few-shot tasks as generation, each with two of its own assertions as examples, so the expected answer format is clear. Predictions are parsed as Python literals and compared with the candidates' outputs in the same JSON form the grader uses.

The winner is the output group with the highest `votes + PRED_WEIGHT × matches`, where `matches` adds, over every input and both models, the share of that model's 5 predictions equal to the group's output. Ties go to the earlier candidate, as before. A task without predictions (for example, after PRED_STOP_HOURS) uses the plain vote."""

PRED_CODE = r'''PRED_SAMPLES = 4  # per call and model: 1 greedy + 4 sampled predictions
PRED_SAMPLING = {"temperature": 0.7, "top_p": 0.95, "top_k": 0}
PRED_MAX_NEW_TOKENS = 160
PRED_BATCH_SIZE = 8
PRED_WEIGHT = 2.0  # E42: weights 1-5 all gave 109-111/131 vs 108 for the plain vote; 2 was best
PRED_SYSTEM = ("You predict the exact return value of a Python function from its task description. "
               "Reply with only the returned value as a Python literal.")


def call_text(row, argument_tuple):
    # "([1, 2], 3)" -> "f([1, 2], 3)"; "(5,)" -> "f(5)"
    inner = argument_tuple.strip()[1:-1].rstrip()
    if inner.endswith(","):
        inner = inner[:-1]
    return f"{row['entry_point']}({inner})"


def example_asserts(row):
    # (call, expected value) for the few-shot tasks' assertions of the form  assert f(...) == literal
    pairs = []
    for test in row["test_list"]:
        try:
            node = ast.parse(test).body[0]
        except SyntaxError:
            continue
        if isinstance(node, ast.Assert) and isinstance(node.test, ast.Compare) and len(node.test.ops) == 1 \
                and isinstance(node.test.ops[0], ast.Eq) and isinstance(node.test.left, ast.Call) \
                and isinstance(node.test.left.func, ast.Name) and node.test.left.func.id == row["entry_point"]:
            try:
                ast.literal_eval(node.test.comparators[0])
            except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
                continue
            pairs.append((ast.unparse(node.test.left), ast.unparse(node.test.comparators[0])))
    return pairs


def prediction_messages(row, call):
    question = lambda r, c: f"{r['prompt'].rstrip()}\n\nWhat does `{c}` return?"
    messages = [{"role": "system", "content": PRED_SYSTEM}]
    for shot in SHOTS:
        for shot_call, expected in example_asserts(shot)[:2]:
            messages += [{"role": "user", "content": question(shot, shot_call)}, {"role": "assistant", "content": expected}]
    return messages + [{"role": "user", "content": question(row, call)}]


def json_form(value):
    # Same conversion as the answer runner: tuples -> lists, sets -> sorted lists.
    if type(value) in (list, tuple):
        return [json_form(item) for item in value]
    if type(value) in (set, frozenset):
        return sorted((json_form(item) for item in value), key=lambda item: json.dumps(item, sort_keys=True))
    if type(value) is dict:
        return {key: json_form(item) for key, item in value.items()}
    return value


def output_key(value):
    return json.dumps(canonical(value), sort_keys=True)


def parse_prediction(text):
    text = text.strip()
    fenced = re.search(r"\x60{3}(?:python|py)?\s*\n?(.*?)\x60{3}", text, flags=re.DOTALL)
    if fenced:
        text = fenced.group(1).strip()
    text = text.strip("`").strip()
    for candidate in (text, text.splitlines()[0] if text else text):
        try:
            return output_key(json_form(ast.literal_eval(candidate)))
        except Exception:  # not a literal (or an unhashable/odd value): no prediction for this text
            pass
    return None


@torch.inference_mode()
def predict_batch(model, tokenizer, spec, jobs, num_samples=0):
    prompts = [tokenizer.apply_chat_template(prediction_messages(job["row"], job["call"]), tokenize=False,
                                             add_generation_prompt=True, **spec["template_kwargs"]) for job in jobs]
    batch = tokenizer(prompts, padding=True, add_special_tokens=False, return_tensors="pt").to(model.device)
    kwargs = dict(do_sample=True, num_return_sequences=num_samples, **PRED_SAMPLING) if num_samples else {}
    tokens = model.generate(input_ids=batch.input_ids, attention_mask=batch.attention_mask,
                            max_new_tokens=PRED_MAX_NEW_TOKENS, **kwargs)
    texts = tokenizer.batch_decode(tokens[:, batch.input_ids.shape[1]:], skip_special_tokens=True)
    per_job = num_samples or 1
    return [texts[i * per_job : (i + 1) * per_job] for i in range(len(jobs))]


# 1. Run every candidate once (reused when the submission is written).
executed = {}  # (split, task_id) -> (row with inputs, codes, outputs)
for split, rows in (("dev", dev_rows), ("test", questions)):
    for row in tqdm(rows, desc=f"Running {split} candidates"):
        inputs = row["inputs"] if split == "test" else assert_inputs(row)
        raws = candidates(split, row["task_id"], ORDER) or [""]
        if not inputs:
            continue
        row = dict(row, inputs=inputs)
        codes, outputs = run_candidates(row, raws)
        executed[(split, row["task_id"])] = (row, codes, outputs)

# 2. Prediction jobs: every input of every task with more than one output group.
jobs = []
for (split, task_id), (row, codes, outputs) in executed.items():
    if len({output_key(values) for values in outputs if values}) > 1:
        jobs += [{"split": split, "task_id": task_id, "input": i, "row": row, "call": call_text(row, argument_tuple)}
                 for i, argument_tuple in enumerate(row["inputs"])]
print(f"Output prediction: {len({(j['split'], j['task_id']) for j in jobs})} tasks with disagreeing candidates, "
      f"{len(jobs)} calls per model")

# 3. Each model predicts every call (greedy + PRED_SAMPLES samples).
predictions = defaultdict(lambda: defaultdict(dict))  # (split, task_id) -> tag -> input index -> [output keys]
for spec in MODEL_SPECS:
    if (time.time() - NOTEBOOK_START) / 3600 >= PRED_STOP_HOURS:
        print(f"Skipping {spec['tag']} predictions: time limit reached.")
        continue
    torch.manual_seed(SEED)
    started = time.time()
    model, tokenizer = load_model(spec)
    with (OUTPUT_DIR / f"predictions-23_{spec['tag']}.jsonl").open("w", encoding="utf-8") as log:
        for start in tqdm(range(0, len(jobs), PRED_BATCH_SIZE), desc=f"{spec['tag']} predictions"):
            if (time.time() - NOTEBOOK_START) / 3600 >= PRED_STOP_HOURS:
                print(f"Prediction stopped after {PRED_STOP_HOURS} h; remaining tasks keep the plain vote.")
                break
            batch = jobs[start : start + PRED_BATCH_SIZE]
            greedy = predict_batch(model, tokenizer, spec, batch)
            sampled = predict_batch(model, tokenizer, spec, batch, PRED_SAMPLES) if PRED_SAMPLES else [[] for _ in batch]
            for job, g, s in zip(batch, greedy, sampled, strict=True):
                texts = g + s
                keys = [parse_prediction(text) for text in texts]
                predictions[(job["split"], job["task_id"])][spec["tag"]][job["input"]] = keys
                log.write(json.dumps({"split": job["split"], "task_id": job["task_id"], "call": job["call"],
                                      "texts": texts}, ensure_ascii=False) + "\n")
    del model, tokenizer
    unload()
    print(f"{spec['tag']} predictions finished in {(time.time() - started) / 60:.1f} min")


def prediction_vote(split, task_id, outputs):
    # Returns (winner index, its plain vote count). Without predictions this is exactly vote().
    groups, first = defaultdict(int), {}
    for index, values in enumerate(outputs):
        if values:
            key = output_key(values)
            groups[key] += 1
            first.setdefault(key, index)
    if not groups:
        return 0, 0
    predicted = predictions.get((split, task_id), {})

    def score(key):
        per_input = [output_key(value) for value in outputs[first[key]]]
        matches = sum(sum(p == per_input[i] for p in keys) / len(keys)
                      for by_input in predicted.values() for i, keys in by_input.items() if keys)
        return (groups[key] + PRED_WEIGHT * matches, -first[key])

    best = max(groups, key=score)
    return first[best], groups[best]


if dev_rows:
    plain = with_prediction = 0
    for row in dev_rows:
        if ("dev", row["task_id"]) in executed:
            _, codes, outputs = executed[("dev", row["task_id"])]
            plain += passes_dev(row, codes[vote(outputs)[0]])
            with_prediction += passes_dev(row, codes[prediction_vote("dev", row["task_id"], outputs)[0]])
        else:
            raws = candidates("dev", row["task_id"], ORDER) or [""]
            correct = passes_dev(row, clean_code(raws[0], row))
            plain += correct
            with_prediction += correct
    report(f"combined vote, order {ORDER} (version 21 plain vote)", plain / len(dev_rows))
    report(f"combined vote with output prediction (version 23)", with_prediction / len(dev_rows))
'''
cells[13:13] = [md(PRED_MD), code(PRED_CODE)]
# cells[15] / [16] are the old submission header and code
sub(15, "## 6. Write submission-21.csv", "## 7. Write submission-23.csv")
sub(16, 'OUTPUT_DIR / "candidates-21.jsonl"', 'OUTPUT_DIR / "candidates-23.jsonl"')
sub(16, "failed_tasks = changed_by_vote = changed_vs_v1 = 0", "failed_tasks = changed_by_vote = changed_vs_v1 = changed_vs_v21 = 0")
sub(16, """        codes, outputs = run_candidates(row, raws)
        winner, votes = vote(outputs)""", """        if ("test", row["task_id"]) in executed:
            _, codes, outputs = executed[("test", row["task_id"])]
        else:
            codes, outputs = run_candidates(row, raws)
        winner, votes = prediction_vote("test", row["task_id"], outputs)
        changed_vs_v21 += int(outputs[winner] != outputs[vote(outputs)[0]])""")
sub(16, """"ok": [bool(v) for v in outputs], "codes": codes}) + "\\n")""",
    """"ok": [bool(v) for v in outputs], "codes": codes,
                              "predicted": predictions.get(("test", row["task_id"]), {})}) + "\\n")""")
sub(16, """print(f"Total time""", """print(f"Tasks where output prediction changed the answer (vs version 21's plain vote): {changed_vs_v21}/{len(questions)}")
print(f"Total time""")

# defaultdict is needed by the new cell
sub(14, "PRED_SAMPLES = 4", "from collections import defaultdict\n\nPRED_SAMPLES = 4")

for c in cells:
    if c["cell_type"] == "code":
        c["outputs"], c["execution_count"] = [], None
text = json.dumps(nb, ensure_ascii=False, indent=1)
for bad in ("-21.csv", "raw-21_<", "candidates-21", "(version 21)\""):
    assert bad not in text, bad
(ROOT / "NLP_HW4_NTHU_115065538-23.ipynb").write_text(text + "\n")
print("wrote NLP_HW4_NTHU_115065538-23.ipynb with", len(cells), "cells")
