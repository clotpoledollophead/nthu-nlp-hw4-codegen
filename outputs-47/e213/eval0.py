"""E213/E210: how many of a model's samples give V85's answer (proxy, not a gold label) on the 24 known tasks with the plain prompt and the original wording. Usage: eval0.py ANSWERS.jsonl. Written with Claude."""
import sys
from eval1 import *
A = {r["id"]: r for r in map(json.loads, open(sys.argv[1]))}; right = total = n_all = 0
for t in KNOWN:
    if t not in A: print(t[5:], "missing"); continue
    o = outs(t, A[t]["texts"]); n = sum(bool(x) and K(x) == K(F[t]) for x in o); total += n; n_all += len(o); right += n > len(o) / 2; c = Counter(K(x) for x in o if x and K(x) != K(F[t])).most_common(1)
    print(f"{t[5:]:>4} V85's answer {n}/{len(o)} cut {sum(A[t]['cut']) if 'cut' in A[t] else '-'} | other: {c[0][1] if c else 0}x {c[0][0][:100] if c else ''}")
print(f"majority gives V85's answer on {right} of {len(KNOWN)}; samples {total}/{n_all}")
