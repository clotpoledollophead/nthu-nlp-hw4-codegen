"""E409: a second final file for Kaggle (the better of two chosen files counts on the private part). The main file stays as it is; only short descriptions that the main rule leaves unchanged are decided once more by a looser general rule: the comparison with four calls (J4), the plain programs (P) and the slower look with twelve examples in both wordings (TP), weighted odds of at least LIMIT : 1, the plain programs and the slower look both in favour.
No task numbers, no leaderboard scores, no reference answers of the test. Usage: DROP=... second99.py MAIN.csv OUT.csv [LIMIT, default 6]. Written with Claude."""
import csv, os, sys, io, contextlib, json; H9 = os.path.dirname(os.path.abspath(__file__)); O9 = os.path.dirname(H9); MAIN, OUT = map(os.path.abspath, sys.argv[1:3]); LIM = int(sys.argv[3]) if len(sys.argv) > 3 else 6; csv.field_size_limit(10 ** 9); __file__ = f"{O9}/e396/eval3.py"; sys.argv = ["x", "_ek"]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(open(__file__).read().split("print(\"present, two calls :\"")[0], "eval3", "exec"), globals())
RULE9 = (("J", "P", "TP"), "slower look and programs", LIM); rows9 = list(csv.DictReader(open(MAIN))); main9 = {r["task_id"]: V.K(json.loads(r["outputs"])) for r in rows9}; new9 = {}
for t, rs in R9["test"].items():
    if main9[t] != V.K(json.loads(rs[0]["old"])): continue  # the main rule already changed it
    c = choose9(rs, RULE9)
    if c: k = next(k for k, x in D["test"].items() if k.split("|")[0] == t and x["new"] == c["new"]); new9[t] = (D["test"][k]["outputs"], c)
with open(OUT, "w", newline="") as f: z = csv.DictWriter(f, fieldnames=rows9[0].keys()); z.writeheader(); z.writerows({**r, "outputs": json.dumps(new9[r["task_id"]][0])} if r["task_id"] in new9 else r for r in rows9)
for name, r in (("main rule", NOW4), ("looser rule", RULE9)): print(f"{name}: practice and labelled +{sum(value(*x, r) > 0 for x in tasks9)} -{sum(value(*x, r) < 0 for x in tasks9)}")
u = {x: value(*x, NOW4) if choose9(R9[x[0]][x[1]], NOW4) else value(*x, RULE9) for x in tasks9}; print(f"main rule first, then the looser one: +{sum(v > 0 for v in u.values())} -{sum(v < 0 for v in u.values())} score {sum(.31 if v > 0 else -1 if v < 0 else 0 for v in u.values()):+.2f}")
print(OUT, len(new9), "answers differ from the main file:", " ".join(f"{t[5:]} {json.dumps(v[0])[:150]}" for t, v in new9.items()))
