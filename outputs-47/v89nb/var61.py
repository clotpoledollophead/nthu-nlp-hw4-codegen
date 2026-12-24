"""E350, use (a'), as a version of the notebook source: every comparison is read only with the rules that were chosen for it; without rules only if none was chosen. So far this holds for the short descriptions; the exact ones are also read without rules and both readings are averaged.
With the explanation of var26.py in the prompt the reading without rules has become worse (reading list: 0.878 -> 0.824), the one with rules better (0.863 -> 0.967). It also halves the questions of steps 9 and 11 for the exact descriptions.
Apply after var26.py (and var60.py). Usage: var61.py SOURCE OUT. Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
sub('''                                                    for key, pair in PAIRS.items() for order in ORDERS2
                                                    if not CHOSEN[key] or key.split("|")[0] not in OWN_WORDING})
''', '''                                                    for key, pair in PAIRS.items() if not CHOSEN[key] for order in ORDERS2})
''')
sub('''    """The rules that go into the prompts of a pair: the chosen ones and, for an exact description, also none."""
    if not CHOSEN[key]:
        return [[]]
    return [CHOSEN[key]] if key.split("|")[0] in OWN_WORDING else [CHOSEN[key], []]
''', '''    """The rules that go into the prompts of a pair: only the chosen ones (none, if none was chosen)."""
    return [CHOSEN[key]]
''')
sub("- the comparison (step 9). For the exact descriptions the comparisons with and without rules are averaged first. The descriptions in the collection's own wording leave the conventions open, so there the comparison with rules counts alone (without rules if none was chosen);",
    "- the comparison (step 9), read with the chosen rules (without rules if none was chosen);")
sub("Both orders are asked twice, the exact descriptions again with and without the chosen rules.", "Both orders are asked twice.")
(H / sys.argv[2]).write_text(s); print(len(s), "characters")
