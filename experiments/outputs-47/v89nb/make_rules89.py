"""Writes the rule cards of E268 as a readable Python literal (rules89.txt) for the notebook step. Written with Claude."""
import os, sys, textwrap; sys.argv = ["x", "none"]; HR89 = os.path.dirname(os.path.abspath(__file__)); O_ = os.path.dirname(HR89); os.chdir(O_ + "/e268"); sys.path.insert(0, O_ + "/e268")
from choose268 import *
def literal(text, indent, width=112):
    """A string literal, wrapped over several lines if needed."""
    q = json.dumps(text, ensure_ascii=False)[1:-1]; parts = textwrap.wrap(q, width - indent - 2, drop_whitespace=False, break_long_words=False, break_on_hyphens=False)
    fixed = []
    for p in parts:  # never cut an escape sequence in two
        if fixed and fixed[-1].endswith("\\") and not fixed[-1].endswith("\\\\"): fixed[-1] = fixed[-1][:-1]; p = "\\" + p
        fixed.append(p)
    return ("\n" + " " * indent).join(f'"{p}"' for p in fixed)
out = ["RULES = [  # (name, rule, example from another task)"]
for n, s, e in C6: out.append(f'    ("{n}",\n     {literal(s, 5)},\n     {literal(e, 5)}),')
text = "\n".join(out) + "\n]\n"; ns = {}; exec(text, ns); assert [tuple(x) for x in ns["RULES"]] == [tuple(x) for x in C6]; open(f"{HR89}/rules89.txt", "w").write(text); print(len(C6), "rules,", len(text), "characters,", max(map(len, text.splitlines())), "longest line")
