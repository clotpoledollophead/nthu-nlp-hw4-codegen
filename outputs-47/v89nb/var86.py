"""E406: the judge also sees up to four of the differing calls when it chooses the rules (step 9), only for the short descriptions; up to now two. The comparison itself already sees up to four (var83.py). The questions stay as they are; the same for every task.
Usage: var86.py SOURCE OUT (SOURCE with var83.py). Written with Claude."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
def swap(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
swap('''    return [{"role": "user", "content": compare_text(pair, order) + "\\n\\n" + CHOOSE.format(rules=rules)}]
''', '''    most = 4 if pair["row"]["task_id"] in OWN_WORDING else 2
    return [{"role": "user", "content": compare_text(pair, order, most) + "\\n\\n" + CHOOSE.format(rules=rules)}]
''')
Path(sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
