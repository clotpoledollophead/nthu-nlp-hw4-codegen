"""E461, scored by the rule in EXPERIMENTS.md (12-27 11:25): D35 >= 0.5 and D8 > 0 (both judges after both advocates of E453) changes the answer, whatever J, P and T say, but only on tasks that the present rule leaves alone; several candidates: the largest D35 + D8.
Passed: practice set alone right >= 3 x wrong and value > 0; labelled + practice value at least 0.5 above the present rule and at most one more wrong. Known tasks only; option "test" writes the test changes to changes461.json ({task: [old, new]}) without showing them, and only if the rule passed.
Usage: eval461.py [test]. Generative AI usage: written with help from Claude."""
import io, contextlib, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); want = "test" in sys.argv[1:]; sys.argv = ["x"]; sys.path.insert(0, f"{O}/night")
with contextlib.redirect_stdout(io.StringIO()): import eval445 as E
HEAD = {f"{m}|{k}": d for m in ("orig", "short2", "test") for f in (f"{O}/e452/heads_{m}.json", f"{O}/e452/heads2_{m}.json") if os.path.exists(f) for k, d in json.load(open(f)).items()}
def judged(name):
    out = {}
    for r in map(json.loads, open(f"{O}/e453/out_judge_{name}.jsonl")):
        m, t, n, order, _ = r["id"].split("|"); d = HEAD[f"{m}|{t}|{n}"]; out.setdefault((m, t, d["new"]), []).extend((p["b"] - p["a"]) * (1 if order == "old first" else -1) for p in r["p"])
    return {k: sum(v) / len(v) for k, v in out.items()}
A, B = judged("q3"), judged("q35"); short = lambda m, t: ("" if m == "orig" else "p") + t[5:]
def added(m, first=0.5, second=0.0):
    now, best = E.changes(E.OLD, E.F_old, m, "R0", math.log(3)), {}
    for k, c in E.NEW_[m].items():
        t = k.split("|")[0]; i = (m, t, c["new"]); a, b = A.get(i), B.get(i)
        if t in now or m != "test" and (m, t) not in E.TASKS or a is None or b is None or a < first or b <= second: continue
        if a + b > best.get(t, (-9,))[0]: best[t] = (a + b, c, a, b, E.F_new[m][k])
    return best
if __name__ == "__main__":
    value = lambda r: 0.31 * len(r["right"]) - len(r["wrong"]); R = {}; f2 = lambda x: " - " if x is None else f"{x:+.2f}"
    for m, name in (("orig", "labelled"), ("short2", "practice")):
        r = {"right": [], "wrong": [], "neither": []}
        for t, (s, c, a, b, f) in added(m).items(): r[E.outcome(m, t, c)].append(f"{short(m, t)}(D35 {f2(a)} D8 {f2(b)} J {f2(f['J'])} P {f2(f['P'])} T {f2(f['T'])})")
        R[m] = r; print(f"{name}: compared {sum(k[0] == m for k in A)} / {sum(k[0] == m for k in B)}"); [print(f"   {o}: {len(x)}  {' '.join(x)}") for o, x in r.items()]
    now = E.tally("R0", math.log(3), set(E.TASKS)); p = R["short2"]; both = {o: R["orig"][o] + p[o] for o in p}
    one = len(p["right"]) >= 3 * len(p["wrong"]) and value(p) > 0; two = value(both) >= 0.5 and len(both["wrong"]) <= 1
    print(f"present rule {value(now):+.2f}; added value: practice {value(p):+.2f}, both {value(both):+.2f} -> condition 1 {'yes' if one else 'no'}, condition 2 {'yes' if two else 'no'} ->", "PASSED" if one and two else "failed")
    if want and one and two:
        X = added("test"); json.dump({t: [json.loads(c["old"]), json.loads(c["new"])] for t, (s, c, *_) in X.items()}, open(f"{H}/changes461.json", "w")); print("test answers that would change:", len(X), "| compared", sum(k[0] == "test" for k in A), sum(k[0] == "test" for k in B))
