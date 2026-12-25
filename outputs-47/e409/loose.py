"""Which test answers do the looser rules of E396 + E399 change (for a second final file)? Lists for every rule with the evidence {J4 P T TP} and its neighbours the test tasks that differ from version 99, with all signals. Reads only the evidence, no task numbers in the rules. Usage: DROP=... loose.py. Written with Claude."""
import os, sys, io, contextlib, json; H9 = os.path.dirname(os.path.abspath(__file__)); O9 = os.path.dirname(H9); __file__ = f"{O9}/e396/eval3.py"; sys.argv = ["x", "_ek"]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(open(__file__).read().split("print(\"present, two calls :\"")[0], "eval3", "exec"), globals())
T9 = {}; [T9.__setitem__(r["task_id"], r) for r in map(json.loads, open(f"{O9}/../data/test.jsonl"))]; f9 = lambda x: "  -  " if x is None else f"{x:+.2f}"; now = {t: choose9(R9["test"][t], NOW4) for t in R9["test"]}; seen = {}
for r in RULES:
    ch = {t: choose9(R9["test"][t], r) for t in R9["test"]}; d = [t for t in ch if (ch[t] and ch[t]["new"]) != (now[t] and now[t]["new"])]; s = score9(r, tasks9); w = sum(X9[r][x] < 0 for x in tasks9); right = sum(X9[r][x] > 0 for x in tasks9)
    if s > 0: print(f"{' '.join(r[0]):9} {r[1]:25} {r[2]:2}:1 score {s:+.2f} (+{right} -{w}) differs from V99 in:", " ".join(t[5:] + ("(back)" if ch[t] is None else "") for t in sorted(d, key=lambda t: int(t[5:]))) or "-")
    for t in d:
        if ch[t]: seen[(t, ch[t]["new"])] = (weigh(ch[t], ("J", "P", "T", "TP")), ch[t])
for (t, new), (s, c) in sorted(seen.items(), key=lambda x: -x[1][0]): print(f"{t[5:]:>4} sum {s:+.2f} (odds {math.exp(s):.1f}) J {f9(c['J'])} P {f9(c['P'])} T {f9(c['T'])} TP {f9(c['TP'])} | {T9[t]['prompt'].split(chr(10))[0][17:110]} | {T9[t]['inputs'][0][:70]} | new {new[:80]} | now {c['old'][:80]}")
