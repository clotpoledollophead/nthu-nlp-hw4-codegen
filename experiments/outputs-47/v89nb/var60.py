"""E360: the judge of the exact descriptions looks only at the point on which the two results differ: it names the difference, quotes the phrase that settles it and works out one call from this phrase, before it gives the verdict. So far it goes through the whole description
phrase by phrase, and its texts often spend their 900 tokens on phrases on which both results agree. (E258 asked for the difference and the phrase, but showed the programs, which is harmful; E268 uses the same first step to choose the rules, with good results.)
Applied on top of var26.py (explanation of how the exact descriptions were written). Short descriptions keep their question. The same text for every task.
Usage: var60.py SOURCE OUT. Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
FOCUS = '''COMPARE_POINT = """Look only at what the two results do differently.
1. Say in one line how they differ.
2. Quote the phrase of the description that settles this point. If several phrases speak about it, quote all of them; if none does, say so.
3. Work out one of the calls, doing exactly what this phrase says, and compare the outcome with both results.
A result is not correct if it breaks something that the description says (what is computed or counted, which items, which order, which format, a special case), or if it is wrong when you work out the call.
{open}

End with one line: "Correct: A", "Correct: B", "Correct: both" or "Correct: neither"."""


'''
sub("def compare_prompt(pair, order, rules):\n", FOCUS + "def compare_prompt(pair, order, rules):\n")
sub("    question = COMPARE.format(open=OPEN_WITH_RULES if rules else OPEN_POINTS)\n", '''    form = COMPARE if pair["row"]["task_id"] in OWN_WORDING else COMPARE_POINT
    question = form.format(open=OPEN_WITH_RULES if rules else OPEN_POINTS)
''')
(H / sys.argv[2]).write_text(s); print(len(s), "characters")
