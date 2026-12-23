"""Idea W: families by signature style (parameter names, capital letters in the function name) and their return conventions in the 134
labelled references. Used to weigh the open test tasks. Written with Claude."""
import json, re, sys
from collections import Counter
import style79 as S
P = json.load(open("../v77/pool_val.json"))
sig = lambda r: re.search(r"def (\w+)\((.*?)\)", r["prompt"] if "def " in r["prompt"] else r.get("code", ""))
def fam(r):
    m = sig(r) or re.search(r"def (\w+)\((.*?)\)", r.get("code", "")); name, ps = m.group(1), [p.strip().split("=")[0].split(":")[0] for p in m.group(2).split(",")]
    f = "GfG programs (test_*)" if any(p.startswith("test_") for p in ps) else "GfG algorithms (Caps in the name)" if re.search(r"[A-Z]", name) else "nums / list1 / text style" if any(re.match(r"(nums|list\d*|l1|text|str\d*|word|items|lst|array_nums|\w*_list|lists?)$", p) for p in ps) else "other"
    return f, name, ps
def kind(v):
    if v is None: return "None"
    if isinstance(v, bool): return "bool"
    if isinstance(v, (int, float)): return "number"
    if isinstance(v, str): return "text"
    if isinstance(v, dict): return "dict"
    return "list"
C = Counter()
for t, r in S.solved.items():
    f, name, ps = fam(r); ref = P.get(t, {}).get("ref") or []; ks = "/".join(sorted({kind(v) for v in ref})); C[f, ks] += 1
    r["_"] = (f, name, ps, ks, ref)
for f in sorted({f for f, _ in C}): print(f, sum(n for (a, _), n in C.items() if a == f), dict((k, n) for (a, k), n in C.most_common() if a == f))
def show(title, cond):
    print("\n#", title)
    for t, r in S.solved.items():
        if cond(r, *r["_"]): print(f"  {t[5:]:4} {r['_'][1]}({', '.join(r['_'][2])}) | {S.D(r)[:120]} -> {json.dumps(r['_'][4])[:110]}")
show("text answers built from several items", lambda r, f, n, p, k, ref: "text" in k and any(isinstance(v, str) and len(v) > 5 for v in ref))
show("check / whether: bool or words", lambda r, f, n, p, k, ref: re.search(r"\bcheck|whether\b", S.D(r)) and k != "bool")
show("a 'nothing found' value (None, -1, text) among other answers", lambda r, f, n, p, k, ref: any(v is None or v == -1 or (isinstance(v, str) and re.search(r"not|no ", v, re.I)) for v in ref))
show("answers that are the (key, value) maximum / per item", lambda r, f, n, p, k, ref: re.search(r"maxim|minim|largest|smallest|highest", S.D(r)) and "list" in k)
print("\nopen test tasks:")
for n in "544 613 26 411 387 819 857 696 22 104 534 302 159 513".split(): f, name, ps = fam(S.test[f"MBPP/{n}"]); print(f"  {n} {name}({', '.join(ps)}) -> {f}")
import csv; csv.field_size_limit(10**9)
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v77.csv"))}; O = json.load(open("../v78/original79.json")); O = {t if str(t).startswith("MBPP") else f"MBPP/{t}" for t in O}
C = Counter(); rows = []
for t, r in S.test.items():
    f, name, ps = fam(r); ks = "/".join(sorted({kind(v) for v in F[t]})); C[f, ks] += 1
    if f.startswith("GfG programs") and ks in ("number", "text", "bool", "None/number", "None/list", "number/text"): rows.append((ks, t, name, ps, S.D(r), F[t], t in O))
print("\nV77 on the test tasks:")
for f in sorted({f for f, _ in C}): print(" ", f, sum(n for (a, _), n in C.items() if a == f), dict((k, n) for (a, k), n in C.most_common() if a == f))
for ks, t, name, ps, d, o, w in sorted(rows): print(f"  {ks:6} {'orig' if w else 'rewr'} {t[5:]:4} {name}({', '.join(ps)}) | {d.replace('Write a function to ', '')[:120]} | in {str(S.test[t]['inputs'][0])[:70]} -> {json.dumps(o)[:60]}")
