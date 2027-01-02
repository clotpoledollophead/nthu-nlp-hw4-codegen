"""E416, reading only: does the kind of result fit the first word of the function name (is_, check_, count_, sort_, remove_ ...)? The references of train/dev show
what is usual; the test answers of short descriptions that differ from it are listed. Usage: names416.py CSV. Written with Claude."""
import collections, os, sys; H4 = os.path.dirname(os.path.abspath(__file__)); src = open(f"{H4}/pairs416.py").read().split("def places(")[0]; exec(compile(src.replace("__file__", repr(f"{H4}/pairs416.py")), "p", "exec"), globals())
import re
kind = lambda x: "none" if x is None else "yes/no" if isinstance(x, bool) else "number" if isinstance(x, (int, float)) else "text" if isinstance(x, str) else "dictionary" if isinstance(x, dict) else "list of lists" if isinstance(x, list) and x and all(isinstance(y, list) for y in x) else "list"
def form(v): c = collections.Counter(kind(x) for x in v); return c.most_common(1)[0][0]
def first(r): w = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", r["entry_point"]).lower().strip("_").split("_"); return w[0]
ref = {t: val(x["ref"]) for t, x in LAB["orig"].items()}; use = collections.defaultdict(collections.Counter); ex = collections.defaultdict(list)
for t, v in ref.items(): use[first(row[t])][form(v)] += 1
for t, v in SUB.items():
    if not own[t]: use[first(row[t])][form(v)] += 1  # answers of the precise descriptions: nearly all right
odd = []
for t, v in SUB.items():
    if own[t]:
        c = use[first(row[t])]; n_ = sum(c.values())
        if n_ >= 3 and c[form(v)] / n_ <= .15: odd.append((c[form(v)] / n_, t, form(v), dict(c)))
print(len(odd), "short descriptions with an unusual kind of result for their name")
for s, t, f, c in sorted(odd): print(f"  {t[5:]:4} {row[t]['entry_point'][:28]:28} {f:13} usual {c} | {row[t]['prompt'].split(chr(10))[0][17:120]}")
