"""Build NLP_HW4_NTHU_115065538-24.ipynb from version 23: same candidates and predictions, plus
(1) Seed-Coder-8B's answers count 1.5 votes (E68) and (2) execution-feedback repair for tasks where no answer runs (E66)."""
# Generative AI usage: written with help from Claude (Anthropic).
import json
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-23.ipynb").read_text())
cells = nb["cells"]


def sub(i, old, new, count=1):
    s = "".join(cells[i]["source"])
    assert s.count(old) == count, (i, old[:80], s.count(old))
    cells[i]["source"] = s.replace(old, new).splitlines(keepends=True)


# 0: title and description
sub(0, "# Code Generation (version 23: Coder-7B + Seed-Coder-8B, vote with output prediction)",
    "# Code Generation (version 24: Coder-7B + Seed-Coder-8B, weighted vote with output prediction and repair)")
s0 = "".join(cells[0]["source"])
i0 = s0.index("\n\n") + 2
cells[0]["source"] = (s0[:i0] + """Version 24 generates the same candidates as versions 21 and 23 (Qwen2.5-Coder-7B-Instruct + Seed-Coder-8B-Instruct, 1 greedy + 8 sampled answers each) and keeps version 23's output prediction. **Both models are inference-only**; nothing is trained and no other model is used. Two things are new:

1. **Weighted vote.** Seed-Coder-8B's answers count 1.5 votes and Coder-7B's count 1. On 131 labelled tasks (31 dev + 100 training tasks that are not few-shot examples), averaged over 300 random draws of the 8 samples per model, version 21's plain vote chose a correct answer in 102.8 tasks, version 23's rule in 105.1 and this rule in 105.8.
2. **Repair when nothing runs.** If none of a task's 18 answers runs on its inputs, each model sees its first answer, the real calls and the error message (for example `TypeError: 'int' object is not iterable`) and writes a corrected function (1 greedy + 8 sampled). The repaired answers are run and voted on in the same way. This only changes tasks whose answer would otherwise be empty, so it cannot lower the score.

""" + s0[i0:].split("**Output prediction (new in version 23).**", 1)[1].join(["**Output prediction (from version 23).**", ""])).splitlines(keepends=True)
sub(0, "submission-23.csv", "submission-24.csv")
sub(0, "On the 131 labeled tasks, this chose a correct answer in 111 tasks, against 108 for version 21's "
    "plain vote (any weight from 1 to 5 gave at least 109).",
    "Version 23's first estimate (111 vs 108 of 131) used Coder-7B candidates with only 2 samples on 80 tasks; "
    "with complete candidate sets the gain is 105.1 vs 102.8 (see item 1).")

sub(1, "# Generative AI usage: version 23 = version 21 plus output prediction in the vote.",
    "# Generative AI usage: version 24 = version 23 plus the weighted vote and execution-feedback repair; "
    "version 23 = version 21 plus output prediction in the vote.")
sub(3, 'SUBMISSION_PATH = OUTPUT_DIR / "submission-23.csv"', 'SUBMISSION_PATH = OUTPUT_DIR / "submission-24.csv"')
# Local smoke tests only: HW4_SMOKE_TASKS adds named test tasks (e.g. ones whose answers all fail) to the 4 smoke tasks.
sub(3, "    questions, dev_rows = questions[:4], dev_rows[:4]",
    "    smoke_extra = set(os.environ.get(\"HW4_SMOKE_TASKS\", \"\").split(\",\"))\n"
    "    questions, dev_rows = questions[:4] + [row for row in questions[4:] if row[\"task_id\"] in smoke_extra], dev_rows[:4]")
sub(5, "submission-23.csv is always written", "submission-24.csv is always written")
sub(5, "raw-23_<model>_<split>.jsonl", "raw-24_<model>_<split>.jsonl")
sub(5, 'f"raw-23_{spec[\'tag\']}_{split}.jsonl"', 'f"raw-24_{spec[\'tag\']}_{split}.jsonl"')

# 13: section text
sub(13, "## 6. Output prediction for tasks whose candidates disagree",
    "## 6. Output prediction, weighted vote and repair")
sub(13, "The winner is the output group with the highest `votes + PRED_WEIGHT × matches`,",
    "The winner is the output group with the highest `weighted votes + PRED_WEIGHT × matches` (Seed-Coder answers count `SEED_WEIGHT` = 1.5 votes),")
s13 = "".join(cells[13]["source"])
cells[13]["source"] = (s13.rstrip() + """

Tasks where none of the 18 answers runs on the inputs are repaired while each model is loaded for prediction: the model sees its first answer, the calls and the error message, and writes a corrected function (1 greedy + `REPAIR_SAMPLES` sampled). The repaired answers replace the failed ones only if at least one of them runs.
""").splitlines(keepends=True)

# 14: weighted vote + repair
sub(14, "PRED_WEIGHT = 2.0  # E42: weights 1-5 all gave 109-111/131 vs 108 for the plain vote; 2 was best",
    "PRED_WEIGHT = 2.0  # E42/E68: 2 x prediction matches\n"
    "SEED_WEIGHT = 1.5  # E68: Seed-Coder-8B's answers count 1.5 votes, Coder-7B's 1\n"
    "REPAIR_SAMPLES = 8  # E66: per model, sampled repairs (plus 1 greedy) for tasks where no answer runs")
sub(14, """# 1. Run every candidate once (reused when the submission is written).""",
    r'''ERROR_RUNNER = """
import ast, contextlib, json, sys
class Quiet:
    def write(self, text):
        return len(text)
    def flush(self):
        pass
source, entry, args = json.loads(sys.argv[1])
namespace = {"__name__": "__submission__"}
message = ""
with contextlib.redirect_stdout(Quiet()), contextlib.redirect_stderr(Quiet()):
    try:
        exec(compile(source, "<submission>", "exec", dont_inherit=True), namespace)
        for index, arg in enumerate(args):
            try:
                result = namespace[entry](*ast.literal_eval(arg))
            except Exception as error:
                message = f"call {index + 1} raised {type(error).__name__}: {error}"
                break
            try:
                json.dumps(result, allow_nan=False)
            except Exception:
                message = (f"call {index + 1} returned {type(result).__name__} {repr(result)[:80]}, which is not plain "
                           "data (use numbers, strings, lists, tuples, dicts, sets, bools or None)")
                break
    except Exception as error:
        message = f"defining the function raised {type(error).__name__}: {error}"
sys.stdout.write(json.dumps(message[:300]))
"""


def error_message(row, code):
    # Why an answer fails on the task's inputs (the first failing call), for the repair prompt.
    result = run_in_sandbox(["-c", ERROR_RUNNER, json.dumps([code, row["entry_point"], row["inputs"]])],
                            deadline_s=2.0, fuel=100_000_000, memory_bytes=256 * 1024 * 1024, output_bytes=65536)
    if result.exit_code != 0 or result.trapped:
        return "the call did not finish (time or memory limit)"
    try:
        return json.loads(result.stdout) or "the call returned a value that could not be read"
    except ValueError:
        return "the call returned a value that could not be read"


def repair_messages(row, code):
    calls = "\n".join(call_text(row, argument_tuple) for argument_tuple in row["inputs"])
    feedback = (f"Your function fails on the real calls. The tests call it like this:\n```python\n{calls}\n```\n"
                f"Error: {error_message(row, code)}\n"
                "Look at the argument types in these calls, which may differ from the description. "
                "Rewrite the function so it works for these calls and still does what the description asks. "
                "Return only the corrected Python source.")
    return chat_messages(row) + [{"role": "assistant", "content": format_answer(code)},
                                 {"role": "user", "content": feedback}]


@torch.inference_mode()
def repair_answers(model, tokenizer, spec, row, code):
    prompt = tokenizer.apply_chat_template(repair_messages(row, code), tokenize=False, add_generation_prompt=True,
                                           **spec["template_kwargs"])
    batch = tokenizer([prompt], add_special_tokens=False, return_tensors="pt").to(model.device)
    decode = lambda tokens: tokenizer.batch_decode(tokens[:, batch.input_ids.shape[1]:], skip_special_tokens=True)
    greedy = decode(model.generate(input_ids=batch.input_ids, attention_mask=batch.attention_mask))
    sampled = decode(model.generate(input_ids=batch.input_ids, attention_mask=batch.attention_mask, do_sample=True,
                                    num_return_sequences=REPAIR_SAMPLES, **spec["sampling"])) if REPAIR_SAMPLES else []
    return {"greedy": greedy, "samples": sampled}


def candidate_models(split, task_id, tags, source=None):
    # The model tag of every candidate, in the same order as candidates().
    source = source or {tag: raw[tag][split][task_id] for tag in tags}
    return ([tag for tag in tags for _ in source[tag]["greedy"]] +
            [tag for tag in tags for _ in source[tag]["samples"]])


# 1. Run every candidate once (reused when the submission is written).''')
sub(14, """# 3. Each model predicts every call (greedy + PRED_SAMPLES samples).
predictions = defaultdict(lambda: defaultdict(dict))  # (split, task_id) -> tag -> input index -> [output keys]""",
    """# Tasks where no answer runs on the inputs: repaired below while each model is loaded.
broken = [key for key, (row, codes, outputs) in executed.items() if not any(outputs)]
print(f"Tasks where no answer runs: {len(broken)} {[task_id for _, task_id in broken]}")
repairs = defaultdict(dict)  # (split, task_id) -> tag -> {"greedy": [...], "samples": [...]}
models_of = {key: candidate_models(key[0], key[1], ORDER) for key in executed}

# 3. Each model predicts every call (greedy + PRED_SAMPLES samples) and repairs the broken tasks.
predictions = defaultdict(lambda: defaultdict(dict))  # (split, task_id) -> tag -> input index -> [output keys]""")
sub(14, """    with (OUTPUT_DIR / f"predictions-23_{spec['tag']}.jsonl").open("w", encoding="utf-8") as log:""",
    """    for key in broken:
        row, codes, outputs = executed[key]
        first_code = next((code for code in codes if code), "")
        repairs[key][spec["tag"]] = repair_answers(model, tokenizer, spec, row, first_code)
    with (OUTPUT_DIR / f"predictions-24_{spec['tag']}.jsonl").open("w", encoding="utf-8") as log:""")
sub(14, """def prediction_vote(split, task_id, outputs):
    # Returns (winner index, its plain vote count). Without predictions this is exactly vote().
    groups, first = defaultdict(int), {}
    for index, values in enumerate(outputs):
        if values:
            key = output_key(values)
            groups[key] += 1
            first.setdefault(key, index)""",
    """# Repaired tasks: the repaired answers replace the failed ones if at least one of them runs.
repaired = 0
with (OUTPUT_DIR / "repairs-24.jsonl").open("w", encoding="utf-8") as log:
    for key in broken:
        source = {tag: repairs[key][tag] for tag in ORDER if tag in repairs[key]}
        tags = [tag for tag in ORDER if tag in source]
        raws = [a for tag in tags for a in source[tag]["greedy"]] + [a for tag in tags for a in source[tag]["samples"]]
        if not raws:
            continue
        row = executed[key][0]
        codes, outputs = run_candidates(row, raws)
        log.write(json.dumps({"split": key[0], "task_id": key[1], "raws": raws, "runs": [bool(v) for v in outputs]}) + "\\n")
        if any(outputs):
            executed[key] = (row, codes, outputs)
            models_of[key] = candidate_models(key[0], key[1], tags, source)
            repaired += 1
print(f"Repaired tasks with a runnable answer: {repaired}/{len(broken)}")


def prediction_vote(split, task_id, outputs, seed_weight=SEED_WEIGHT):
    # Returns (winner index, its plain vote count). Seed-Coder answers count seed_weight votes.
    # With seed_weight=1 this is version 23's rule; without predictions and weights it is exactly vote().
    models = models_of.get((split, task_id), [])
    groups, first, plain = defaultdict(float), {}, defaultdict(int)
    for index, values in enumerate(outputs):
        if values:
            key = output_key(values)
            weight = seed_weight if index < len(models) and models[index] == "seed-coder-8b" else 1.0
            groups[key] += weight
            plain[key] += 1
            first.setdefault(key, index)""")
sub(14, """    best = max(groups, key=score)
    return first[best], groups[best]""", """    best = max(groups, key=score)
    return first[best], plain[best]""")
sub(14, """    plain = with_prediction = 0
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
    report(f"combined vote with output prediction (version 23)", with_prediction / len(dev_rows))""",
    """    plain = with_prediction = weighted = 0
    for row in dev_rows:
        if ("dev", row["task_id"]) in executed:
            _, codes, outputs = executed[("dev", row["task_id"])]
            plain += passes_dev(row, codes[vote(outputs)[0]])
            with_prediction += passes_dev(row, codes[prediction_vote("dev", row["task_id"], outputs, 1.0)[0]])
            weighted += passes_dev(row, codes[prediction_vote("dev", row["task_id"], outputs)[0]])
        else:
            raws = candidates("dev", row["task_id"], ORDER) or [""]
            correct = passes_dev(row, clean_code(raws[0], row))
            plain += correct
            with_prediction += correct
            weighted += correct
    report(f"combined vote, order {ORDER} (version 21 plain vote)", plain / len(dev_rows))
    report(f"combined vote with output prediction (version 23)", with_prediction / len(dev_rows))
    report(f"weighted vote with output prediction and repair (version 24)", weighted / len(dev_rows))""")

# 15/16: submission
sub(15, "## 7. Write submission-23.csv", "## 7. Write submission-24.csv")
sub(16, 'candidates_path = OUTPUT_DIR / "candidates-23.jsonl"', 'candidates_path = OUTPUT_DIR / "candidates-24.jsonl"')
sub(16, "failed_tasks = changed_by_vote = changed_vs_v1 = changed_vs_v21 = 0",
    "failed_tasks = changed_by_vote = changed_vs_v1 = changed_vs_v21 = changed_vs_v23 = 0")
sub(16, """        winner, votes = prediction_vote("test", row["task_id"], outputs)
        changed_vs_v21 += int(outputs[winner] != outputs[vote(outputs)[0]])""",
    """        winner, votes = prediction_vote("test", row["task_id"], outputs)
        changed_vs_v21 += int(outputs[winner] != outputs[vote(outputs)[0]])
        changed_vs_v23 += int(outputs[winner] != outputs[prediction_vote("test", row["task_id"], outputs, 1.0)[0]])""")
sub(16, """        v1_raws = candidates("test", row["task_id"], ["coder-7b"])
        if v1_raws:""", """        v1_raws = candidates("test", row["task_id"], ["coder-7b"])
        if v1_raws and all(answer in raws for answer in v1_raws) and len(raws) == len(outputs):""")
sub(16, """print(f"Tasks where output prediction changed the answer (vs version 21's plain vote): {changed_vs_v21}/{len(questions)}")""",
    """print(f"Tasks where version 24's vote changed the answer vs version 21's plain vote: {changed_vs_v21}/{len(questions)}")
print(f"Tasks where the Seed-Coder weight changed the answer vs version 23's rule: {changed_vs_v23}/{len(questions)}")""")

for c in cells:
    if c["cell_type"] == "code":
        c["outputs"], c["execution_count"] = [], None
    if c.get("id", "").startswith("v23-"):
        c["id"] = c["id"].replace("v23-", "v24-")
text = json.dumps(nb, ensure_ascii=False, indent=1)
for bad in ("submission-23", "candidates-23", "predictions-23", "raw-23"):
    if bad in text:
        print("still mentions", bad)
(ROOT / "NLP_HW4_NTHU_115065538-24.ipynb").write_text(text + "\n")
print("wrote NLP_HW4_NTHU_115065538-24.ipynb")
