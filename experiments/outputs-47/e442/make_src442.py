"""E442 and E448, second stage: version 101 plus new rivals from programs that were written after solved tasks. The file in the variable NEW_RIVALS says for every task which results are new and which programs return them, and the shares of all results in the new forms: {"MODE|TASK": {"groups": [{result: share}, ...], "new": [[programs of one result], ...]}} (prep442.py, prep448.py).
exact: exact descriptions; at most three more rivals per task, also for tasks on which all programs of steps 1 to 8c agree (AGREED: there the comparison, the reverse test and the slower look all have to support the new result, see score89.py). The slower look is also asked where only the plain evidence with the new forms makes a comparison close.
short: short descriptions; at most two more rivals per task; the plain evidence is the mean of its old value and the new groups. One rule for all tasks, no task named. Usage: make_src442.py exact|short OUT. Generative AI usage: written with help from Claude."""
import sys
from pathlib import Path
KIND, OUT = sys.argv[1:]; H = Path(__file__).resolve().parent; s = (H.parent / "v101nb/nb101_src.py").read_text(); EXACT = KIND == "exact"; assert KIND in ("exact", "short")
def swap(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
swap('''NAME_CODES = {}  # task id -> programs for the header with neutral names (step 8c)
''', '''NAME_CODES = {}  # task id -> programs for the header with neutral names (step 8c)
NEW_RIVALS = {}  # task id -> [programs of one new result, ...]
NEW_GROUPS = {}  # task id -> [{result: share}, ...] in the new forms
TASK_SET = Path(os.environ["HW4_OUTPUT_DIR"]).name.split("_")[1]
FROM_FILE = {i.split("|")[1]: found for i, found in json.loads(Path(os.environ["NEW_RIVALS"]).read_text()).items() if i.split("|")[0] == TASK_SET}
''')
swap('''             if share >= 0.1 and key != answer and key not in keys][:2]
    return [(key, first[key]) for key in keys], programs
''', '''             if share >= 0.1 and key != answer and key not in keys][:2]
    added = 0
    for codes in NEW_RIVALS.get(tid, []):
        results = [(code, outputs) for code, outputs in zip(codes, run_codes(row, codes)) if outputs and not all_none(outputs)]
        key = answer_key(results[0][1]) if results else answer
        if key != answer and key not in keys and added < ''' + ("3" if EXACT else "2") + ''':
            keys.append(key)
            first.setdefault(key, results[0][1])
            programs.setdefault(key, [code for code, outputs in results if answer_key(outputs) == key])
            added += 1
    return [(key, first[key]) for key in keys], programs
''')
if EXACT:
    swap('''print(f"{sum(map(len, NAME_CODES.values()))} programs for {len(NAME_CODES)} neutral headers: {len(PAIRS) - before} more comparisons")
''', '''print(f"{sum(map(len, NAME_CODES.values()))} programs for {len(NAME_CODES)} neutral headers: {len(PAIRS) - before} more comparisons")
for row in EXACT_ROWS:
    if row["task_id"] in FROM_FILE:
        NEW_RIVALS[row["task_id"]], NEW_GROUPS[row["task_id"]] = FROM_FILE[row["task_id"]]["new"], FROM_FILE[row["task_id"]]["groups"]
before, had = len(PAIRS), {key.split("|")[0] for key in PAIRS}
PAIRS = {**SHORT_PAIRS, **all_pairs(EXACT_ROWS)}
AGREED = {key.split("|")[0] for key in PAIRS} - had
print(f"new results for {len(NEW_RIVALS)} exact descriptions: {len(PAIRS) - before} more comparisons, {len(AGREED)} tasks without a rival before")
''')
    swap('''CLOSE = [key for key in PAIRS if possible(key) and evidence(key) >= math.log(1 / 9)]
''', '''

def with_new_forms(key):
    """The evidence with the plain completions as the mean of the old form and the new ones."""
    tid, pair = key.split("|")[0], PAIRS[key]
    if tid not in NEW_GROUPS:
        return -math.inf
    compared, plain, *others = SIGNALS[key]
    answer = answer_key(FINAL[tid][1])
    more = [found.get(pair["key"], 0) - found.get(answer, 0) for found in NEW_GROUPS[tid]]
    return sum(map(log_odds, [compared, (plain + sum(more)) / (1 + len(more)), *others]))


CLOSE = [key for key in PAIRS if possible(key) and max(evidence(key), with_new_forms(key)) >= math.log(1 / 9)]
''')
else:
    swap('''EXACT_ROWS = [row for row in TEST if row["task_id"] not in OWN_WORDING]
''', '''EXACT_ROWS = [row for row in TEST if row["task_id"] not in OWN_WORDING]
for row in OWN_ROWS:
    if row["task_id"] in FROM_FILE:
        NEW_RIVALS[row["task_id"]], NEW_GROUPS[row["task_id"]] = FROM_FILE[row["task_id"]]["new"], FROM_FILE[row["task_id"]]["groups"]
''')
    swap('''    found = [sum(judged) / len(judged), sum(plain) / len(plain)]
''', '''    groups = NEW_GROUPS.get(tid, [])  # the old six forms are one group
    plain = [sum(plain) / len(plain)] + [group.get(pair["key"], 0) - group.get(answer_key(FINAL[tid][1]), 0) for group in groups]
    found = [sum(judged) / len(judged), sum(plain) / len(plain)]
''')
Path(OUT).write_text(s); print(OUT, len(s))
