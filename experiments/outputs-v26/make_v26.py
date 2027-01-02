"""Build NLP_HW4_NTHU_115065538-26.ipynb from version 24: version 21's models, sampling and plain vote, with
(1) test-style descriptions for the three few-shot examples (E74) and (2) version 24's execution-feedback repair for
tasks where no answer runs. Output prediction and the Seed-Coder weight are dropped (they did not help on Kaggle)."""
# Generative AI usage: written with help from Claude (Anthropic).
import json
from pathlib import Path

ROOT = Path("/home/S115065538/nthu-nlp-hw4-codegen")
nb = json.loads((ROOT / "NLP_HW4_NTHU_115065538-24.ipynb").read_text())
cells = nb["cells"]
REWRITES = json.loads((ROOT / "outputs-31/rewrites31.json").read_text())


def sub(i, old, new, count=1):
    s = "".join(cells[i]["source"])
    assert s.count(old) == count, (i, old[:80], s.count(old))
    cells[i]["source"] = s.replace(old, new).splitlines(keepends=True)


# 0: title and description
s0 = "".join(cells[0]["source"])
keep = s0[s0.index("| Model | Answers per task |"):]
cells[0]["source"] = ("""# Code Generation (version 26: Coder-7B + Seed-Coder-8B, test-style few-shot examples, vote and repair)

Version 26 uses version 21's two models (Qwen2.5-Coder-7B-Instruct + Seed-Coder-8B-Instruct, 1 greedy + 8 sampled answers each) and version 21's plain execution vote. **Both models are inference-only**; nothing is trained and no other model is used. Two things differ from version 21:

1. **Test-style few-shot examples.** The test descriptions were rewritten to state the return type, format and special cases (34% use such wording vs 10-18% in dev/train). The three few-shot examples from `train.jsonl` keep their code and tests, but their descriptions are replaced by versions written in the test style. These three descriptions were written offline by Seed-Coder-8B-Instruct from the training task, its reference solution and its asserts (report E74); no test data was used. On 131 labelled tasks whose descriptions were rewritten in the same style, the plain vote chose a correct answer in 112.5 tasks with these examples vs 109.7 with the original ones.
2. **Repair when nothing runs (from version 24).** If none of a task's 18 answers runs on its inputs, each model sees its first answer, the real calls and the error message and writes a corrected function (1 greedy + 8 sampled). The repaired answers are run and voted on in the same way. This only changes tasks whose answer would otherwise be empty.

Version 23/24's output prediction and Seed-Coder vote weight are not used: they raised the offline score but lowered the public score.

""" + keep).splitlines(keepends=True)
sub(0, "submission-24.csv", "submission-26.csv")

sub(1, "# Generative AI usage: version 24 = version 23 plus the weighted vote and execution-feedback repair; ",
    "# Generative AI usage: version 26 = version 21 plus test-style few-shot descriptions and version 24's repair; "
    "version 24 = version 23 plus the weighted vote and execution-feedback repair; ")
sub(3, 'SUBMISSION_PATH = OUTPUT_DIR / "submission-24.csv"', 'SUBMISSION_PATH = OUTPUT_DIR / "submission-26.csv"')

# 5: rewritten shot descriptions, output names
sub(5, "so submission-24.csv is always written.", "so submission-26.csv is always written.")
sub(5, "raw-24_", "raw-26_", 2)
shot_ids = ["MBPP/623", "MBPP/728", "MBPP/757"]
table = "".join(f"    {t!r}: (\n        {REWRITES[t]!r}),\n" for t in shot_ids)
sub(5, 'SHOTS = random.Random(SEED).sample(train_rows, 3)\n',
    'SHOTS = random.Random(SEED).sample(train_rows, 3)\n'
    "# Version 26 (report E74): the test descriptions state the return type, format and special cases, the training\n"
    "# descriptions usually do not. The few-shot examples keep their code, but their descriptions are replaced by\n"
    "# test-style ones. Seed-Coder-8B-Instruct wrote them offline from the training task, its reference solution and\n"
    "# asserts (Generative AI usage: the rewriting step was designed with help from Claude).\n"
    "SHOT_DESCRIPTIONS = {\n" + table + "}\n"
    'PROMPT_SEPARATOR = "\\n\\nImplement this Python function:"\n'
    "SHOTS = [dict(shot, prompt=SHOT_DESCRIPTIONS[shot[\"task_id\"]] + PROMPT_SEPARATOR\n"
    "              + shot[\"prompt\"].split(PROMPT_SEPARATOR, 1)[1]) if shot[\"task_id\"] in SHOT_DESCRIPTIONS else shot\n"
    "         for shot in SHOTS]\n")

# 14: no output prediction, plain vote; repair kept
sub(14, "PRED_WEIGHT = 2.0  # E42/E68: 2 x prediction matches",
    "PRED_WEIGHT = 0.0  # version 26: no output prediction (versions 23/24 lost on the public leaderboard)")
sub(14, "SEED_WEIGHT = 1.5  # E68: Seed-Coder-8B's answers count 1.5 votes, Coder-7B's 1",
    "SEED_WEIGHT = 1.0  # version 26: plain vote (the 1.5 weight tied on Kaggle and did not help on test-style tasks)")
sub(14, """print(f"Output prediction: {len({(j['split'], j['task_id']) for j in jobs})} tasks with disagreeing candidates, "
      f"{len(jobs)} calls per model")
""", """print(f"Tasks with disagreeing candidates: {len({(j['split'], j['task_id']) for j in jobs})}")
jobs = []  # version 26: output prediction is off, so the vote is version 21's plain vote
""")
sub(14, """for spec in MODEL_SPECS:
    if (time.time() - NOTEBOOK_START) / 3600 >= PRED_STOP_HOURS:""",
    """for spec in MODEL_SPECS:
    if not broken and not jobs:
        break  # nothing to repair: no model needs to be loaded again
    if (time.time() - NOTEBOOK_START) / 3600 >= PRED_STOP_HOURS:""")
sub(14, "predictions-24_", "predictions-26_")
sub(14, "repairs-24.jsonl", "repairs-26.jsonl")
sub(14, """    report(f"combined vote with output prediction (version 23)", with_prediction / len(dev_rows))
    report(f"weighted vote with output prediction and repair (version 24)", weighted / len(dev_rows))""",
    """    report(f"plain vote with repair (version 26)", weighted / len(dev_rows))""")

# 15/16: submission
sub(15, "submission-24.csv", "submission-26.csv")
sub(16, "candidates-24.jsonl", "candidates-26.jsonl")
sub(16, """print(f"Tasks where version 24's vote changed the answer vs version 21's plain vote: {changed_vs_v21}/{len(questions)}")
print(f"Tasks where the Seed-Coder weight changed the answer vs version 23's rule: {changed_vs_v23}/{len(questions)}")
""", """print(f"Tasks where the vote differs from version 21's plain vote rule (expected 0): {changed_vs_v21}/{len(questions)}")
""")

out = ROOT / "NLP_HW4_NTHU_115065538-26.ipynb"
with out.open("w") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
    f.write("\n")
print("wrote", out)
