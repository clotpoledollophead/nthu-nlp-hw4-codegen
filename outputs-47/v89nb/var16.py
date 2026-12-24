"""E316: only rules that serve a kind of task. Drops the prompted rules that version 89 chose for fewer than three different test tasks (counted from cache/comp_test_v.json), so that no rule of the list is made for one test case.
The count is the only criterion; no answer is looked at. Usage: var16.py [SRC] [OUT] -> cache/nb89_src_gen.py. Written with Claude."""
import json, re, sys; from collections import defaultdict; from pathlib import Path
H = Path(__file__).resolve().parent; s = (H / (sys.argv[1] if len(sys.argv) > 1 else "nb89_src.py")).read_text(); out = H / (sys.argv[2] if len(sys.argv) > 2 else "cache/nb89_src_gen.py"); LEAST = 3
base = (H / "nb89_src.py").read_text(); i = base.index("RULES = ["); ns = {}; exec(base[i:base.index("\n]\n", i) + 3], ns); R = ns["RULES"]
used = defaultdict(set)
for k, c in json.load(open(H / "cache/comp_test_v.json")).items():
    for r in c["chosen"] or []: used[R[r][0]].add(k.split("|")[0])
drop = [n for n, _, _ in R if len(used[n]) < LEAST]; i = s.index("RULES = ["); j = s.index("\n]\n", i); block = s[i:j]
for n in drop:
    a = block.index(f'\n    ("{n}",'); b = block.find('\n    ("', a + 5); block = block[:a] + (block[b:] if b > 0 else "")
s = s[:i] + block + s[j:]; ns = {}; exec(s[i:s.index("\n]\n", i) + 3], ns); left = ns["RULES"]
assert [x[:2] for x in R if x[0] not in drop] == [x[:2] for x in left];  # the examples may be the new ones of var91.py
out.write_text(s); print(len(R), "rules ->", len(left), "| dropped:", ", ".join(f"{n} ({len(used[n])})" for n in drop), "| fewest uses left:", sorted((len(used[n]), n) for n, _, _ in left)[:4])
