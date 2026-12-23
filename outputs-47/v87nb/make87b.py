"""nb87_base_src.py -> nb87_src.py: adds V87's general step, the second look. Tasks whose programs disagree are answered again by both Qwen models, now with the most similar solved tasks of the
homework's own data in the prompt (E216). The same prompt text for every task, nothing written for a single one. The weights come from the labelled tasks (decide87.py). Every replacement must match
exactly once. Usage: make87b.py KIND PLAIN NEW35 NEW3 [N], KIND = E (examples), S (short guide) or ES (both). Written with Claude."""
import re, sys
from pathlib import Path
KIND, PLAIN, NEW35, NEW3 = sys.argv[1], *map(int, sys.argv[2:5]); N = int(sys.argv[5]) if len(sys.argv) > 5 else 4
H = Path(__file__).resolve().parent; s = (H / "nb87_base_src.py").read_text(); sys.path.insert(0, str(H.parent / "e216"))
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
rep('"qwen35_out.jsonl", "search_out.jsonl", "check_out.jsonl"]', '"qwen35_out.jsonl", "second3_out.jsonl", "second35_out.jsonl", "search_out.jsonl", "check_out.jsonl"]')
STEP = '''# %% [markdown]
## 9. Step 6: a second look at the tasks where the programs disagree

A task is disputed if the programs of steps 1 to 4 gave at least two different answers (an answer that only one 7B program gave does not count). Most descriptions are a single short sentence, so the usual reason is that the programs understood it differently.

Both Qwen models solve the disputed tasks again. The new prompt @@WHAT@@. It is built the same way for every task: no text is written for a single one, and the test descriptions stay as they are. The new programs then vote together with the earlier ones.

# %%
@@CODE@@

def as_floats(value):
    """1 and 1.0 are the same answer."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value) if abs(value) < 1e300 else str(value)
    if isinstance(value, list):
        return [as_floats(item) for item in value]
    return {key: as_floats(item) for key, item in value.items()} if isinstance(value, dict) else value


def group_weights(row):
    """Weight of every different answer from steps 1 to 4: a 7B program counts 1, a reasoning program 10."""
    tid, groups = row["task_id"], Counter()
    for codes, weight in ((CODER_CODES[tid], 1), (QWEN3_CODES[tid], 10), (QWEN3_FIRST[tid], 10), (QWEN35_CODES[tid], 10)):
        for outputs in run_codes(row, codes):
            if outputs and not all_none(outputs):
                groups[output_key(as_floats(outputs))] += weight
    return groups


DISPUTED = [row for row in TASKS if row["inputs"] and sum(weight >= 2 for weight in group_weights(row).values()) >= 2]
print(f"Disputed tasks: dev {sum(row['task_id'] in DEV_IDS for row in DISPUTED)}/{len(DEV)}, "
      f"test {sum(row['task_id'] not in DEV_IDS for row in DISPUTED)}/{len(TEST)}")
SECOND = {name: run_qwen(name, model, [(row["task_id"], chat_second(row), @@N@@) for row in DISPUTED], extra_context=2048)
          for name, model in (("second3", QWEN3), ("second35", QWEN35))}
W_CODER, W_FIRST, W_SECOND3, W_SECOND35 = 1, @@PLAIN@@, @@NEW3@@, @@NEW35@@
second_changed = []
for row in DISPUTED:
    tid = row["task_id"]
    parts = [(CODER_CODES[tid], W_CODER), (QWEN3_CODES[tid], W_FIRST)]
    parts += [([clean_code(text, row) for text in SECOND[name][tid]["texts"]], weight)
              for name, weight in (("second3", W_SECOND3), ("second35", W_SECOND35))]
    codes = [code for part, _ in parts for code in part]
    weights = [weight for part, weight in parts for _ in part]
    outputs = run_codes(row, codes)
    winner = vote(outputs, weights)
    if winner is not None and output_key(outputs[winner]) != output_key(VOTED[tid][1]):
        VOTED[tid] = (codes[winner], outputs[winner])
        second_changed.append(tid)
print(f"The second look changed {len(second_changed)} answers {' '.join(second_changed)}".rstrip())
if DEV:
    print(f"dev after the second look: {sum(passes_dev(row, VOTED[row['task_id']][0]) for row in DEV)}/{len(DEV)}")

'''
EXAMPLES = '''def solved_calls(row, most=2):
    """Up to two calls of a solved train or dev task with their results, read from its assertions."""
    lines = []
    for test in row["test_list"]:
        try:
            check = ast.parse(test).body[0].test
        except (SyntaxError, IndexError):
            continue
        if isinstance(check, ast.Compare) and len(check.ops) == 1 and isinstance(check.ops[0], (ast.Eq, ast.Is)):
            call, value = check.left, ast.unparse(check.comparators[0])
        elif isinstance(check, ast.UnaryOp) and isinstance(check.op, ast.Not):
            call, value = check.operand, "False"
        else:
            call, value = check, "True"
        if isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == row["entry_point"]:
            lines.append(shorten(f"{ast.unparse(call)} -> {value}", 260))
    return lines[:most]


def solved_examples(row, k=5):
    """The k most similar solved tasks (word overlap, as in step 1): description, calls and results, no code."""
    lines = []
    for example in similar_examples(row, 40):
        calls = solved_calls(example)
        if calls:
            text = " ".join(example["prompt"].split("\\n\\nImplement")[0].split())
            text = re.sub(r"\\s*https?://\\S+|\\s*geeksforgeeks\\S+", "", text)
            lines.append(f"{len(lines) + 1}. {text}\\n   " + "\\n   ".join(calls))
        if len(lines) == k:
            break
    return ("Similar tasks from the same collection, with the results of some calls. They show its conventions: "
            "what is returned, in which form and in which order.\\n" + "\\n".join(lines))


'''
from common216 import SHORT
GUIDE = 'READING_GUIDE = """' + SHORT + '"""\n\n\n'; assert '"""' not in SHORT and "\\" not in SHORT
parts = ["with_calls(row)"] + (["solved_examples(row)"] if "E" in KIND else []) + (["READING_GUIDE"] if "S" in KIND else [])
CODE = (GUIDE if "S" in KIND else "") + (EXAMPLES if "E" in KIND else "") + f'''def chat_second(row):
    """The task, {"the solved examples" if KIND == "E" else "the reading guide" if KIND == "S" else "the solved examples, the reading guide"} and the same final instruction as in steps 2 and 4."""
    parts = [{", ".join(parts)}, QWEN3_TASK.format(entry=row["entry_point"])]
    return [{{"role": "user", "content": "\\n\\n".join(parts)}}]

'''
WHAT = {"E": "also shows the five most similar solved tasks of the course's train and dev files, each with two of its calls and their results. They show the conventions of the collection: what is returned, in which form and in which order",
        "S": "also contains a short guide to reading such descriptions", "ES": "also shows the five most similar solved tasks of the course's train and dev files, each with two of its calls and their results, and a short guide to reading such descriptions"}[KIND]
STEP = STEP.replace("@@WHAT@@", WHAT).replace("@@CODE@@", CODE).replace("@@N@@", str(N)).replace("@@PLAIN@@", str(PLAIN)).replace("@@NEW3@@", str(NEW3)).replace("@@NEW35@@", str(NEW35)); assert "@@" not in STEP
rep("# %% [markdown]\n## 9. Step 6: a search prompt instead of a formula", STEP + "# %% [markdown]\n## 10. Step 7: a search prompt instead of a formula")
rep("## 10. Step 7: four checks of the winning program", "## 11. Step 8: four checks of the winning program"); rep('print(f"Step 7 replaced', 'print(f"Step 8 replaced')
rep('"""Steps 3 and 7: the program', '"""Steps 3 and 8: the program')
rep("| 6 | Qwen3-8B | only for tasks that ask for the minimum", f"| 6 | Qwen3-8B, Qwen3.5-9B | only for tasks whose programs disagree: both models answer again with {'solved examples' if KIND == 'E' else 'a reading guide' if KIND == 'S' else 'solved examples and a reading guide'} in the prompt, then a second vote | 2 × {N} programs |\n| 7 | Qwen3-8B | only for tasks that ask for the minimum")
rep("| 7 | Qwen3-8B | four independent checks", "| 8 | Qwen3-8B | four independent checks")
rep("Public leaderboard: **@@SCORE_EN@@** (version 80, which this version is based on: 0.9700).", "Public leaderboard: **@@SCORE_EN@@**. Versions 45 to 86 contained rules or rewritten descriptions for single test tasks (public score up to 0.9700). This version contains none of them.")
rep("the full generation takes about 7 hours on two GPUs", "the full generation takes about 9 hours on two GPUs")
rep("All three models are used for inference only; no gradients are computed.", "The test descriptions are used exactly as they are, and no prompt, rule or algorithm is written for a single task. All three models are used for inference only; no gradients are computed.")
rep("extra_context=2048)\n          for name, model in ((\"second3\", QWEN3), (\"second35\", QWEN35))}", "extra_context=2048)\n          for name, model in ((\"second3\", QWEN3), (\"second35\", QWEN35))}\nfor name, records in SECOND.items():\n    cut = [flag for row in DISPUTED for flag in records[row[\"task_id\"]][\"cut\"]]\n    print(f\"{name}: reasoning reached the limit in {sum(cut)}/{len(cut)} samples\")")
(H / "nb87_src.py").write_text(s); compile(re.sub(r"(?m)^# %% \[markdown\]\n(?:(?!# %%).*\n?)*", "", s), "nb87", "exec"); print("written", len(s.splitlines()), "lines, kind", KIND)
