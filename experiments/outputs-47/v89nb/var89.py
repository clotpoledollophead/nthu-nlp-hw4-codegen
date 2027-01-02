"""E420: the general rule "named order" gets its own text for exact descriptions, like "named answers" in E413. In the organisers' exact descriptions a list or tuple comes with its order ("in order", "sorted by", "preserving ..."), and the task text says that sets are returned sorted by the JSON text of their items. So a description that asks for distinct items and names no order describes a set. Shown for every exact description for which the model picks this rule; no task named.
Usage: var89.py SOURCE OUT (SOURCE = version 101). Written with Claude."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
def swap(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
swap('''"\\"to return the size of a shirt, small below 40 and large from 40 on\\" returns 'small' or 'large'.")}''',
     '''"\\"to return the size of a shirt, small below 40 and large from 40 on\\" returns 'small' or 'large'."),
    "named order": ("An exact description names the order of the items whenever a list or a tuple of them comes back (in order, sorted "
                    "by, preserving ...): it is followed exactly. If it asks for distinct items and names no order, the function "
                    "returns a set, and the items of a set are shown sorted by their text.",
                    "\\"to return the distinct remainders\\" returns a set; the remainders 9, 10 and 2 are shown as [10, 2, 9], because "
                    "the text '10' comes before '2', and '2' before '9'.")}''')
Path(sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
