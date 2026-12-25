"""E414, reading only: the rivals of the short test descriptions with the new signal. Written with Claude."""
import os; H8 = os.path.dirname(os.path.abspath(__file__)); __file__ = f"{H8}/auc414.py"; exec(compile(open(__file__).read().split("if __name__ == \"__main__\"")[0], __file__, "exec"), globals())
W = odds9(R9); print({k: round(v, 2) for k, v in W.items()}); CT = json.load(open(f"{O7}/v89nb/cache/comp_test_v100.json")); X = []
import csv; csv.field_size_limit(10**9); SUB = {list(r.values())[0]: list(r.values())[1] for r in csv.DictReader(open(f"{O7}/submission-v100.csv"))}
for t, k, y, J, P, T, tot in rows("test"):
    c = D["test"][k]
    if not c["own"]: continue
    c1 = next((x for x in CT.values() if x["new"] == c["new"] and x["old"] == c["old"]), None) or c; j = signal(c1, "J"); th = [x for v in c1["think"].values() for x in v]; T1 = sum(th) / len(th) if th else None
    X.append((total2(j, P) + W[variety(c)], t[5:], j, P, T1, c1.get("tp"), variety(c), total2(j, P), c["new"], c["old"], SUB[t] and V.K(json.loads(SUB[t])) == V.K(json.loads(c["new"]))))
fmt = lambda x: "  -  " if x is None else f"{x:+.2f}"
print(len(X), "comparisons; more different", sum(x[6] > 0 for x in X), "same", sum(x[6] == 0 for x in X), "fewer", sum(x[6] < 0 for x in X))
print("highest sums with the new signal:"); [print(f"  {x[1]:4} sum {x[0]:+.2f} (before {x[7]:+.2f}) J {fmt(x[2])} P {fmt(x[3])} T {fmt(x[4])} TP {fmt(x[5])} V {x[6]:+d}{' = answer of V100' if x[10] else ''} | {x[8][:80]} | now {x[9][:60]}") for x in sorted(X, reverse=True, key=lambda x: x[0])[:30]]
print("all with more different results:"); [print(f"  {x[1]:4} sum {x[0]:+.2f} J {fmt(x[2])} P {fmt(x[3])} T {fmt(x[4])}{' = answer of V100' if x[10] else ''} | {x[8][:90]} | now {x[9][:70]}") for x in sorted(X, reverse=True, key=lambda x: x[0]) if x[6] > 0]
