"""Version 96 = version 95 with the author question (E333) as one more kind of evidence for the short descriptions. The code change is ../v89nb/var74.py (the rule that ../e369/choose369.py chose on the practice set and the labelled tasks is given as options); here the version number, the list of saved answers and the text cells follow.
Usage: make96.py LIMIT agree|sum [T] -> nb96_src.py; text96.json: AUTHOR_TEXT (step 11b), ROW (its line in the table of steps), DECIDE (end of the text of step 12), HOURS. Generative AI usage: written with Claude."""
import json, subprocess, sys; from pathlib import Path
H = Path(__file__).resolve().parent; T = json.load(open(H / "text96.json")); subprocess.run([sys.executable, str(H.parent / "v89nb/var74.py"), "../v95nb/nb95_src.py", "../v96nb/nb96_src.py", *sys.argv[1:]], check=True); OUT = H / "nb96_src.py"; s = OUT.read_text()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
sub("# Code Generation (version 95: ", "# Code Generation (version 96: ")
sub("@@AUTHOR_TEXT@@", T["AUTHOR_TEXT"])
sub("| 12 | – | adds the evidence as log-odds,", T["ROW"] + "\n| 12 | – | adds the evidence as log-odds,")
sub('"think_out.jsonl", "last_line_out.jsonl",\n', '"think_out.jsonl", "last_line_out.jsonl",\n                    "author_out.jsonl",\n')
for a, b in T["DECIDE"]: sub(a, b)
sub("the full generation takes about 13 hours on two GPUs", f"the full generation takes about {T['HOURS']} hours on two GPUs")
OUT.write_text(s); print("version 96:", len(s), "characters")
