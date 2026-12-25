"""Version 100 = version 99 plus a second text of the rule "named answers" for the exact descriptions (E413, ../v89nb/var87.py). Here the version number and the text cells follow.
Usage: make100.py -> nb100_src.py (from ../v99nb/nb99_src.py). Generative AI usage: written with Claude."""
import os, subprocess, sys; from pathlib import Path
H = Path(__file__).resolve().parent; OUT = H / os.environ.get("OUT100", "nb100_src.py"); subprocess.run([sys.executable, str(H.parent / "v89nb/var87.py"), str(H.parent / "v99nb/nb99_src.py"), str(OUT)], check=True); s = OUT.read_text()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
sub("# Code Generation (version 99: ", "# Code Generation (version 100: ")
sub("and a name that disagrees with the sentence does not count. This text is the same for every exact description.",
    "and a name that disagrees with the sentence does not count. This text is the same for every exact description. For the same reason the rule for named answers has a second text for them: a short sentence only names the answers (\"even or odd\"), and there the usual capital first letter is assumed, but an exact description spells such words as the function returns them, so the word is returned exactly as the sentence spells it.")
OUT.write_text(s); print("version 100:", len(s), "characters")
