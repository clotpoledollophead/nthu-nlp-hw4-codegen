"""E326: the judge learns how the exact descriptions were written. Its texts show two repeated misreadings: a call whose argument is not of the kind that the sentence names first counts as a mistake of the caller, so the phrase that covers this very
case is not applied; and the names of the function and its parameters are believed more than the sentence. The facts below are the same for every exact description. They stand in the comparisons (step 9) and in the slower look (step 11).
Usage: var26.py SOURCE OUT [both]    both: the comparisons are asked with and without the facts and averaged. Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
FACTS = '''FACTS = """About this description: its author had the finished program at hand and put into one sentence what the program returns. So every phrase stands for something that the program really does, also a phrase that looks odd, unnecessary or contradictory. The calls are ordinary calls of this program, none of them is a mistake: if an argument is not of the kind that the sentence speaks of first, look for the phrase that covers this case. The program takes every argument as it is given, even if its value does not fit its meaning. The names of the function and of its parameters are older than the sentence and can be wrong: where a name and the sentence disagree, the sentence counts."""


'''
sub("def compare_head(pair, order, rules):\n", FACTS + "def compare_head(pair, order, rules):\n")
sub('''        text += "\\n\\n" + NOTE
    if rules:
''', '''        text += "\\n\\n" + NOTE
    if pair["row"]["task_id"] not in OWN_WORDING:
        text += "\\n\\n" + FACTS
    if rules:
''')
(H / sys.argv[2]).write_text(s); print(len(s), "characters")
