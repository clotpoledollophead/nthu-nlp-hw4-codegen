"""Vote variant: Qwen3.5-9B votes where the leading answer is numbers / booleans, but its samples that contain None are ignored although None says nothing about the
format. What happens if None counts as a plain value there? Validation and test. Written with Claude."""
import csv, json, try73 as T, style79 as S
csv.field_size_limit(10**9); KK = lambda k: T.K(json.loads(k)); F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
P, PV = json.load(open("../v77/pool_test.json")), json.load(open("../v77/pool_val.json")); old = T.plain
new = lambda k: (lambda o: all(v is None or isinstance(v, (int, float, bool)) for v in o) and any(v is not None for v in o))(json.loads(k))
def vote(e, f):
    T.plain = f
    try: w = T.base76(e)[0]
    finally: T.plain = old
    return KK(w) if w else None
for name, pool in (("validation", PV), ("test", P)):
    a = {t: vote(e, old) for t, e in pool.items()}; b = {t: vote(e, new) for t, e in pool.items()}
    if name == "validation":
        ref = {t: KK(json.dumps(e["ref"])) for t, e in pool.items() if e.get("ref")}; print("validation:", sum(a[t] == ref[t] for t in ref), "->", sum(b[t] == ref[t] for t in ref), "of", len(ref)); d = [t for t in ref if a[t] != b[t]]
        for t in d: print("  ", t, "before", a[t][:70], "| after", b[t][:70], "| right", ref[t][:70])
    else:
        for t in pool:
            if a[t] != b[t]: print("   test", t, " ".join(S.D(S.test[t]).split())[17:120] if t in S.test else "(dev)", "| before", str(a[t])[:80], "| after", str(b[t])[:80])
