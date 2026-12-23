"""E299: variant of the notebook source for the short descriptions: Qwen3.5-9B compares two results after reading eight similar solved train and dev tasks with their real results instead of rules (step "with_shots", signal "shots" in
cache/comp_*.json, kind E in score89.py). Reason: wrongly chosen rules made the comparison confidently wrong (E283), and Coder-7B's continuations, which see the same solved tasks, know the author's habits best (P).
Usage: var99.py -> cache/nb89_src_shots.py. Written with Claude."""
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / "nb89_src.py").read_text()
a = '''WITHOUT = run_compare("without_rules", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, [])
                                                    for key, pair in PAIRS.items() for order in ORDERS2
                                                    if not CHOSEN[key] or key.split("|")[0] not in OWN_WORDING})
'''
assert s.count(a) == 1
s = s.replace(a, a + '''
SOLVED_HEAD = """These tasks are from one collection and already solved. Under each description stands what the author's function really returns, so they show what the author means by such sentences.

"""
OPEN_WITH_SOLVED = ("A result is correct if it keeps to everything that the description says, even if it settles in its own way "
                    "something that both the description and the solved tasks above leave open, such as upper or lower case, None or "
                    "-1, or the order of items when no order is given. If the solved tasks show what a phrase of the description "
                    "means in this collection, a result that differs from it is not correct.")


def solved_task(example, calls=2):
    """The sentence of a solved train or dev task and the results of its shortest calls."""
    tests = [ast.parse(line.strip()).body[-1].test for line in example["test_list"]]
    lines = [f"{short(ast.unparse(t.left))} returns {short(ast.unparse(t.comparators[0]))}"
             if isinstance(t, ast.Compare) and len(t.ops) == 1 and isinstance(t.ops[0], ast.Eq) else f"{short(ast.unparse(t))} is true"
             for t in tests]
    kept = sorted(sorted(range(len(lines)), key=lambda i: (len(lines[i]), i))[:calls])
    sentence = " ".join(example["prompt"].split("\\n\\nImplement")[0].split())
    return "Description: " + sentence + "\\n" + "\\n".join(lines[i] for i in kept)


def solved_prompt(pair, order, k=8):
    solved = "\\n\\n".join(solved_task(example) for example in similar_examples(pair["row"], k)[::-1])
    return [{"role": "user", "content": SOLVED_HEAD + solved + "\\n\\nNow a new description from the same collection. Its results are not known.\\n\\n"
                                        + compare_head(pair, order, []) + "\\n\\n" + COMPARE.format(open=OPEN_WITH_SOLVED)}]


WITH_SHOTS = run_compare("with_shots", "verdicts", {f"{key}|{order}": solved_prompt(pair, order) for key, pair in PAIRS.items()
                                                    if key.split("|")[0] in OWN_WORDING for order in ORDERS2})
''')
(H / "cache/nb89_src_shots.py").write_text(s); print(len(s), "characters")
