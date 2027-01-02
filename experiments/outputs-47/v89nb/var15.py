"""E315: variant of the notebook source for exact descriptions whose function or parameter names contradict the sentence (one general rule: asked for every exact description with different results). Qwen3.5-9B writes the header once more with
neutral names, solve(arg1, arg2, ...); the description itself stays word for word, and the code only checks the form of the line. If the line does not fit, the task keeps its header. The comparisons of step 9 are then asked once more with this
header (signals "hidden_with", "hidden_without"). Programs written for the neutral header come from e315/make315.py. Usage: var15.py [SOURCE] [OUT] -> cache/nb89_src_names.py. Written with Claude."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / (sys.argv[1] if len(sys.argv) > 1 else "nb89_src.py")).read_text()
a = '''WITHOUT = run_compare("without_rules", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, [])
                                                    for key, pair in PAIRS.items() for order in ORDERS2
                                                    if not CHOSEN[key] or key.split("|")[0] not in OWN_WORDING})
'''
assert s.count(a) == 1
s = s.replace(a, a + '''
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
    """The task with the header that the model wrote. None if the line has other parameters than the function; then the task keeps its header."""
    text, _, header = row["prompt"].rstrip("\\n").rpartition("\\n\\nImplement this Python function:\\n")
    old = parameters(header)
    for answer in answers:
        for line in re.findall(r"def solve\\(.*\\)\\s*:", answer):
            new = parameters(line)
            if old and new and len(new) == len(old) and all(name in (before, f"arg{number}") for number, (before, name) in enumerate(zip(old, new), 1)):
                return dict(row, prompt=f"{text}\\n\\nImplement this Python function:\\n{line}\\n", entry_point="solve")
    return None


EXACT_ROWS = {key.split("|")[0]: pair["row"] for key, pair in PAIRS.items() if key.split("|")[0] not in OWN_WORDING}
NAMES = run_compare("choose_names", "answers", {tid: [{"role": "user", "content": with_calls(row) + "\\n\\n" + RENAME}] for tid, row in EXACT_ROWS.items()})
NEUTRAL = {tid: neutral_row(row, NAMES[tid]["texts"]) for tid, row in EXACT_ROWS.items()}
HIDDEN_PAIRS = {key: dict(pair, row=NEUTRAL[key.split("|")[0]]) for key, pair in PAIRS.items() if NEUTRAL.get(key.split("|")[0])}
print(f"{sum(row is not None for row in NEUTRAL.values())} of {len(NEUTRAL)} headers with neutral names")
HIDDEN_WITH = run_compare("hidden_with", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, CHOSEN[key])
                                                      for key, pair in HIDDEN_PAIRS.items() if CHOSEN[key] for order in ORDERS2})
HIDDEN_WITHOUT = run_compare("hidden_without", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, [])
                                                            for key, pair in HIDDEN_PAIRS.items() for order in ORDERS2})
''')
(H / (sys.argv[2] if len(sys.argv) > 2 else "cache/nb89_src_names.py")).write_text(s); print(len(s), "characters")
