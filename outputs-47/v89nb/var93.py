"""E429 (and later forms of E430): more prompt forms for the short descriptions. Coder-7B's continuations after solved tasks (E426: header, page, middle; read from the file in the variable EXTRA_FORMS, {"MODE|TASK": [[programs of one form], ...]}) become part of the plain evidence of step 9,
and a result that these forms return in a tenth of their programs, or more often than the answer of step 6, becomes a rival too (at most two per task). Everything else stays: a rival still needs the comparison, the completions and the slower look on its side. One rule for all short descriptions; no task named.
Usage: var93.py SOURCE OUT (SOURCE = version 101). Written with Claude."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
def swap(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
swap('''        RECALLED[row["task_id"]].append([recalled_program(form, row, text) for text in records[row["task_id"]]["texts"]])
''', '''        RECALLED[row["task_id"]].append([recalled_program(form, row, text) for text in records[row["task_id"]]["texts"]])
EXTRA_FORMS = json.loads(Path(os.environ["EXTRA_FORMS"]).read_text())
TASK_SET = Path(os.environ["HW4_OUTPUT_DIR"]).name.split("_")[1]
SHOWN_FORMS = {tid: EXTRA_FORMS.get(f"{TASK_SET}|{tid}", []) for tid in RECALLED}
for tid in RECALLED:
    RECALLED[tid] += SHOWN_FORMS[tid]
''')
swap('''             if share >= 0.1 and key != answer and key not in keys][:2]
    return [(key, first[key]) for key in keys], programs
''', '''             if share >= 0.1 and key != answer and key not in keys][:2]
    mean, found, written = Counter(), {}, {}  # short descriptions: results of the forms that show solved tasks
    for codes in SHOWN_FORMS.get(tid, []):
        results = run_codes(row, codes)
        for key, share in shares(results).items():
            mean[key] += share / len(SHOWN_FORMS[tid])
        for code, outputs in zip(codes, results):
            if outputs and not all_none(outputs):
                found.setdefault(answer_key(outputs), outputs)
                written.setdefault(answer_key(outputs), []).append(code)
    for key in [key for key, share in mean.most_common() if (share >= 0.1 or share > mean[answer]) and key != answer and key not in keys][:2]:
        keys.append(key)
        first.setdefault(key, found[key])
        programs.setdefault(key, written[key])
    return [(key, first[key]) for key in keys], programs
''')
Path(sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
