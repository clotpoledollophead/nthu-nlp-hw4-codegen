"""steps89a.py = steps 7 to 9 of version 89: the wording step (step_wording.py), then V88's verified steps (v88nb/steps88.py) limited to the test tasks in the collection's own wording. Every replacement must match
exactly once. Usage: make_steps89.py. Written with Claude."""
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H.parent / "v88nb/steps88.py").read_text(); w = (H / "step_wording.py").read_text()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
intro = s[s.index("## 10. Step 7: more evidence"):s.index("# %%\nCODER_REVISION")]
s = s.replace(intro, """## 11. Step 8: more evidence for the tasks in the collection's own wording

On about 40% of the tasks the programs of steps 1 to 4 return different results, and the fixed vote weights decide. For the tasks in the collection's own wording the same three models give two more kinds of evidence, and the train and dev tasks, which have this wording too, show how much each kind is worth.

1. **Plain completions.** Coder-7B continues an ordinary Python file: eight similar solved tasks (task, function, calls, the author's own code), then the header of the new task. No chat, no instructions. Such a continuation shows the habits of the people who wrote this data set, while the reasoning models follow the literal text. 40 samples per task.
2. **Solved picks.** On the train and dev tasks the programs disagree as well, and there the right result is known. Every model reads all these solved cases (description, results of the different programs, the right option), the four most similar ones again, and then one more item. We read the probability of every option letter, averaged over eight orders of the options. No reasoning text is generated.

Both use the same text for every task. The next cell lets the three models answer the train tasks with the prompts of steps 1, 2 and 4.

""")
sub('CODER_REVISION = "c03e6d358207e414f1eca0bb1891e29f1db0e242"\n', "")
sub("CODER_VLLM = (CODER, CODER_REVISION)\n", "")
sub('''def description(row):
    text = " ".join(row["prompt"].split("\\n\\nImplement")[0].split())
    return re.sub(r"\\s*https?://\\S+|\\s*geeksforgeeks\\S+", "", text)


''', "")
sub('DISPUTED = [row for row in TEST if row["task_id"] in OPTIONS]\nprint(f"Disputed: {len(DISPUTED)} of {len(TEST)} test tasks; solved picks from train and dev: {len(SOLVED)}")',
    'DISPUTED = [row for row in TEST if row["task_id"] in OPTIONS and row["task_id"] in OWN_WORDING]\nprint(f"Own wording and disputed: {len(DISPUTED)} test tasks; solved picks from train and dev: {len(SOLVED)}")')
sub("## 11. Step 8: vote with learned weights\n\nEvery option of a disputed task gets a score:", "## 12. Step 9: vote with learned weights on the tasks in the collection's own wording\n\nEvery option of a disputed task gets a score:")
sub("All other tasks keep the answer of version 87.", "All other tasks keep the answer of step 6 for now.")
sub('print(f"Total time of this run: {(time.time() - NOTEBOOK_START) / 60:.1f} min")', "")
sub("write_submission(SUBMISSION_PATH, ANSWERS)\n", "")
s = s.rstrip("\n") + "\n"; (H / "steps89a.py").write_text(w + "\n" + s); print("steps89a.py", len(w) + len(s), "characters,", (w + s).count("\n# %%") + 1, "cells"); compile("".join("" if c.startswith(" [markdown]") else c for c in ("\n" + w + "\n" + s).split("\n# %%")[1:]), "steps89a", "exec")
