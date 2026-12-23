"""nb85_src.py -> nb86_src.py: the backup for the second final submission. Only the better of the two picks counts, so the backup differs in one point only, the least certain one: it does
not explain "camel case" (task 411 becomes "androidTv" instead of "AndroidTv"). No public score is used. Written with Claude."""
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / "nb85_src.py").read_text()
def cut(start, end):
    global s
    assert s.count(start) == 1, start; i = s.index(start); j = s.index(end, i + len(start)); s = s[:i] + s[j:]
cut('    (r"\\bto (?:an? |the )?camel', '    (r"\\bhas all k elements\\b"')
assert "UpperCamelCase" not in s and "agreed = reasoning_agreement(row)" in s; (H / "nb86_src.py").write_text(s); print("nb86_src.py written; wording fixes:", s.count("\n    (r\""))
