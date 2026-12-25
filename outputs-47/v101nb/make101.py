"""Version 101 = version 100 plus a last check of the yes/no answers in step 12 (E414, ../v89nb/var88.py). Here the version number and the text cells follow.
Usage: make101.py -> nb101_src.py (from ../v100nb/nb100_src.py). Generative AI usage: written with Claude."""
import os, subprocess, sys; from pathlib import Path
H = Path(__file__).resolve().parent; OUT = H / os.environ.get("OUT101", "nb101_src.py"); subprocess.run([sys.executable, str(H.parent / "v89nb/var88.py"), str(H.parent / "v100nb/nb100_src.py"), str(OUT)], check=True); s = OUT.read_text()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
sub("# Code Generation (version 100: ", "# Code Generation (version 101: ")
sub("if at least 7 of the 8 programs of step 9b agree, their result is taken | final answer |",
    "if at least 7 of the 8 programs of step 9b agree, their result is taken; a yes/no answer that is the same for every call gives way to a result that contains both | final answer |")
sub("At the end, where the programs of step 9b agree, their result is the answer.\n",
    "At the end, where the programs of step 9b agree, their result is the answer.\n\n"
    "The last check looks at the yes/no answers. Whoever writes the calls for a yes/no function tries both outcomes: all 17 yes/no functions of the train and dev tasks return True for some of their calls and False for others. "
    "For these tasks our programs also gave results that say the same yes or no for every call, and all of them were wrong (7 results with the original descriptions, 3 with the rewritten ones). "
    "So an answer of this kind is replaced by the most supported other result that contains both values. If there is none, it stays. Like the rule that leaves out results that are None for every call, this only looks at the results and is the same for every task.\n")
OUT.write_text(s); print("version 101:", len(s), "characters")
