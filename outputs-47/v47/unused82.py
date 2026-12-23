"""Test tasks where the winning program never reads one of its arguments, or overwrites it before reading it: a possible misreading. Written with Claude."""
import ast, csv, json
import style79 as S
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
W = {json.loads(l)["task_id"]: json.loads(l) for l in open("../v77v/voted.jsonl")}
n = many = 0; nocode = []
for t in F:
    r = S.test[t]; w = W[t]
    try: tree = ast.parse(w["code"])
    except Exception: nocode.append(t[5:]); continue
    fs = [f for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name == r["entry_point"]]
    if not fs: nocode.append(t[5:]); continue
    f = fs[-1]; a = [x.arg for x in f.args.args]; many += len(a) > 1
    loads = {}; stores = {}
    for x in ast.walk(f):
        if isinstance(x, ast.Name): (loads if isinstance(x.ctx, ast.Load) else stores).setdefault(x.id, []).append((x.lineno, x.col_offset))
    un = [p for p in a if p not in loads or (p in stores and min(stores[p])[0] < min(loads[p])[0])]
    if un:
        n += 1; print(f"== {t[5:]} ignores {un} of {a} | {S.D(r)[17:260]}".replace("\n", " ")); print("    ", str(r["inputs"])[:260], "->", json.dumps(F[t])[:140])
print(len(F), "tasks,", many, "with several arguments,", n, "ignore one; no code:", nocode)
