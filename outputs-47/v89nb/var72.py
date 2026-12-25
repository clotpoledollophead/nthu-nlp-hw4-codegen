"""E368 + E370, rule (2b), as a part of steps 8 and 12: for the short descriptions Coder-7B also continues five general beginnings without solved examples (make368.py, make370.py; the prompts are the same character by character). They add no rivals (their rule for new rivals was not met);
the share of a result in the plain completions becomes the mean over the six forms, the file with solved examples included. Exact descriptions keep the file with solved examples alone. The comparison worker gets one more kind, "long plain", for the pages with two solutions (900 tokens, other stops).
Usage: var72.py SOURCE OUT. Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
sub('''        batch = 64 if kind in ("plain", "programs") else 512
''', '''        batch = 64 if kind in ("plain", "long plain", "programs") else 512
''')
sub('''                prompts = [encode(row["prefix"]) if kind == "plain" else chat(row) for row in chunk]
''', '''                prompts = [encode(row["prefix"]) if "prefix" in row else chat(row) for row in chunk]
''')
sub('''                                "\\n# Task:", "\\nprint(", "\\nassert ", "\\nif __name__"]),
''', '''                                "\\n# Task:", "\\nprint(", "\\nassert ", "\\nif __name__"]),
                            "long plain": SamplingParams(n=40, temperature=0.8, top_p=0.95, max_tokens=900, stop=[
                                "\\n## Exercise", "\\n## Solution in Java", "\\n## Explanation"]),
''')
sub('''given text after a prompt.''', '''given text after a prompt. "long plain": continuations of a page with two programs.''')
sub('''        form = {"plain": lambda x: {"prefix": x}, "reverse": lambda x: {"prefix": x[0], "target": x[1]}''',
    '''        form = {"plain": lambda x: {"prefix": x}, "long plain": lambda x: {"prefix": x},
                "reverse": lambda x: {"prefix": x[0], "target": x[1]}''')
sub('''or a text for "plain", or''', '''or a text for "(long) plain", or''')
CODE = '''
# %% [markdown]
**Five more ways to recall a program.** Many short descriptions read like exercises of a programming tutorial. What their author meant (a constant, what comes back if nothing is found, an unusual definition) is a habit of such pages rather than of the solved examples above. So for the short descriptions Coder-7B also continues five other beginnings, 40 programs each:

1. `header`: a program file with the problem in its comments, up to the first line of the function;
2. `page`: an exercise page that ends where the solution begins;
3. `recite`: the same page with "Explanation" before the solution, so the model first writes what such a page would say (recitation-augmented generation, Sun et al., 2023);
4. `middle`: a file in which only the body of the function is missing, between its first line and the calls (fill-in-the-middle);
5. `cpp`: an exercise page with the solution first in C++, where the type of the result has to be fixed, and then in Python.

The description is copied word for word. There are no solved examples, no results of calls and no names of web sites, and the text is the same for every task. These programs add no rivals. In step 12 the share of a result is the mean over the six forms, so a result that only one form happens to prefer counts less.

# %%
FENCE = "`" * 3


def signature_of(row):
    return row["prompt"].split("def ")[-1].split("\\n")[0].strip().rstrip(":").strip()


def plain_calls(row):
    return [shorten(re.sub(r",\\s*\\)$", ")", call), 150) for call in call_texts(row)[:4]]


def exercise(row, title, name):
    calls = "".join(call + "\\n" for call in plain_calls(row))
    return (f"# {title}\\n\\n## Exercise\\n\\n{description(row)}\\n\\n{name}: `{signature_of(row)}`\\n\\n"
            f"Calls:\\n\\n{FENCE}python\\n{calls}{FENCE}\\n\\n")


def program_file(row):
    calls = "".join(f"# {call}\\n" for call in plain_calls(row))
    return (f"# Python3 program for the following problem:\\n# {description(row)}\\n#\\n{calls}\\n"
            f"# Function to solve the problem\\ndef {signature_of(row)}:\\n")


def file_with_gap(row):
    calls = "".join(f"    print({call})\\n" for call in plain_calls(row))
    return (f"<|fim_prefix|># Python3 program for the following problem:\\n# {description(row)}\\n\\n"
            f"# Function to solve the problem\\ndef {signature_of(row)}:\\n"
            f"<|fim_suffix|>\\n\\n# Driver code\\nif __name__ == \\"__main__\\":\\n{calls}<|fim_middle|>")


PAGE_TITLE, CPP_TITLE = "Python exercises with solutions", "Programming exercises with solutions in C++ and Python"
RECALL_FORMS = {
    "header": program_file,
    "page": lambda row: exercise(row, PAGE_TITLE, "Function") + f"## Solution\\n\\n{FENCE}python\\n",
    "recite": lambda row: exercise(row, PAGE_TITLE, "Function") + "## Explanation\\n\\n",
    "middle": file_with_gap,
    "cpp": lambda row: exercise(row, CPP_TITLE, "Python function") + f"## Solution in C++\\n\\n{FENCE}cpp\\n"}


def recalled_program(form, row, text):
    """The program in a continuation, with the first line of the function where the prompt already gave it."""
    if form in ("recite", "cpp"):
        text = text.partition(f"{FENCE}python\\n")[2]
    if form in ("header", "middle"):
        text = f"def {signature_of(row)}:\\n" + text
    if form == "middle":
        text = re.split(r"<\\||\\n# Driver|\\nif __name__", text)[0]
    return add_imports(text.split("\\n" + FENCE)[0].strip("\\n"))


RECALLED = {row["task_id"]: [] for row in OWN_ROWS}  # task id -> the programs of every form
for form, make in RECALL_FORMS.items():
    records = run_compare(f"plain_{form}", "long plain" if form == "cpp" else "plain",
                          {row["task_id"]: make(row) for row in OWN_ROWS}, CODER_VLLM)
    for row in OWN_ROWS:
        RECALLED[row["task_id"]].append([recalled_program(form, row, text) for text in records[row["task_id"]]["texts"]])
'''
a = '''OTHER_PLAIN = {name: plain_codes(f"plain_{name}", model, OWN_ROWS) for name, model in (("qwen35", QWEN35), ("qwen3", QWEN3))}
'''
sub(a, a + CODE)
sub('''    plain = shares(run_codes(pair["row"], PLAIN_CODES[tid]))
    found = [sum(judged) / len(judged), plain.get(pair["key"], 0) - plain.get(answer_key(FINAL[tid][1]), 0)]
''', '''    forms = [shares(run_codes(pair["row"], codes)) for codes in [PLAIN_CODES[tid], *RECALLED.get(tid, [])]]
    plain = [found.get(pair["key"], 0) - found.get(answer_key(FINAL[tid][1]), 0) for found in forms]
    found = [sum(judged) / len(judged), sum(plain) / len(plain)]
''')
(H / sys.argv[2]).write_text(s); print(len(s), "characters"); compile("\n".join(c.split("\n", 1)[1] for c in s.split("# %%") if c.strip() and not c.startswith(" [markdown]")), "var72", "exec")
