"""E361 as a step of the notebook (8c): programs of the 7B for headers with neutral names, only for the exact descriptions whose programs disagree. The header is written by Qwen3.5-9B; the code only checks its form. The same requests as in part92w (var17.py, part names7b), so the stored
answers are used. New results are at most two more rivals per task; the rivals of version 92 stay as they are. Usage: var63.py SOURCE OUT (apply to a version of v92nb/nb92_src.py). Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
sub('''"answers": chat answers. "verdicts": chat
answers that end''', '''"answers": chat answers. "programs": 40 of them.
"verdicts": chat answers that end''')
sub('batch = 64 if kind == "plain" else 512', 'batch = 64 if kind in ("plain", "programs") else 512')
sub('''                            "answers": SamplingParams(n=2, temperature=0.6, top_p=0.95, max_tokens=400),
''', '''                            "answers": SamplingParams(n=2, temperature=0.6, top_p=0.95, max_tokens=400),
                            "programs": SamplingParams(n=40, temperature=0.8, top_p=0.95, max_tokens=1000),
''')
sub('''HAND_TWICE = {}  # task id -> results that at least two answers by hand give (step 8b)
''', '''HAND_TWICE = {}  # task id -> results that at least two answers by hand give (step 8b)
NAME_CODES = {}  # task id -> programs for the header with neutral names (step 8c)
''')
sub('''    keys = [key for key, _ in support.most_common() if key in strong and key != answer][:6]
''', '''    keys = [key for key, _ in support.most_common() if key in strong and key != answer][:6]
    known, more = set(programs), run_codes(row, NAME_CODES.get(tid, []))  # step 8c: at most two more results
    for code, outputs in zip(NAME_CODES.get(tid, []), more):
        if outputs and not all_none(outputs) and answer_key(outputs) not in known:  # known results keep their programs
            programs.setdefault(answer_key(outputs), []).append(code)
            first.setdefault(answer_key(outputs), outputs)
    keys += [key for key, share in sorted(shares(more).items(), key=lambda item: -item[1])
             if share >= 0.1 and key != answer and key not in keys][:2]
''')
a = '''PAIRS = {**SHORT_PAIRS, **all_pairs(EXACT_ROWS)}
print(f"{len(PAIRS)} comparisons with the new results")
'''
sub(a, a + '''
# %% [markdown]
## 13b. Step 8c: programs that do not see the original names

Sometimes the name of a function and its description disagree, and then the models trust the name. An example from the labelled tasks: the description asks for the nth polite number, the function is called `is_polite`, and every program returned True or False. So for the exact descriptions whose programs disagree, Qwen3.5-9B writes the first line of the function once more with neutral names (`solve(arg1, arg2)`; a parameter that the description mentions keeps its name), and Coder-7B writes 40 programs for this line. The description stays as it is. The code only checks that the new line is valid and has the same number of parameters; otherwise the task is left out.

These programs are no votes. A result that at least a tenth of them return is one more rival for step 9, at most two per task.

# %%
RENAME = """Write the first line of this function once more with neutral names, so that the names no longer say anything about the task: the function is called solve and the parameters arg1, arg2, ... in the same order. A parameter that the description mentions by its own name keeps this name. Leave the description as it is.

Answer with this one line only, for example
def solve(arg1, k):"""


def parameters(header):
    """Names of the parameters in a line like "def f(a, b):". None if it is not valid Python."""
    try:
        spec = ast.parse(header.strip() + "\\n    pass").body[0].args
    except (SyntaxError, AttributeError, IndexError):
        return None
    return [arg.arg for arg in [*spec.posonlyargs, *spec.args, *spec.kwonlyargs, *filter(None, [spec.vararg, spec.kwarg])]]


def neutral_row(row, answers):
    """The task with the header that the model wrote. None if no answer has a valid line for the same parameters."""
    text, _, header = row["prompt"].rstrip("\\n").rpartition("\\n\\nImplement this Python function:\\n")
    old = parameters(header)
    for line in (line for answer in answers for line in re.findall(r"def solve\\(.*\\)\\s*:", answer)):
        new = parameters(line)
        if old and new and len(new) == len(old) and all(name in (before, f"arg{number}")
                                                        for number, (before, name) in enumerate(zip(old, new), 1)):
            return dict(row, prompt=f"{text}\\n\\nImplement this Python function:\\n{line}\\n", entry_point="solve")
    return None


EXACT_DISPUTED = {tid: pairs[0]["row"] for tid, pairs in DISPUTED.items()}
HEADERS = run_compare("choose_names", "answers", {tid: [{"role": "user", "content": with_calls(row) + "\\n\\n" + RENAME}]
                                                  for tid, row in EXACT_DISPUTED.items()})
NEUTRAL = {tid: new for tid, row in EXACT_DISPUTED.items() if (new := neutral_row(row, HEADERS[tid]["texts"]))}
records = run_compare("names_coder", "programs", {
    tid: [{"role": "user", "content": with_calls(row) + "\\n\\n" + QWEN3_TASK.format(entry="solve")}]
    for tid, row in NEUTRAL.items()}, CODER_VLLM)
for tid, row in NEUTRAL.items():  # the function gets its own name back
    codes = [clean_code(text, row) for text in records[tid]["texts"]]
    codes = [clean_code(re.sub(r"\\bsolve\\b", EXACT_DISPUTED[tid]["entry_point"], code), EXACT_DISPUTED[tid]) for code in codes if code]
    NAME_CODES[tid] = [code for code in codes if code]
before = len(PAIRS)
PAIRS = {**SHORT_PAIRS, **all_pairs(EXACT_ROWS)}
print(f"{sum(map(len, NAME_CODES.values()))} programs for {len(NAME_CODES)} neutral headers: {len(PAIRS) - before} more comparisons")
''')
(H / sys.argv[2]).write_text(s); print(len(s), "characters")
