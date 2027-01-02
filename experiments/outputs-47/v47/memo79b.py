"""Idea F, test: exact repeats and MBPP code style as a sign of a memorised reference (131 labelled tasks x 16 samples). Written with Claude."""
import json, re
from collections import Counter, defaultdict
M = json.load(open("../v78/memo79.json")); body = lambda c: re.sub(r"\s+", " ", re.sub(r"#.*", "", c)).strip()
STYLE = {"semicolon": r";\s*$", "tab": r"^\t", "space before colon": r"\s:\s*$", "space in brackets": r"\(\s\w|\w\s\)|\[\s\w", "space before (": r"\w\s\((?!.*\bin\b)", "no space round =": r"^\s*\w+=\S", "camelCase name": r"\b[a-z]+[A-Z]\w*\s*=[^=]",
         "carriage return": r"\r", "return (..)": r"return\s*\(.*\)\s*;?$", "== True/False": r"==\s*(?:True|False)", "result/res var": r"^\s*(?:res|result|temp|ans|count|sum)\s*=", "import inside": r"^\s*(?:from|import) "}
def feats(c): return {n: bool(re.search(p, c, re.M)) for n, p in STYLE.items()}
def mode(items):
    c, first = Counter(), {}
    for i, (k, w) in enumerate(items):
        if k and w: c[k] += w; first.setdefault(k, i)
    return max(c, key=lambda k: (c[k], -first[k])) if c else None
def acc(f):
    ok = set()
    for t, v in M.items():
        k = f(v); right = {x[2] for x in v if x[3]}
        if k in right: ok.add(t)
    return ok
base = acc(lambda v: mode([(x[2], 1) for x in v])); print("tasks", len(M), "| majority of outputs right", len(base), "| some sample right", sum(any(x[3] for x in v) for v in M.values()))
def exact(v):
    c = Counter(body(x[1]) for x in v); best = max(range(len(v)), key=lambda i: (c[body(v[i][1])], -i)); return v[best][2]
def cmp(name, f): a = acc(f); print(f"{name:44s} {len(a)}  gained {sorted(x[5:] for x in a - base)} lost {sorted(x[5:] for x in base - a)}")
cmp("answer of the most repeated exact program", exact)
for p in (1.5, 2, 3): cmp(f"votes: exact-text group size ^ {p}", lambda v, p=p: mode([(x[2], Counter(body(y[1]) for y in v)[body(x[1])] ** (p - 1)) for x in v]))
print("\nwithin mixed tasks: P(right | trait) - P(right | no trait), averaged over tasks where both occur")
for n in STYLE:
    d = []
    for v in M.values():
        a = [x[3] for x in v if x[2] and feats(x[1])[n]]; b = [x[3] for x in v if x[2] and not feats(x[1])[n]]
        if a and b and 0 < sum(a) + sum(b) < len(a) + len(b): d.append(sum(a) / len(a) - sum(b) / len(b))
    if d: print(f"  {n:20s} tasks {len(d):3d} mean difference {sum(d)/len(d):+.3f}  (tasks up {sum(x>0 for x in d)}, down {sum(x<0 for x in d)})")
