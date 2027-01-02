"""Version 95 = version 94 with the parts that have passed their rules after it. The changes themselves are those of ../v94nb/make94.py (the change scripts that were tested); here only the version number is different.
lastline: E366, a slower look that stops before its last line gets "Answer:" added to its own text and its vote is read from the next word (passed 12-25 05:18; takes the place of version 94's "undecided").
again: E363, the closest decisions are asked once more (its rule was not met on 12-25 10:00, so it is not used).
forms: E368 + E370, rule (2b): for the short descriptions the share of a result in the plain completions is the mean over six prompt forms (../v89nb/var72.py).
Usage: make95.py PART [PART ...] -> nb95_src.py (without names: facts chosen names telling lastline forms). Generative AI usage: written with Claude."""
import os, subprocess, sys; from pathlib import Path
H = Path(__file__).resolve().parent; PARTS = sys.argv[1:] or ["facts", "chosen", "names", "telling", "lastline", "forms"]
subprocess.run([sys.executable, str(H.parent / "v94nb/make94.py"), *[p for p in PARTS if p != "forms"]], env={**os.environ, "OUT94": "../v95nb/nb95_src.py"}, check=True)
OUT = H / "nb95_src.py"
if "forms" in PARTS: subprocess.run([sys.executable, str(H.parent / "v89nb/var72.py"), "../v95nb/nb95_src.py", "../v95nb/nb95_src.py"], check=True)
s = OUT.read_text()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
sub("# Code Generation (version 94: ", "# Code Generation (version 95: ")
if "forms" in PARTS:  # the text cells and the list of saved answers
    sub("(for the short descriptions the other two models do so too, but only to propose results) | 40 programs |", "(for the short descriptions the other two models do so too, but only to propose results); for the short descriptions also five other beginnings without solved examples, only as evidence | 40 programs, 6 x 40 for a short description |")
    sub("(step 8): the difference of the two results' shares;", "(step 8): the difference of the two results' shares, for a short description the mean over its six forms;")
    sub('                    "plain_qwen3_out.jsonl",\n', '                    "plain_qwen3_out.jsonl", "plain_header_out.jsonl", "plain_page_out.jsonl",\n                    "plain_recite_out.jsonl", "plain_middle_out.jsonl", "plain_cpp_out.jsonl",\n')
    sub("the full generation takes about 11 hours on two GPUs", "the full generation takes about 13 hours on two GPUs")  # measured: 181.6 minutes for 577 tasks, so 81 for 256, and five starts of the worker
OUT.write_text(s); print("version 95:", len(s), "characters")
