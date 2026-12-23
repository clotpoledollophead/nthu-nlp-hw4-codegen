"""E217: M = programs written after seeing the candidates' results; D, K = choices. Prints per known task how often V85's answer (proxy, not a gold label) comes out. C = programs from the longer guide. Usage: eval217.py M|D|K|C MODEL [MODEL].
Written with Claude."""
import subprocess, sys
kind, models = sys.argv[1], sys.argv[2:]
if kind in "DK": sys.exit(subprocess.call([sys.executable, "../e214/eval214.py", "known", f"{kind}.jsonl", *[f"{kind}_{m}.jsonl" for m in models]]))
sys.path.insert(0, "../e216"); from common216 import *
import schemes213 as V
from collections import Counter
D = {}
for m in models:
    for r in map(json.loads, open(f"{kind}_{m}.jsonl")):
        t = r["id"].split("|")[1]; D.setdefault(t, []).extend(g["sandbox_pool"].map(lambda s: g["collect_outputs"](ROW[t], g["clean_code"](s, ROW[t])), r["texts"]))
right = total = n = 0
for t in KNOWN:
    if t not in D: continue
    k = [V.K(o) for o in D[t] if o and not V.none(o)]; x = sum(a == V.K(V.V85[t]) for a in k); c = Counter(k).most_common(1); ok = bool(c) and c[0][0] == V.K(V.V85[t]); right += ok; total += x; n += len(D[t])
    print(f"{t[5:]:>4} V85's answer {x}/{len(D[t])}{' *' if ok else '  '} | most common {c[0][1] if c else 0}x {c[0][0][:110] if c else ''}")
print(f"majority gives V85's answer on {right} of {len(D)}; samples {total}/{n}")
