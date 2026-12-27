"""Second round for the new rivals of E451 and E452 (short descriptions): version 101 plus at most four new results per task from the file in NEW_RIVALS ({"MODE|TASK": {"new": [[programs of one result], ...]}}, merge455.py). They get the same quick comparison as every other rival; the slower look is also asked for every new result that the quick comparison prefers,
although no program of Coder-7B returns it (P <= 0, so version 101's own rule can never choose it). One rule for all tasks, no task named. Usage: make_src455.py -> src455.py. Generative AI usage: written with help from Claude."""
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H.parent / "v101nb/nb101_src.py").read_text()
def swap(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
swap('''NAME_CODES = {}  # task id -> programs for the header with neutral names (step 8c)
''', '''NAME_CODES = {}  # task id -> programs for the header with neutral names (step 8c)
NEW_RIVALS, FRESH = {}, {}  # task id -> [programs of one new result, ...]; task id -> keys of the new results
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
        if key != answer and key not in keys and added < 4:
            keys.append(key)
            first.setdefault(key, results[0][1])
            programs.setdefault(key, [code for code, outputs in results if answer_key(outputs) == key])
            FRESH.setdefault(tid, set()).add(key)
            added += 1
    return [(key, first[key]) for key in keys], programs
''')
swap('''EXACT_ROWS = [row for row in TEST if row["task_id"] not in OWN_WORDING]
''', '''EXACT_ROWS = [row for row in TEST if row["task_id"] not in OWN_WORDING]
for row in OWN_ROWS:
    if row["task_id"] in FROM_FILE:
        NEW_RIVALS[row["task_id"]] = FROM_FILE[row["task_id"]]["new"]
''')
swap('''CLOSE = [key for key in PAIRS if possible(key) and evidence(key) >= math.log(1 / 9)]
''', '''CLOSE = [key for key in PAIRS if possible(key) and evidence(key) >= math.log(1 / 9)]
CLOSE += [key for key in PAIRS if key not in CLOSE and PAIRS[key]["key"] in FRESH.get(key.split("|")[0], ()) and SIGNALS[key][0] > 0]
''')
(H / "src455.py").write_text(s); print("src455.py", len(s))
