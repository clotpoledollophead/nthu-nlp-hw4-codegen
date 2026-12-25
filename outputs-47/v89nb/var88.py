"""E414: a last check of the yes/no answers in step 12. Whoever writes the calls for a yes/no function tries both outcomes (all 17 yes/no functions of train and dev), so an answer that says the same yes or no for every call gives way to the most supported rival that contains both values. General rule about the results, no parameter, no task named; the same kind of check as the one that leaves out results that are None for every call.
Usage: var88.py SOURCE OUT (SOURCE = version 100). Written with Claude."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
def swap(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
swap('''EVIDENCE = {key: decision(key) for key in PAIRS if possible(key)}
''', '''def yes_no(outputs):
    return bool(outputs) and all(isinstance(value, bool) for value in outputs)


def both_outcomes(row, outputs):
    """A yes/no answer that is the same for every call gives way to the most supported result that contains both values, if
    there is one."""
    if not yes_no(outputs) or len(outputs) < 2 or len(set(outputs)) == 2:
        return outputs
    others = [FINAL[row["task_id"]][1]] + [found for _, found in rivals(row)[0]]
    return next((found for found in others if yes_no(found) and len(set(found)) == 2), outputs)


EVIDENCE = {key: decision(key) for key in PAIRS if possible(key)}
''')
swap('''        ANSWERS[tid] = outputs
        changed += [tid] * (tid not in changed)
print(f"Step 12 replaced''', '''        ANSWERS[tid] = outputs
        changed += [tid] * (tid not in changed)
for row in TEST:  # a yes/no function is tested with both outcomes
    tid, outputs = row["task_id"], both_outcomes(row, ANSWERS[row["task_id"]])
    if outputs is not ANSWERS[tid]:
        print(f"{tid}: the same yes or no for every call, replaced by the best supported result that contains both")
        ANSWERS[tid] = outputs
        changed += [tid] * (tid not in changed)
print(f"Step 12 replaced''')
Path(sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
