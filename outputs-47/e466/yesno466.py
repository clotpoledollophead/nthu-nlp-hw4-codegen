"""User 12-27 17:1x: "can we fix How a yes/no answer is written and A phrase with two meanings?"  (1) How do the reference answers of the train/dev tasks (original wording) write a yes/no result?
(2) Known comparisons where the judge J and the slower look T speak for the other result but the plain completions P9 against it (the pattern of 614): how often was the other result right?
(3) The evidence on the seven test tasks.  Only an analysis.  Generative AI usage: written with help from Claude."""
import ast, contextlib, csv, io, json, os, re, sys
csv.field_size_limit(10**9); O = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, O + "/night")
with contextlib.redirect_stdout(io.StringIO()): import eval445 as E
K = lambda v: E.V.K(json.loads(v) if isinstance(v, str) else v)
lab = [json.loads(l) for f in ("train", "dev") for l in open(f"{O}/../data/{f}.jsonl")]; kinds = {}
for r in lab:
    vals = []
    for s in r["test_list"]:
        try: vals.append(ast.literal_eval(ast.parse(s).body[0].test.comparators[0]))
        except Exception: pass
    if not vals: continue
    k = "bool" if all(isinstance(v, bool) for v in vals) else "0/1" if all(v in (0, 1) and not isinstance(v, bool) for v in vals) and re.search(r"check|whether|is_|is |if ", r["prompt"]) else "fixed text" if all(isinstance(v, str) for v in vals) and len(set(vals)) <= 2 and re.search(r"check|whether|match", r["prompt"]) else None
    if k: kinds.setdefault(k, []).append(r["task_id"][5:])
print("(1) train/dev references:", {k: f"{len(v)} ({' '.join(v)})" for k, v in kinds.items()})
P9 = {m: {(k.split("|")[0], K(c["new"])): c["plain"] for k, c in json.load(open(f"{O}/v89nb/cache/comp_{m}_bP9.json")).items()} for m in ("test", "orig", "short2")}
out = {}
for m in ("orig", "short2"):
    for k, c in E.OLD[m].items():
        t = k.split("|")[0]; f = E.F_old[m][k]; p = P9[m].get((t, K(c["new"])))
        if (m, t) in set(E.TASKS) and p is not None and f["J"] is not None and f["T"] is not None and f["J"] > .3 and f["T"] > .3 and p < 0: out.setdefault(E.outcome(m, t, c), []).append(("p" if m == "short2" else "") + t[5:])
print("(2) known: J > 0.3, T > 0.3, P9 < 0 ->", {o: f"{len(v)} ({' '.join(v)})" for o, v in out.items()})
A = {r["task_id"]: K(r["outputs"]) for r in csv.DictReader(open(O + "/submission-v101.csv"))}; f2 = lambda x: " -- " if x is None else f"{x:+.2f}"
for t in ("359", "768", "871", "614", "651", "849", "914"):
    t = "MBPP/" + t; rows = [(k, c) for k, c in E.OLD["test"].items() if k.split("|")[0] == t and K(c["old"]) == A[t]]
    for k, c in rows: f = E.F_old["test"][k]; print(f"(3) {t[5:]} J {f2(f['J'])} T {f2(f['T'])} P9 {f2(P9['test'].get((t, K(c['new']))))} | {c['new'][:60]} | ours {A[t][:40]}")
    if not rows: print(f"(3) {t[5:]} no comparison against our answer")
