"""Two general additions to step 9 (and to the slower look of step 11), as a version of the notebook source:
steps (E383): Qwen3.5-9B first says whether a precise description tells of steps that are made one after another and asks what can be reached with them. For these descriptions the comparison asks for a proof: say what one step does in the words of the description, write the steps down that reach each result, check every step.
sets (E384): if one of two results is a set and the other one a list, both are shown as lists, because the scoring treats them so. The comparison did not say that the odd order comes from a set; now it does.
Neither text names a task; which descriptions get the first one is decided by the model, the second one follows from the type of the result alone. All other prompts stay word for word the same. Usage: var75.py SOURCE OUT [steps] [sets] [one] [short]   (one: a single yes is enough for the question about steps; short, E388: the short descriptions are asked too). Generative AI usage: written with Claude."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text(); PARTS = set(sys.argv[3:]) or {"steps", "sets"}; assert PARTS <= {"steps", "sets", "one", "short"}; ONE = "one" in PARTS
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
if "steps" in PARTS:
    # --- the worker: verdicts with more room (as in var74.py)
    if '"long verdicts"' not in s:
        sub('''"verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=900)''', '''"verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=900),
                            "long verdicts": SamplingParams(n=2, temperature=0.7, top_p=0.8, top_k=20, max_tokens=2000)''')
        sub('if kind == "verdicts":  # the text up to', 'if kind.endswith("verdicts"):  # the text up to')
    # --- the question which descriptions tell of steps, and the comparison for them
    sub('''def verdict(records, key):
    """Mean over the four answers of P(only''', '''STEPS_ASK = """Some descriptions tell of steps that are made one after another (a swap, a move, a jump, a removal, an addition, ...) and ask whether something can be reached with them, or for the fewest steps, the best sum or the best result that can be reached. Is this such a description?

First say in one short sentence what a single step does, if there is one. Then end with one line: "Answer: yes" or "Answer: no"."""
STEPS = """This description tells of steps that are made one after another, so a result can be checked by writing the steps down:
1. Say in one sentence what a single step does. Keep to the words of the description (what is taken, from where, where it goes), even if you know another version of this problem. Whatever the description leaves free, such as which item or which place, can be chosen anew in every step.
2. For each call, try to reach both results. Write one step per line, with everything as it is after that step, and check each step against your sentence.
3. Steps that work are a proof. A result is not correct if it says that something cannot be done although your steps do it, or if your steps do better than it says. Say that something cannot be done only after you have tried every possible first step."""
VERDICT_LINE = 'End with one line: "Correct: A", "Correct: B", "Correct: both" or "Correct: neither".'


def says_yes(text):
    found = re.findall(r"(?i)answer\\W{0,6}(yes|no)\\b", text)
    return bool(found) and found[-1].lower() == "yes"


def steps_prompt(pair, order, rules):
    return [{"role": "user", "content": "\\n\\n".join([compare_head(pair, order, rules), STEPS, OPEN_WITH_RULES if rules else OPEN_POINTS, VERDICT_LINE])}]


def verdict(records, key):
    """Mean over the four answers of P(only''')
    sub('''WITH_RULES = run_compare("with_rules", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, CHOSEN[key])
                                                    for key, pair in PAIRS.items() if CHOSEN[key] for order in ORDERS2})
WITHOUT = run_compare("without_rules", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, [])
                                                    for key, pair in PAIRS.items() if not CHOSEN[key] for order in ORDERS2})''', '''SAID = run_compare("choose_steps", "answers", {tid: [{"role": "user", "content": pairs[0]["row"]["prompt"].rstrip() + "\\n\\n" + STEPS_ASK}]
                                               for tid, pairs in TOGETHER.items() if tid not in OWN_WORDING})
WITH_STEPS = {tid for tid, record in SAID.items() if @@HOW@@(says_yes(text) for text in record["texts"])}
print(f"{len(WITH_STEPS)} of {len(SAID)} precise descriptions tell of steps: {' '.join(sorted(WITH_STEPS))}")
in_steps = lambda key: key.split("|")[0] in WITH_STEPS
WITH_RULES = run_compare("with_rules", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, CHOSEN[key])
                                                    for key, pair in PAIRS.items() if CHOSEN[key] and not in_steps(key) for order in ORDERS2})
WITHOUT = run_compare("without_rules", "verdicts", {f"{key}|{order}": compare_prompt(pair, order, [])
                                                    for key, pair in PAIRS.items() if not CHOSEN[key] and not in_steps(key) for order in ORDERS2})
BY_STEPS = run_compare("by_steps", "long verdicts", {f"{key}|{order}": steps_prompt(pair, order, CHOSEN[key])
                                                     for key, pair in PAIRS.items() if in_steps(key) for order in ORDERS2})
for i, record in BY_STEPS.items():
    (WITH_RULES if CHOSEN[i.rsplit("|", 1)[0]] else WITHOUT)[i] = record''')
    # --- the slower look
    sub('''    question = compare_head(pair, order, rules) + "\\n\\n" + PICK.format(rule=FOLLOW if rules else "")
''', '''    question = compare_head(pair, order, rules) + ("\\n\\n" + STEPS if pair["row"]["task_id"] in WITH_STEPS else "")
    question += "\\n\\n" + PICK.format(rule=FOLLOW if rules else "")
''')
if "sets" in PARTS:
    sub('''def compare_text(pair, order):
    """Description, function header and both results for two of the calls on which they differ."""
    row, (a, b) = pair["row"], (pair["old"], pair["new"]) if order == "old first" else (pair["new"], pair["old"])
    views = {i: same_brackets([a[i], b[i]]) for i in a}
''', '''def has_set(text):
    """Whether a result in Python form contains a set."""
    try:
        return any("set" in kind for kinds in bracket_kinds(ast.literal_eval(text)).values() for kind in kinds)
    except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
        return False


def compare_text(pair, order):
    """Description, function header and both results for two of the calls on which they differ."""
    row, (a, b) = pair["row"], (pair["old"], pair["new"]) if order == "old first" else (pair["new"], pair["old"])
    views = {i: same_brackets([a[i], b[i]]) for i in a}
    views = {i: [view if view == text or not has_set(text) else SET_VIEW.format(set=short(text), list=view)
                 for view, text in zip(views[i], (a[i], b[i]))] for i in a}
''')
    sub('''CHOOSE = """In this collection of descriptions''', '''SET_VIEW = "{set} (this program returns a set; it counts as the list of its items in the order of their text: {list})"
CHOOSE = """In this collection of descriptions''')
    sub('''        text += "\\n\\n" + NOTE
''', '''        text += "\\n\\n" + (NOTE if SET_VIEW[5:40] not in text else NOTE.split(", and a set")[0] + ".)")
''')
if "short" in PARTS:
    sub("for tid, pairs in TOGETHER.items() if tid not in OWN_WORDING})", "for tid, pairs in TOGETHER.items()})"); sub("precise descriptions tell of steps", "descriptions tell of steps")
s = s.replace("@@HOW@@", "any" if ONE else "all")  # one: a single yes of the two answers is enough (E383, second variant)
(H / sys.argv[2]).write_text(s); print(len(s), "characters; parts:", *sorted(PARTS))
