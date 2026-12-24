"""E291: variants of the notebook source for the rules of step 9. cache/nb89_src_ex.py: rule examples whose values also stand in a call of a test task get other values, apart from everyday short lists such as [1, 2, 3] (the example of "add a collection" used the very
numbers of test task 106, from its sister task in train); cache/nb89_src_two.py: the same, and for exact descriptions the rules are also chosen from the description alone (without the results); the comparison sees the
union (at most three). Usage: var91.py. Written with Claude."""
from pathlib import Path
import re
H = Path(__file__).resolve().parent; s = (H / "nb89_src.py").read_text()
i, j = s.index("RULES = ["), s.index("\n]\n", s.index("RULES = [")); rules = s[i:j]
def example(name, text):
    """Replace the example (last string of the entry)."""
    global rules; a = rules.index(f'    ("{name}",'); b = rules.find('\n    ("', a + 5); b = len(rules) if b < 0 else b; e = rules[a:b]; ns = {}; exec("E = [" + e.strip() + "]", ns); n, r, x = ns["E"][0]
    k = max(e.rfind('.",\n     "'), e.rfind('.",\n     \'')); assert k > 0, name; new = e[:k + 3] + "\n     " + repr(text) + ")," ; ns = {}; exec("E = [" + new.strip() + "]", ns); assert ns["E"][0] == (n, r, text), name
    rules = rules[:a] + new + rules[b:]; print(f"{name}\n   old: {x}\n   new: {text}")
example("changed copy", "\"interchange the first and last element\" of [7, 5, 6, 8, 8] gives [8, 5, 6, 8, 7]; \"move all zeroes to the end\" keeps the order of the others.")
example("add a collection", "adding the tuple ('x', 'y') to the list ['a', 'b', 'c'] gives ['a', 'b', 'c', 'x', 'y'], not ['a', 'b', 'c', ('x', 'y')].")
example("position by position", "the element-wise modulo of (11, 9, 13) and (4, 5, 6) is (3, 4, 1); adding [(1, 6), (2, 9)] and [(8, 2), (3, 7)] position by position gives [(9, 8), (5, 16)].")
example("pairs", "[3, 3, 3, 3] has 6 pairs with the sum 6.")
example("any choice", "\"check if one number divides another\" is True for (7, 21) and also for (21, 7).")
example("neighbours", "the consecutive pairs of [6, 31, 8, 27] are (6, 31), (31, 8), (8, 27).")
example("n-th column", "column 2 of the rows ('a', 'b', 'c') and ('p', 'q', 'r') is 'c' and 'r'.")
example("until nothing is left", "taking the smallest item out of [9, 4, 6] again and again gives 4, 6, 9.")
example("named order", "\"sorted by the second value, from high to low\" of [('p', 4), ('q', 9)] gives [('q', 9), ('p', 4)].")
s = s[:i] + rules + s[j:]; (H / "cache/nb89_src_ex.py").write_text(s)
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
sub('''CHOSEN = {key: chosen_rules(CHOICES, key) for key in PAIRS}
''', '''CHOOSE_TEXT = """In this collection of descriptions some phrases have a fixed meaning. These are the rules:

{rules}

Go through the description phrase by phrase. Which of these rules say how one of its phrases is meant? A rule counts only if the description contains such a phrase. Quote the phrase for every rule that you name.
Name at most two rules, first the one whose meaning is most easily missed.

End with one line in the form
Rules: 4, 12
or, if none of the rules fits a phrase of this description,
Rules: none"""


def text_prompt(row, order):
    """The rules are chosen from the description and the calls alone, before any result is known."""
    rules = "\\n".join(f"{n}. {RULES[i][0].capitalize()}: {RULES[i][1]}" for n, i in enumerate(rule_order(order), 1))
    calls = "\\n".join(short(call) for call in call_texts(row)[:5])
    return [{"role": "user", "content": f"{row['prompt'].rstrip()}\\n\\nIt will be called like this (results not shown):\\n{calls}\\n\\n"
                                        + CHOOSE_TEXT.format(rules=rules)}]


EXACT_ROWS = {key.split("|")[0]: pair["row"] for key, pair in PAIRS.items() if key.split("|")[0] not in OWN_WORDING}
TEXT_CHOICES = run_compare("choose_text", "answers", {f"{tid}|{order}": text_prompt(row, order)
                                                      for tid, row in EXACT_ROWS.items() for order in ORDERS2})
CHOSEN = {}
for key in PAIRS:
    tid = key.split("|")[0]
    named = chosen_rules(CHOICES, key) + (chosen_rules(TEXT_CHOICES, tid) if tid in EXACT_ROWS else [])
    CHOSEN[key] = list(dict.fromkeys(named))[:3]
''')
(H / "cache/nb89_src_two.py").write_text(s); print(len(s), "characters")
