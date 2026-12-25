"""Version 98 = version 97 plus step 9b (E390, ../v89nb/var77.py): for the exact descriptions that tell of steps, Qwen3.5-9B writes eight programs that try every step; if seven of them agree, their result is taken. Here the version number, the text cells and the list of saved answers follow.
Usage: make98.py -> nb98_src.py (from ../v97nb/nb97_src.py). Generative AI usage: written with Claude."""
import subprocess, sys; from pathlib import Path
H = Path(__file__).resolve().parent; OUT = H / "nb98_src.py"; subprocess.run([sys.executable, str(H.parent / "v89nb/var77.py"), "../v97nb/nb97_src.py", "../v98nb/nb98_src.py"], check=True); s = OUT.read_text()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
sub("# Code Generation (version 97: ", "# Code Generation (version 98: ")
sub("(it decides which ones do) it writes the steps down as a proof | 4 answers per pair |\n", "(it decides which ones do) it writes the steps down as a proof | 4 answers per pair |\n"
    "| 9b | Qwen3.5-9B, thinking mode | for the descriptions that tell of steps: writes programs that find the result by trying every step | 8 programs |\n")
sub("and for a short description every kind of evidence has to agree | final answer |", "and for a short description every kind of evidence has to agree; if at least 7 of the 8 programs of step 9b agree, their result is taken | final answer |")
sub('"by_steps_out.jsonl",\n', '"by_steps_out.jsonl",\n                    "every_step_think_out.jsonl",\n')
sub("For a short description the rival also needs the support of every kind of evidence, the slower look included.", "For a short description the rival also needs the support of every kind of evidence, the slower look included. At the end, where the programs of step 9b agree, their result is the answer.")
OUT.write_text(s); print("version 98:", len(s), "characters")
