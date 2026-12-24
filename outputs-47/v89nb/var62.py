"""E362: the judge sees the two shortest calls on which a rival differs from the present answer. When two rivals of a task return the same for these two calls, their comparisons are word for word the same, and only small differences of the other kinds of evidence decide between
them (seen in 14 of the 182 disputed exact test tasks and in 3 of the 59 labelled ones). Now the first two calls are taken that also tell the rival apart from the other rivals (or from as many as possible); where the usual calls already do so, nothing changes.
Usage: var62.py SOURCE OUT. Generative AI usage: written with Claude."""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / sys.argv[1]).read_text()
def sub(a, b, n=1):
    global s; assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
sub('''def compare_text(pair, order):
    """Description, function header and both results for the two shortest of the calls on which they differ."""
''', '''def telling(pair, calls):
    """Two of the calls on which the results of a pair differ (given from short to long): the two shortest ones, unless another
    rival of the task returns the same for both. Then the first two that tell this rival from the others, or from most of them."""
    results = json.loads(pair["key"])
    others = [json.loads(other["key"]) for other in TOGETHER[pair["row"]["task_id"]] if other["key"] != pair["key"]]
    same = lambda chosen: sum(all(answer_key([other[i]]) == answer_key([results[i]]) for i in chosen) for other in others)
    return min(itertools.combinations(calls, min(2, len(calls))), key=same)


def compare_text(pair, order):
    """Description, function header and both results for two of the calls on which they differ."""
''')
sub("    shown = sorted(sorted(length, key=lambda i: (length[i], i))[:2])\n", "    shown = sorted(telling(pair, sorted(length, key=lambda i: (length[i], i))))\n")
sub('CHOICES = run_compare("choose", "answers",', '''TOGETHER = {}  # task id -> its comparisons
for key, pair in PAIRS.items():
    TOGETHER.setdefault(key.split("|")[0], []).append(pair)
CHOICES = run_compare("choose", "answers",''')
if "import itertools" not in s: a = "\nimport json\n"; assert s.count(a) >= 1, "no place for the import"; s = s.replace(a, "\nimport itertools\nimport json\n", 1)
(H / sys.argv[2]).write_text(s); print(len(s), "characters")
