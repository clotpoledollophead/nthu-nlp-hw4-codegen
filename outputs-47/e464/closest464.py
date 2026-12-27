"""E464 side question ("what do we get wrong?"): test tasks whose best other answer comes closest to replacing ours, with the odds from the three signs of the present main rule (P, J, T) added up, also when they disagree (the main rule itself wants all three positive).
Only a listing for the user: nothing is changed because of it.  Usage: closest464.py [lowest odds].  Generative AI usage: written with help from Claude."""
import contextlib, csv, io, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); low = float(sys.argv[1]) if len(sys.argv) > 1 else .4; sys.argv = ["x"]; sys.path[:0] = [f"{O}/night", f"{O}/e462"]; csv.field_size_limit(10**9)
with contextlib.redirect_stdout(io.StringIO()): import eval445 as E
K = lambda v: E.V.K(json.loads(v) if isinstance(v, str) else v)
A = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(f"{O}/submission-v101.csv"))}; T = {r["task_id"]: r for r in map(json.loads, open(f"{O}/../data/test.jsonl"))}
def total(f):
    got = [f[x] for x in ("J", "T") if f[x] is not None]; p = f["P"]
    return None if p is None or not got else (E.lo(p) + E.SAME * sum(map(E.lo, got))) * (1 + len(got)) / (1 + E.SAME * len(got))
def every(m):
    best = {}
    for k, c in E.OLD[m].items():
        s = total(E.F_old[m][k]); t = k.split("|")[0]
        if s is not None and s > best.get(t, (-99,))[0]: best[t] = (s, c)
    return best
known = set(E.TASKS); bins = {}
for m in ("orig", "short2"):
    for t, (s, c) in every(m).items():
        if (m, t) in known: bins.setdefault("3+" if s >= math.log(3) else "1-3" if s >= 0 else "0.4-1" if s >= math.log(.4) else "0.1-0.4" if s >= math.log(.1) else "<0.1", []).append(E.outcome(m, t, c))
print("known tasks, best other answer by its odds:", {b: {o: v.count(o) for o in ("right", "wrong", "neither")} for b, v in sorted(bins.items())})
best = {}
for k, c in E.OLD["test"].items():
    t = k.split("|")[0]; s = total(E.F_old["test"][k])
    if s is None or K(c["old"]) != K(A[t]) or K(c["new"]) == K(A[t]): continue
    if s > best.get(t, (-99,))[0]: best[t] = (s, c)
s_ = lambda v, n=95: json.dumps(v, ensure_ascii=False)[:n]
rows = sorted(((s, t, c) for t, (s, c) in best.items() if s >= math.log(low)), key=lambda x: -x[0]); print(len(best), "test tasks with a comparison against our answer;", len(rows), f"with odds of at least {low}:1")
for s, t, c in rows:
    text = T[t]["prompt"].partition("\n\nImplement this Python function:\n")[0]; new, old = json.loads(c["new"]), json.loads(A[t]); d = [i for i in range(len(old)) if json.dumps(new[i]) != json.dumps(old[i])]; i = d[0] if d else 0
    print(f"{t[5:]} {math.exp(s):.2f}:1 | {text[:210]}\n      call {i + 1}: {str(T[t]['inputs'][i])[:100]}\n      ours {s_(old[i])}\n      other {s_(new[i])}")
