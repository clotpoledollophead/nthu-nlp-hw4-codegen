"""E399: the quick comparison (step 9) shows the judge up to four of the calls on which the two results differ, not only two. The two calls that were shown so far stay (the ones that tell the rivals apart, short ones first), then the next shortest ones. The question, the chosen rules, the slower look and the proof by steps stay as they are; the same for every task.
Only for the test of the idea: with a list (env ASK399: file with, for each set, the pairs [task, other result]) only these comparisons are asked anew. Usage: var81.py SOURCE OUT. Written with Claude."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
def swap(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
swap('''def compare_text(pair, order):
    """Description, function header and both results for two of the calls on which they differ."""
''', '''def compare_text(pair, order, most=2):
    """Description, function header and both results for some of the calls on which they differ (at most the given number)."""
''')
swap('''    shown = sorted(telling(pair, sorted(length, key=lambda i: (length[i], i))))
''', '''    calls = sorted(length, key=lambda i: (length[i], i))
    shown = list(telling(pair, calls))
    shown = sorted(shown + [i for i in calls if i not in shown][:most - len(shown)])
''')
swap("def compare_head(pair, order, rules):\n", "def compare_head(pair, order, rules, most=2):\n")
swap("    text = compare_text(pair, order)\n    quoted = ", "    text = compare_text(pair, order, most)\n    quoted = ")
swap('''def compare_prompt(pair, order, rules):
    question = COMPARE.format(open=OPEN_WITH_RULES if rules else OPEN_POINTS)
    return [{"role": "user", "content": compare_head(pair, order, rules) + "\\n\\n" + question}]
''', '''ASK399 = json.loads(Path(os.environ["ASK399"]).read_text()).get(__import__("sys").argv[1]) if os.environ.get("ASK399") else None


def compare_prompt(pair, order, rules):
    question = COMPARE.format(open=OPEN_WITH_RULES if rules else OPEN_POINTS)
    most = 4 if ASK399 is None or [pair["row"]["task_id"], pair["key"]] in ASK399 else 2
    return [{"role": "user", "content": compare_head(pair, order, rules, most) + "\\n\\n" + question}]
''')
Path(sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
