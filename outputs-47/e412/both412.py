"""E412: short descriptions where the plain programs of both smaller models (Coder-7B and Qwen3-8B, notebook step 8, original form) clearly prefer another result although the main rule keeps the present one. Counts right / wrong / neither on the practice set (filtered, without the doubtful labels) and on the labelled tasks (without the rule tasks), then lists the test tasks. No task numbers in the rule. Usage: DROP=... both412.py. Written with Claude."""
import os, sys, io, contextlib; H6 = os.path.dirname(os.path.abspath(__file__)); O6 = os.path.dirname(H6); __file__ = f"{O6}/e396/eval3.py"; sys.argv = ["x", "_ek"]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(open(__file__).read().split("print(\"present, two calls :\"")[0], "eval3", "exec"), globals())
CC = {m: {(k.split("|")[0], c["new"], c["old"]): c for k, c in json.load(open(f"{O6}/v89nb/cache/comp_{m}_ek.json")).items() if c["own"]} for m in ("short2", "orig", "test")}; T9 = {r["task_id"]: r for r in map(json.loads, open(f"{O6}/../data/test.jsonl"))}
sig = lambda m, t, r: CC[m][(t, r["new"], r["old"])]; f9 = lambda x: "  -  " if x is None else f"{x:+.2f}"
def pick(m, t, cond):
    if choose9(R9[m][t], NOW4): return None  # the main rule already changes it
    rs = [(min(c["plain_first"], c["by"]["p3"]), r) for r in R9[m][t] if cond(c := sig(m, t, r))]; return max(rs, key=lambda x: x[0])[1] if rs else None
SETS = {"7B and 8B": lambda q: lambda c: c["plain_first"] >= q and c["by"]["p3"] >= q, "7B alone": lambda q: lambda c: c["plain_first"] >= q, "8B alone": lambda q: lambda c: c["by"]["p3"] >= q, "all three": lambda q: lambda c: min(c["plain_first"], c["by"]["p3"], c["by"]["p35"]) >= q}
for name, make in SETS.items():
    for q in (.3, .4, .5, .6):
        P = {x: pick(*x, make(q)) for x in tasks9}; v = {x: r["y"] for x, r in P.items() if r}; n = lambda y, m=None: sum(z == y and (m is None or x[0] == m) for x, z in v.items()); te = [t for t in R9["test"] if pick("test", t, make(q))]
        print(f"{name:10} >= {q}: practice right {n('right', 'short2')} wrong {n('wrong', 'short2')} neither {n('neither', 'short2')} | labelled right {n('right', 'orig')} wrong {n('wrong', 'orig')} neither {n('neither', 'orig')} | score {.31 * n('right') - n('wrong'):+.2f} | right: {' '.join(x[1][5:] + ('' if x[0] == 'short2' else 'o') for x, z in v.items() if z == 'right') or '-'} | wrong: {' '.join(x[1][5:] + ('' if x[0] == 'short2' else 'o') for x, z in v.items() if z == 'wrong') or '-'} | test {len(te)}: {' '.join(t[5:] for t in te)}")
for t in R9["test"]:
    r = pick("test", t, SETS["7B and 8B"](.3))
    if r: c = sig("test", t, r); print(f"{t[5:]:>4} 7B {f9(c['plain_first'])} 8B {f9(c['by']['p3'])} 9B {f9(c['by']['p35'])} mean of six {f9(r['P'])} J4 {f9(r['J'])} T {f9(r['T'])} TP {f9(r['TP'])} | {T9[t]['prompt'].split(chr(10))[0][17:120]} | new {r['new'][:60]} | now {r['old'][:60]}")
