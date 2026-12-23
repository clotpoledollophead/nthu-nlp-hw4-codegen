"""nb85_src.py -> nb87_src.py: every hand-written change of a task description is gone (user's rules, 12-23: the test descriptions may not be changed by hand, nothing may be aimed at
one task). This first part only removes `clarify`, its list and the texts about it; the general steps that pass their tests are added below it. Every replacement must match exactly
once. Written with Claude."""
import re
from pathlib import Path
H = Path(__file__).resolve().parent; s = (H.parent / "v85nb/nb85_src.py").read_text()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def cut(start, end, new=""):
    global s
    assert s.count(start) == 1, (s.count(start), start[:80]); i = s.index(start); j = s.index(end, i + len(start)); s = s[:i] + new + s[j:]
rep("# Code Generation (version 85: Coder-7B + Qwen3-8B + Qwen3.5-9B)", "# Code Generation (version 87: Coder-7B + Qwen3-8B + Qwen3.5-9B)")
rep("(pipeline code, prompts, wording fixes and report)", "(pipeline code, prompts and report)")
cut("**Wording fixes.** Some descriptions contain a phrase", "# %%\nARGUMENT_LIST", "The task descriptions are used exactly as they come in the data files. No text of ours is written for a single task.\n\n")
cut('ARGUMENT_LIST = r"', 'SYSTEM = ("Return only concise Python source.')
for word in ("clarify", "WORDING_FIXES", "ARGUMENT_LIST", "eworded", "wording fix"): assert word not in s, word
if __name__ == "__main__": (H / "nb87_base_src.py").write_text(s); compile(re.sub(r"(?m)^# %% \[markdown\]\n(?:(?!# %%).*\n?)*", "", s), "nb87", "exec"); print("written", len(s.splitlines()), "lines")
