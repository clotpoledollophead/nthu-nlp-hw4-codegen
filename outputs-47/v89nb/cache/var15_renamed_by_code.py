"""E315: variant of the notebook source for exact descriptions whose function or parameter names contradict the sentence (task-independent: applied to every exact description). The header is shown with neutral names, solve(arg1, arg2, ...);
a parameter keeps its name if the description uses it. (1) The comparisons of step 9 are asked once more with this header (signals "hidden_with", "hidden_without"), (2) the slower look of step 11 as well ("hidden_think"). Programs written for
the neutral header come from e315/make315.py. Usage: var15.py [SOURCE] [OUT] -> cache/nb89_src_names.py. Written with Claude."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / (sys.argv[1] if len(sys.argv) > 1 else "nb89_src.py")).read_text()
NEUTRAL = '''
def neutral_names(row):
    """The task with neutral names in the header: solve(arg1, arg2, ...). A parameter that the description mentions keeps its name. Names like is_polite for "return the nth polite number" would otherwise win against the sentence."""
    text, _, header = row["prompt"].rstrip("\\n").rpartition("\\n\\nImplement this Python function:\\n")
    spec = ast.parse(header.strip() + "\\n    pass").body[0].args
    used = set(re.findall(r"\\w+", text.lower()))
    names = [arg.arg for arg in [*spec.posonlyargs, *spec.args, *spec.kwonlyargs, *filter(None, [spec.vararg, spec.kwarg])]]
    new = {name: name if name.lower() in used else f"arg{number}" for number, name in enumerate(names, 1)}
    for arg in [*spec.posonlyargs, *spec.args, *spec.kwonlyargs, *filter(None, [spec.vararg, spec.kwarg])]:
        arg.arg, arg.annotation = new[arg.arg], None
    return dict(row, prompt=f"{text}\\n\\nImplement this Python function:\\ndef solve({ast.unparse(spec)}):\\n", entry_point="solve")

'''
a = '''WITHOUT = run_compare("without_rules", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, [])
                                                    for key, pair in PAIRS.items() for order in ORDERS2
                                                    if not CHOSEN[key] or key.split("|")[0] not in OWN_WORDING})
'''
assert s.count(a) == 1
s = s.replace(a, a + NEUTRAL + '''
HIDDEN_PAIRS = {key: dict(pair, row=neutral_names(pair["row"])) for key, pair in PAIRS.items() if key.split("|")[0] not in OWN_WORDING}
HIDDEN_WITH = run_compare("hidden_with", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, CHOSEN[key])
                                                      for key, pair in HIDDEN_PAIRS.items() if CHOSEN[key] for order in ORDERS2})
HIDDEN_WITHOUT = run_compare("hidden_without", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, [])
                                                            for key, pair in HIDDEN_PAIRS.items() for order in ORDERS2})
''')
(H / (sys.argv[2] if len(sys.argv) > 2 else "cache/nb89_src_names.py")).write_text(s); print(len(s), "characters")
