"""Labelled tasks (all, also unanimous ones): V87's answer against the favourite result of the plain completions, split by what differs:
  form  = the same letters and digits in the same order for every input (case, spaces, punctuation, nesting ignored)
  order = the same letters and digits in another order | other = different content. Who is right? Usage: form241.py [model ...]. Written with Claude."""
import re, sys; MODELS = sys.argv[1:] or ["7b"]; sys.argv = sys.argv[:1]
from eval241 import *
num = lambda o: o is not None and all(isinstance(x, (int, float, bool)) for x in o)
flat = lambda v: re.sub(r"[^a-z0-9]", "", json.dumps(v, ensure_ascii=False).lower())
def kind(a, b):
    """a, b: the results (lists of outputs) of two programs."""
    if a is None or b is None or len(a) != len(b): return "other"
    A, B = [flat(x) for x in a], [flat(x) for x in b]
    return "form" if A == B else "order" if [sorted(x) for x in A] == [sorted(x) for x in B] else "other"
def favourite(L):
    """(result, share) of the most frequent result."""
    c = Counter(V.K(o) for o in L if o and not V.none(o)); k, n = c.most_common(1)[0] if c else (None, 0); return next((o for o in L if o and V.K(o) == k), None), n / max(len(L), 1)
if __name__ == "__main__":
    for m in MODELS:
        for s in SETS:
            T = {}
            for t in E.M[s]:
                a = V.answer(E.M[s][t]); b, p = favourite(RAWS[m][s].get(t, [])); y = E.R[s][t]
                if b is None or V.K(a) == V.K(b): continue
                k = kind(a, b) + (" number" if num(a) else ""); T.setdefault(k, []).append((t[5:], round(p, 2), "plain" if V.K(b) == y else "V87" if V.K(a) == y else "neither"))
            print(f"{m} {s}: favourite of the plain completions differs from V87 on {sum(map(len, T.values()))} of {len(E.M[s])} tasks")
            for k, L in sorted(T.items()): print(f"   {k:13s} {len(L):2d}: right plain {sum(x[2] == 'plain' for x in L)}, V87 {sum(x[2] == 'V87' for x in L)}, neither {sum(x[2] == 'neither' for x in L)} | with share >= 0.5: plain {sum(x[2] == 'plain' and x[1] >= .5 for x in L)}, V87 {sum(x[2] == 'V87' and x[1] >= .5 for x in L)} |", " ".join(f"{t}({p},{w})" for t, p, w in L))
