"""nb88_src.py = V87's notebook source (nb87_plain_src.py) + steps 7 and 8 (steps88.py). Every replacement must match exactly once. Usage: make_src88.py. Written with Claude."""
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H.parent / "v87nb/nb87_plain_src.py").read_text()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
sub("# Code Generation (version 87: Coder-7B + Qwen3-8B + Qwen3.5-9B)", "# Code Generation (version 88: Coder-7B + Qwen3-8B + Qwen3.5-9B)")
sub("| 6 | Qwen3-8B | four independent checks of the winner; replaced only if at least 3 agree on the same new outputs | final answer |", """| 6 | Qwen3-8B | four independent checks of the winner; replaced only if at least 3 agree on the same new outputs | answer of version 87 |
| 7 | Coder-7B, then all three | only for tasks whose programs disagree: Coder-7B continues a Python file after similar solved tasks; all three models name the right option after reading the solved cases of the train and dev tasks | 40 programs, 3 × 8 option probabilities |
| 8 | – | vote with weights learned from the train and dev tasks | final answer |""")
sub("Public leaderboard: **@@SCORE_EN@@**. Versions 45 to 86", "Public leaderboard: **@@SCORE_EN@@**. The notebook writes two files: `submission_v87.csv` (after step 6) and `submission.csv` (after step 8, version 88). Versions 45 to 86")
sub("the full generation takes about 7 hours on two GPUs", "the full generation takes about 8 hours on two GPUs")
sub("so their call arguments are read from the assertions; the expected values are used only to score dev.", "so their call arguments are read from the assertions. Their right results are used to score dev, and in steps 7 and 8 as solved examples and to learn the vote weights.")
sub("import ast\nimport csv\nimport gc\nimport json\nimport random\n", "import ast\nimport builtins\nimport csv\nimport gc\nimport json\nimport math\nimport random\n")
sub('''                    "qwen35_out.jsonl", "check_out.jsonl"]''', '''                    "qwen35_out.jsonl", "check_out.jsonl", "coder_train_out.jsonl", "qwen3_train_out.jsonl",
                    "qwen35_train_out.jsonl", "plain_out.jsonl", "picks_qwen35_out.jsonl", "picks_qwen3_out.jsonl",
                    "picks_coder_out.jsonl"]''')
sub("The in-context examples come from `train.jsonl` and `dev.jsonl`. |", "The in-context examples, the solved picks and the vote weights come from `train.jsonl` and `dev.jsonl`. |")
sub("## 9. Step 6: four checks of the winning program, then write the submission", "## 9. Step 6: four checks of the winning program (answers of version 87)")
a = s.index('pending = SUBMISSION_PATH.with_suffix(".csv.tmp")'); assert s.count("pending = SUBMISSION_PATH") == 1
s = s[:a] + '''
def write_submission(path, answers):
    pending = path.with_suffix(".csv.tmp")
    with pending.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(("task_id", "outputs"))
        for row in TEST:
            writer.writerow((row["task_id"], json.dumps(answers[row["task_id"]], ensure_ascii=True, allow_nan=False)))
    pending.replace(path)
    empty = sum(not answers[row["task_id"]] for row in TEST)
    print(f"Wrote {len(TEST)} rows to {path.name}; {empty} without outputs.")


write_submission(OUTPUT_DIR / "submission_v87.csv", {row["task_id"]: FINAL[row["task_id"]][1] for row in TEST})
''' + "\n" + (H / "steps88.py").read_text()
(H / "nb88_src.py").write_text(s); print("nb88_src.py", len(s), "characters,", s.count("\n# %%") + 1, "cells")
