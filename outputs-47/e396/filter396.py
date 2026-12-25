"""E396, only for the test of the idea, not for a notebook: the slower looks are asked for the comparisons on a list only (env ASK396: file with, for each set, the pairs [task, other result]); without a list every close comparison is asked. Usage: filter396.py SOURCE OUT. Written with Claude."""
import sys
from pathlib import Path
s = Path(sys.argv[1]).read_text()
a = 'SHOT_CLOSE = [key for key in PAIRS if key.split("|")[0] in OWN_WORDING and evidence(key) >= math.log(1 / 9)]\n'; b = "CLOSE = [key for key in PAIRS if evidence(key) >= math.log(1 / 9)]\n"
assert s.count(a) == 1 and s.count("\n" + b) == 1
f = '''ASK396 = json.loads(Path(os.environ["ASK396"]).read_text()).get(__import__("sys").argv[1]) if os.environ.get("ASK396") else None
on_list = lambda key: ASK396 is None or key.split("|")[0] not in OWN_WORDING or [key.split("|")[0], PAIRS[key]["key"]] in ASK396
'''
s = s.replace(a, f + a.replace(")]\n", ") and on_list(key)]\n")).replace("\n" + b, "\n" + b.replace(")]\n", ") and on_list(key)]\n")); Path(sys.argv[2]).write_text(s); print(sys.argv[2], len(s), "characters")
