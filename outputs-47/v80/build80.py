"""Draft of the V80 notebook source: nb77_src.py + the search step. Writes nb80_src.py next to this file; changes nothing else.
The prompt, the loop and the wording rule are copied from ../v47/search80.py, so saved answers can be shared. Written with Claude."""
import re
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H.parent / "v77nb/nb77_src.py").read_text(); t = (H.parent / "v47/search80.py").read_text()
ask = re.search(r'ASK = """(.*?)"""', t, re.S).group(1); loop = re.search(r"LOOP = '''(.*?)'''", t, re.S).group(1)
cell = '''# %% [markdown]
## 10. Step 6: search instead of a formula

For tasks that ask for the minimum number of operations (swaps, moves, jumps, additions, ...), the models often write a wrong formula. For these tasks Qwen3-8B also writes four small functions: the start state, all states one operation away, the goal test, and the value if the goal cannot be reached. A fixed breadth-first search counts the operations.

The wording decides which tasks get this step. The search answer replaces the vote only if at least half of the eight programs return the same outputs on every input.

# %%
MINIMUM_OPERATIONS = re.compile(r"\\b(min(imum)?|fewest|least|smallest)\\b[^.]*\\b(swaps?|operations?|moves?|steps?|jumps?|additions?"
                                r"|flips?|removals?|insertions?|deletions?|rotations?|changes?)\\b", re.IGNORECASE)
SEARCH_PROMPT = """''' + ask + '''"""
SEARCH_LOOP = \'\'\'''' + loop + '''\'\'\'


def chat_search(row):
    signature = re.search(r"def \\w+\\((.*?)\\)", row["prompt"])
    text = " ".join(row["prompt"].split("\\n\\nImplement")[0].split())
    return [{"role": "user", "content": SEARCH_PROMPT.format(d=text, sig=signature.group(0) + ":", args=signature.group(1))}]


def search_program(row, text):
    """The four functions of an answer plus the fixed search, or "" if one of them is missing."""
    block = re.search(r"```(?:python)?\\s*\\n(.*?)(```|\\Z)", text, re.DOTALL)
    code = block.group(1) if block else text
    parts = ("start", "neighbours", "is_goal", "impossible")
    complete = all(re.search(rf"def {part}\\(", code) for part in parts)
    arguments = re.findall(r"(\\w+)\\s*(?:[:=][^,]*)?(?:,|$)", re.search(r"def \\w+\\((.*?)\\)", row["prompt"]).group(1))
    names = tuple("_" if x in parts or re.search(rf"\\b{x}\\(", code) else x for x in arguments)
    return code + SEARCH_LOOP.replace("{name}", row["entry_point"]).replace("{names}", repr(names)) if complete else ""


def search_outputs(row, code):
    """Outputs of a search program; [] if it fails, never reaches the goal, or needs no operation on any input."""
    outputs = collect_outputs(row, code)
    nothing = collect_outputs(dict(row, inputs=["()"], entry_point="impossible"), code)
    if all(o == 0 for o in outputs) or (nothing and all(output_key([o]) == output_key(nothing) for o in outputs)):
        return []
    return tidy(row, outputs) if outputs else []


minimum_tasks = [row for row in TASKS if row["inputs"] and MINIMUM_OPERATIONS.search(row["prompt"].split("\\n\\nImplement")[0])]
SEARCHES = run_qwen("search", QWEN3, [(row["task_id"], chat_search(row), 8) for row in minimum_tasks], extra_context=2048, required=False)
SEARCHED = {}
for row in minimum_tasks:
    tid = row["task_id"]
    codes = [search_program(row, text) for text in SEARCHES.get(tid, {"texts": []})["texts"]]
    found = [(code, outputs) for code, outputs in zip(codes, sandbox_pool.map(lambda c: search_outputs(row, c), codes)) if outputs]
    if found:
        key, count = Counter(output_key(outputs) for _, outputs in found).most_common(1)[0]
        if count >= 4 and key != output_key(VOTED[tid][1]):
            SEARCHED[tid] = next(item for item in found if output_key(item[1]) == key)
VOTED.update(SEARCHED)
print(f"Search step: {len(minimum_tasks)} tasks, replaced {len(SEARCHED)} answers {' '.join(SEARCHED)}".rstrip())

'''
a = "# %% [markdown]\n## 10. Step 6: four checks"; assert s.count(a) == 1
s = s.replace(a, cell + "# %% [markdown]\n## 11. Step 7: four checks").replace("Step 6 replaced", "Step 7 replaced")
b = 'checked = [row for row in TASKS if VOTED[row["task_id"]][0] and row["inputs"]]'; assert s.count(b) == 1
s = s.replace(b, 'checked = [row for row in TASKS if VOTED[row["task_id"]][0] and row["inputs"] and row["task_id"] not in SEARCHED]')
(H / "nb80_src.py").write_text(s); print("wrote nb80_src.py,", len(s.splitlines()), "lines; other mentions of step 6 / 10 to update by hand:", [i + 1 for i, l in enumerate(s.splitlines()) if re.search(r"[Ss]tep 6|six steps|step 6", l)])
