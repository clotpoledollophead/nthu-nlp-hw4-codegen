"""E440: step 8b (results worked out by hand) also for the exact descriptions on which all programs agree. Everything else is version 101. These tasks have no rival, so all their calls are shown (three to five) instead of the telling ones. A result that at least two of the eight answers by hand
give in full and that a program returns becomes a rival; the comparison, the reverse test and the slower look all have to support it (rule of E320, flag "agreed" in score89.py). No task named, the same text for every task. Usage: make_src440.py -> src440.py. Generative AI usage: written with help from Claude."""
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H.parent / "v101nb/nb101_src.py").read_text()
def swap(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
swap('''HAND_CALLS = {tid: telling_calls(FINAL[tid][1], pairs) for tid, pairs in DISPUTED.items()}
''', '''HAND_CALLS = {tid: telling_calls(FINAL[tid][1], pairs) for tid, pairs in DISPUTED.items()}
AGREED = {row["task_id"]: row for row in EXACT_ROWS if FINAL[row["task_id"]][1] and row["task_id"] not in DISPUTED and len(row["inputs"]) <= 5}
print(f"{len(AGREED)} exact descriptions on which all programs agree")
for tid, row in AGREED.items():
    DISPUTED[tid], HAND_CALLS[tid] = [{"row": row}], list(range(len(row["inputs"])))
''')
swap('''print(f"{len(NEW_BY_HAND)} results by hand that no program returns, for {len({key.split('|')[0] for key in NEW_BY_HAND})} tasks")
''', '''print(f"{len(NEW_BY_HAND)} results by hand that no program returns, for {len({key.split('|')[0] for key in NEW_BY_HAND})} tasks")
print("of them on which all programs agree:", {key: repr(values)[:200] for key, (row, values) in NEW_BY_HAND.items() if key.split("|")[0] in AGREED})
''')
(H / "src440.py").write_text(s); print(len(s))
