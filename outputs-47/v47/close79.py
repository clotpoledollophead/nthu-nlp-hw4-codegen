"""The disputed tasks and the thinnest V77 margins on the test set (reading list, no labels). Written with Claude."""
import csv, json, sys
from collections import Counter
sys.path.insert(0, ".")
import style79 as S, try73 as T
K = T.K; Q = json.load(open("../v77/pool_test.json")); F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v77.csv"))}
def show(t, extra=""):
    e = Q[t]; v = K(json.loads(F[t])); g = {}
    for s in ("c7", "q3", "q35"):
        for k, b, _ in e.get(s, []):
            if k: g.setdefault(K(json.loads(k)), Counter())[s] += 1
    print(f"## {t[5:]} {S.test[t]['entry_point']} style {S.original(S.D(S.test[t])):+.0f} {extra}| {S.D(S.test[t])[17:400]} | in {str(S.test[t]['inputs'])[:260]}")
    for k, c in sorted(g.items(), key=lambda x: -sum(x[1][s] * w for s, w in (("c7", 1), ("q3", 10), ("q35", 10))))[:4]: print("   ", "V77" if k == v else "   ", dict(c), k[:170])
    if v not in g: print("    V77 (rewritten)", v[:170])
if __name__ == "__main__":
    if sys.argv[1] == "disputed":
        for n in sys.argv[2:]: show("MBPP/" + n)
    else:
        lo, hi = map(int, sys.argv[2:]); m = []
        for t in F:
            w, c = T.base76(Q[t]); r = sorted(c.values(), reverse=True)
            if w: m.append(((r[0] - (r[1] if len(r) > 1 else 0)) / sum(r), t))
        for s, t in sorted(m)[lo:hi]: show(t, f"margin {s:.2f} ")
