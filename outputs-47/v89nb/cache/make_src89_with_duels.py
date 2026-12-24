"""nb89_src.py = V87's notebook source (nb87_plain_src.py) + the steps of version 89, put together from their pieces (step_wording.py, steps89a.py, step_compare_*.txt, rules89.txt, step_reverse.txt, step_decide.txt).
Every replacement must match exactly once. Usage: make_src89.py. Written with Claude."""
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H.parent / "v87nb/nb87_plain_src.py").read_text(); R = lambda n: (H / n).read_text() if (H / n).exists() else ""
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
old = R("steps89a.py")
def cut(a, b): i = old.index(a); return old[i:old.index(b, i)].rstrip("\n") + "\n"
sub("# Code Generation (version 87: Coder-7B + Qwen3-8B + Qwen3.5-9B)", "# Code Generation (version 89: Coder-7B + Qwen3-8B + Qwen3.5-9B)")
sub("Three models write candidate programs, every candidate is executed in a sandbox, and the outputs vote.\n", """Three models write candidate programs, every candidate is executed in a sandbox, and the outputs vote (steps 1 to 6). Where the results of a task differ, Qwen3.5-9B then compares the winner with every other result, adds evidence from other sources, and reasons once more about the close cases (steps 7 to 13).
""")
sub("replaced only if at least 3 agree on the same new outputs | final answer |\n", """replaced only if at least 3 agree on the same new outputs | answer of version 87 |
| 7 | Qwen2.5-Coder-7B-Instruct | tells the short descriptions in the collection's own wording from the exact rewritten ones, by log-probabilities | 1 score |
| 8 | Qwen2.5-Coder-7B-Instruct | continues an ordinary Python file with eight solved tasks (for the short descriptions the other two models do so too, but only to propose results) | 40 programs |
| 9 | Qwen3.5-9B | names the reading rules that fit the difference between two results, then compares the answer of step 6 with every other result | 4 to 8 answers per pair |
| 10 | Qwen3.5-9B | reverse test for the exact descriptions: how likely is the given sentence after a typical program of each result? | 1 score per program |
| 11 | Qwen3.5-9B (thinking) | compares the two results once more if the other result still has a chance of 1 in 10 | 4 to 8 answers per pair |
| 12 | Qwen3.5-9B (without and with thinking) | if several rivals are left: compares them with each other | 8 answers per pair |
| 13 | – | adds the evidence as log-odds and rates the results; another result has to be at least 3 : 1 ahead to replace the answer, and for a short description every kind of evidence has to agree | final answer |
""")
sub("and no prompt, rule or algorithm is written for a single task or type of task. All three models", "and no prompt, rule or algorithm is written for a single task. The 44 reading rules of step 9 are general conventions; the model chooses the ones that fit. All three models")
sub("This version contains none of them. The report is at the end", "Versions 87 (steps 1 to 6 alone: 0.9300) and 89 contain none of them. The report is at the end")
sub("import ast\nimport csv\nimport gc\nimport json\nimport random\n", "import ast\nimport builtins\nimport csv\nimport gc\nimport itertools\nimport json\nimport math\nimport random\n")
sub("import time\nfrom collections import Counter\n", "import time\nimport warnings\nfrom collections import Counter\n")
sub("NOTEBOOK_START = time.time()\n", "NOTEBOOK_START = time.time()\nwarnings.filterwarnings(\"ignore\", category=SyntaxWarning)  # generated programs with unusual escape sequences\n")
sub('''                    "qwen35_out.jsonl", "check_out.jsonl"]''', '''                    "qwen35_out.jsonl", "check_out.jsonl", "plain_out.jsonl", "plain_qwen35_out.jsonl",
                    "plain_qwen3_out.jsonl", "choose_out.jsonl", "with_rules_out.jsonl",
                    "without_rules_out.jsonl", "reverse_out.jsonl", "think_out.jsonl", "wording_out.json",
                    "rival_choose_out.jsonl", "rival_think_out.jsonl"]''')
sub("## 9. Step 6: four checks of the winning program, then write the submission", "## 9. Step 6: four checks of the winning program (answers of version 87)")
sub("""        for start in range(0, len(rows), 64):
            chunk = rows[start:start + 64]
            prompts = [tokenizer.apply_chat_template""", """        size = max(64, 512 // rows[0]["n"])
        for start in range(0, len(rows), size):
            chunk = rows[start:start + size]
            prompts = [tokenizer.apply_chat_template""")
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
''' + "\n" + R("step_wording.py").rstrip("\n") + "\n"
c = R("step_compare_b.txt"); i = c.index("COMPARE_WORKER = r'''"); j = c.index("def rivals(row):"); worker, compare = c[i:j].rstrip("\n") + "\n", c[j:].rstrip("\n") + "\n"
s += "\n" + R("step_plain.txt").rstrip("\n") + "\n\n# %%\n" + worker + "\n\n" + cut("def as_floats(value):", "def task_options(row):") + "\n\n" + cut("def call_texts(row):", "def shown(value, limit=130):") + "\n\n" + cut("def file_header(row):", "# %% [markdown]\n**Missing imports.**")
s += "\n" + cut("# %% [markdown]\n**Missing imports.**", "PLAIN = run_quick(") + '''

def plain_codes(name, model, rows):
    """40 continuations per task, each cut where the file would go on with the next task."""
    records = run_compare(name, "plain", {row["task_id"]: plain_prompt(row) for row in rows}, model)
    return {row["task_id"]: [add_imports(re.split(r"\\n(?:# (?:Task|Function|Call):|\\x60{3})", text)[0].strip("\\n"))
                             for text in records[row["task_id"]]["texts"]] for row in rows}


PLAIN_CODES = plain_codes("plain", CODER_VLLM, TEST)
OWN_ROWS = [row for row in TEST if row["task_id"] in OWN_WORDING]
OTHER_PLAIN = {name: plain_codes(f"plain_{name}", model, OWN_ROWS) for name, model in (("qwen35", QWEN35), ("qwen3", QWEN3))}
'''
s += "\n" + R("step_compare_a.txt").rstrip("\n") + "\n" + R("rules89.txt").rstrip("\n") + "\n\n\n" + compare
for n in ("step_reverse.txt", "step_think.txt", "step_duels.txt", "step_decide.txt"):
    if R(n): s += "\n" + R(n).rstrip("\n") + "\n"
(H / "nb89_src.py").write_text(s); print("nb89_src.py", len(s), "characters,", s.count("\n# %%") + 1, "cells; lines over 120 characters in code:", sum(len(x) > 120 for c in s.split("\n# %%") if not c.startswith(" [markdown]") for x in c.splitlines()))
