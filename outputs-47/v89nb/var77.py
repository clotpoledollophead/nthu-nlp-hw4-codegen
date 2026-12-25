"""Step 9b (E390): for the exact descriptions that tell of steps (the question of step 9, E383) Qwen3.5-9B writes eight programs that find the result by trying every step; if at least seven of them return the same result, step 12 takes it, as the agreement rule of step 5 does with the reasoning programs.
The model decides which descriptions get the prompt and writes the whole program; the prompt is the same for all of them and names no task. All other prompts stay word for word the same. Usage: var77.py SOURCE OUT (paths relative to this folder; the source must contain the steps question of var75.py). Generative AI usage: written with Claude."""
import re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text(); E = (H / "../e390/make390.py").read_text(); PROMPT = re.search(r'(?s)^SEARCH = """(.*?)"""$', E, re.M)[1]  # word for word the prompt of the experiment
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
assert "WITH_STEPS = " in s
sub('''# %% [markdown]
## 15. Step 10: ''', '''# %% [markdown]
## 14b. Step 9b: programs that try every step

Step 9 found the exact descriptions that tell of steps made one after another. The usual programs for them contain a formula or a rule that the model remembers from a similar problem, and a small difference in the wording makes it wrong. A program that tries every step needs no formula: it only has to say correctly what one step does. So Qwen3.5-9B writes eight more programs for these descriptions, with one helper function for a single step and a search through all states that can be reached (the idea of Thought of Search, Katz et al., 2024). The model writes the whole program; this notebook contains no search of its own.

If at least 7 of the 8 programs return the same result, step 12 takes it, as step 5 does with the reasoning programs. Otherwise they change nothing.

# %%
EVERY_STEP = """''' + PROMPT + '''"""
STEP_ROWS = [row for row in TEST if row["task_id"] in WITH_STEPS]
TRIED = run_qwen("every_step_think", QWEN35, [
    (row["task_id"], [{"role": "user", "content": with_calls(row) + "\\n\\n" + EVERY_STEP.format(entry=row["entry_point"])}], 8,
     {"think": 6144, "answer": 1536}) for row in STEP_ROWS], 2560)


def agreed_result(row):
    """The outputs that at least 7 of the 8 programs return, otherwise None."""
    outputs = run_codes(row, [clean_code(text, row) for text in TRIED[row["task_id"]]["texts"]])
    found = shares(outputs)
    best = max(found, key=found.get, default=None)
    if best is None or found[best] < 7 / 8:
        return None
    return next(o for o in outputs if o and not all_none(o) and answer_key(o) == best)


BY_TRYING = {row["task_id"]: result for row in STEP_ROWS if (result := agreed_result(row))}
print(f"The programs that try every step agree for {len(BY_TRYING)} of {len(STEP_ROWS)} descriptions: {' '.join(BY_TRYING)}")

# %% [markdown]
## 15. Step 10: ''')
sub('''        ANSWERS[tid] = PAIRS[best]["outputs"]
        changed.append(tid)
''', '''        ANSWERS[tid] = PAIRS[best]["outputs"]
        changed.append(tid)
for tid, outputs in BY_TRYING.items():  # step 9b
    if answer_key(outputs) != answer_key(ANSWERS[tid]):
        print(f"{tid}: the answer comes from the programs of step 9b")
        ANSWERS[tid] = outputs
        changed += [tid] * (tid not in changed)
''')
(H / sys.argv[2]).write_text(s); print("step 9b added:", sys.argv[2], len(s), "characters")
