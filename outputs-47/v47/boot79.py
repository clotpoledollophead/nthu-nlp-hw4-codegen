"""Idea K: how stable is V77's vote? Resample the saved samples of each model with replacement (test + validation), list unstable tasks,
and check on the validation set whether the bagged winner beats the plain winner. Written with Claude."""
import csv, json, random, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, ".")
import try73 as T
K = T.K; B = 200
def boot(a):
    t, e = a; r = random.Random(t); c = Counter(); w0 = T.base76(e)[0]
    for _ in range(B):
        w = T.base76({s: [v[r.randrange(len(v))] for _ in v] for s, v in e.items() if s in ("c7", "q3", "q35") and v})[0]
        c[w] += 1
    return t, w0, c.most_common(4)
if __name__ == "__main__":
    val = json.load(open("../v77/pool_val.json")); test = json.load(open("../v77/pool_test.json")); F = {r["task_id"]: K(json.loads(r["outputs"])) for r in csv.DictReader(open("../submission-v77.csv"))}
    with ProcessPoolExecutor(16) as ex: V = list(ex.map(boot, val.items(), chunksize=4)); Q = list(ex.map(boot, [(t, test[t]) for t in F], chunksize=8))
    ref = {t: K(e["ref"]) for t, e in val.items() if e.get("ref")}; k = lambda s: K(json.loads(s)) if s else None
    a = sum(k(w) == ref[t] for t, w, c in V if t in ref); b = sum(k(c[0][0]) == ref[t] for t, w, c in V if t in ref)
    print(f"validation: plain {a}/{len(ref)}, bagged {b}/{len(ref)}")
    for lo, hi in ((0.99, 1.01), (0.9, 0.99), (0.7, 0.9), (0, 0.7)):
        x = [(t, w, c) for t, w, c in V if t in ref and lo <= dict(c).get(w, 0) / B < hi]; y = [t for t, w, c in Q if lo <= dict(c).get(w, 0) / B < hi]
        print(f"  stability {lo:.0%}-{min(hi, 1):.0%}: validation {len(x)} tasks, right {sum(k(w) == ref[t] for t, w, c in x)} | test {len(y)} tasks", [t[5:] for t in y] if hi < 1 else "")
    print("bagged winner differs on test:", [(t[5:], [(s[:50] if s else s, n) for s, n in c[:2]]) for t, w, c in Q if c[0][0] != w])
