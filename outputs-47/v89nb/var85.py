"""E404: the slower looks (T with the chosen rules, TP with 12 examples of the collection) show up to four of the differing calls for a short description, like the quick comparison of E399 (var81.py/var83.py). Nothing else changes; the same for every short description. Used on top of the source of E396 + E399 (e396/src396j4s.py). Usage: var85.py SOURCE OUT. Written with Claude."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
def swap(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
swap('''def pick_prompt(pair, order, rules):
    question = compare_head(pair, order, rules) + (''', '''def pick_prompt(pair, order, rules):
    question = compare_head(pair, order, rules, 4 if pair["row"]["task_id"] in OWN_WORDING else 2) + (''')
swap("def precedent_prompt(key, pair, order):\n", "def precedent_prompt(key, pair, order, most=2):\n")
swap('''compare_head(pair, order, CHOSEN[key]) + "\\n\\n" + text}]''', '''compare_head(pair, order, CHOSEN[key], most) + "\\n\\n" + text}]''')
swap('''    text = precedent_prompt(key, PAIRS[key], order)[0]["content"]\n''', '''    text = precedent_prompt(key, PAIRS[key], order, 4)[0]["content"]\n''')
Path(sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
