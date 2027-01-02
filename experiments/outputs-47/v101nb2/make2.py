"""Version 101 with its second final file: nb101_src.py plus step 13 (step13.py), the names of the new answer files, and the total time printed at the end. Steps 1 to 12 stay word for word.
Usage: make2.py -> nb2_src.py. Generative AI usage: written with help from Claude."""
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H.parent / "v101nb/nb101_src.py").read_text()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
sub('"reverse_out.jsonl", "think_out.jsonl", "last_line_out.jsonl",\n                    "wording_out.json"]',
    '"reverse_out.jsonl", "think_out.jsonl", "last_line_out.jsonl",\n                    "exact_think_out.jsonl", "shorten_out.jsonl", "precedent_q35_think_out.jsonl",\n'
    '                    "precedent_last_line_out.jsonl", "order_rules_out.jsonl", "order_steps_out.jsonl",\n                    "order_think_out.jsonl",\n                    "wording_out.json"]')
last = 'print(f"Total time of this run: {(time.time() - NOTEBOOK_START) / 60:.1f} min")\n'; assert s.endswith(last); s = s[:-len(last)].rstrip("\n") + "\n\n" + (H / "step13.py").read_text()
(H / "nb2_src.py").write_text(s); print("nb2_src.py", len(s), "characters")
