"""E414, analysis without a graphics card: yes/no functions whose result is the same for every call. References of train/dev, the practice labels, and
(only as a count) our own test answers. Written with Claude."""
import collections, json, os, sys
H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7)
__file__ = f"{O7}/e396/count396.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\"")[0], __file__, "exec"), globals())
KEPT9 = set(json.load(open(f"{O7}/e308/kept308_form.json"))); DROP9 = {f"MBPP/{x}" for x in "143 159 452 857 838".split()}
yes9 = lambda v: isinstance(v, list) and len(v) > 0 and all(isinstance(x, bool) for x in v)
same9 = lambda v: len({json.dumps(x) for x in v}) == 1
print({m: (len(L[m]), list(next(iter(L[m].values())))) for m in L})
for m in L:
    if m == "test": continue
    X = {t: x for t, x in L[m].items() if m != "short2" or (t in KEPT9 and t not in DROP9)}
    b = {t: x for t, x in X.items() if yes9(json.loads(x["ref"]) if isinstance(x["ref"], str) else x["ref"])}
    r = {t: json.loads(x["ref"]) if isinstance(x["ref"], str) else x["ref"] for t, x in X.items()}
    a = {t: json.loads(x["answer"]) if isinstance(x["answer"], str) else x["answer"] for t, x in X.items()}
    print(f"{m}: {len(X)} tasks, yes/no references {len(b)}, constant: {[t[5:] for t in b if same9(r[t])]}; number of calls {collections.Counter(len(r[t]) for t in b)}")
    print("   present answer is a constant yes/no:", [(t[5:], a[t], r[t], "right" if V.K(a[t]) == V.K(r[t]) else "wrong") for t in X if yes9(a[t]) and same9(a[t])])
    print("   any constant present answer:", [(t[5:], str(a[t])[:60], "right" if V.K(a[t]) == V.K(r[t]) else "wrong") for t in X if same9(a[t]) and not yes9(a[t])])
    print("   all constant references:", [(t[5:], str(r[t])[:60]) for t in X if same9(r[t])])
