"""E413: the rule "named answers" gets its own text for the exact descriptions. The rule was written for the short sentences ("check whether ... is even or odd" returns 'Even' or 'Odd'): there the sentence only names the answers, and the capital letter is the author's habit. An exact description spells such words the way the function returns them (all precise descriptions of the test that quote their answer words do so), so for them the word is returned exactly as the sentence spells it.
Same text for every exact description; the short descriptions, the choice of the rules and all other steps stay as they are. Usage: var87.py SOURCE OUT (SOURCE = version 99). Written with Claude."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
def swap(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
swap('''def compare_head(pair, order, rules, most=2):
''', '''EXACT_RULES = {  # an exact description spells the answers the way the function returns them, a short one only names them
    "named answers": ("The sentence names the possible answers: the word that applies is returned as text, spelled exactly as in the "
                      "sentence, with the same capital and small letters.",
                      "\\"to return the size of a shirt, small below 40 and large from 40 on\\" returns 'small' or 'large'.")}


def rule_line(i, exact):
    name, rule, example = RULES[i]
    rule, example = EXACT_RULES.get(name, (rule, example)) if exact else (rule, example)
    return f"- {rule} Example: {example}"


def compare_head(pair, order, rules, most=2):
''')
swap('''                 + "\\n".join(f"- {RULES[i][1]} Example: {RULES[i][2]}" for i in rules))
''', '''                 + "\\n".join(rule_line(i, pair["row"]["task_id"] not in OWN_WORDING) for i in rules))
''')
Path(sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
