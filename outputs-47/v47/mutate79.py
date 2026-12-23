"""Idea V: boundary mutations. Take a program that gives V77's answer (labelled tasks: the reference), change one small decision at a time
(< / <=, > / >=, range ends, / and //, reverse, set, lower, strip, count from 0 / 1) and record which answers change.
mutate79.py lab|test. Output ../v78/mut_MODE.json {task: {"base": key, "mut": {name: key}}}. Written with Claude."""
import ast, copy, hashlib, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O = Path(__file__).resolve().parents[1]; R = O.parent; H = O / "v77nb"; MODE = sys.argv[1]
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=f"/tmp/claude-1037/s/880155380459/scratchpad/mut_{MODE}", CUDA_VISIBLE_DEVICES=""); os.environ.pop("HW4_REUSE_DIR", None)
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (H / "nb77_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
rows = {r["task_id"]: r for r in g["TRAIN"] + g["TASKS"]}
SW = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt}
def mutants(code):
    try: T = ast.parse(code)
    except Exception: return {}
    out = {}; nodes = list(ast.walk(T))
    def emit(name, i, fn):
        t = copy.deepcopy(T); n = list(ast.walk(t))[i]
        try: fn(n); s = ast.unparse(ast.fix_missing_locations(t))
        except Exception: return
        if s != ast.unparse(T): out[f"{name}#{i}"] = s
    add = lambda e, k: ast.BinOp(left=e, op=ast.Add() if k > 0 else ast.Sub(), right=ast.Constant(value=1))
    for i, n in enumerate(nodes):
        if isinstance(n, ast.Compare):
            for j, op in enumerate(n.ops):
                if type(op) in SW: emit("cmp " + type(op).__name__, i, lambda m, j=j: m.ops.__setitem__(j, SW[type(m.ops[j])]()))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            f = n.func.id
            if f == "range" and n.args:
                e = 0 if len(n.args) == 1 else 1
                for k in (1, -1): emit(f"range end {k:+d}", i, lambda m, k=k, e=e: m.args.__setitem__(e, add(m.args[e], k)))
                if len(n.args) > 1:
                    for k in (1, -1): emit(f"range start {k:+d}", i, lambda m, k=k: m.args.__setitem__(0, add(m.args[0], k)))
            if f in ("sorted", "enumerate", "round", "set", "int", "abs", "str", "float"):
                if f == "sorted":
                    def rev(m):
                        kw = [k for k in m.keywords if k.arg == "reverse"]
                        if kw: m.keywords = [k for k in m.keywords if k.arg != "reverse"]
                        else: m.keywords.append(ast.keyword(arg="reverse", value=ast.Constant(value=True)))
                    emit("sort direction", i, rev)
                if f == "enumerate" and len(n.args) == 1: emit("count from 1", i, lambda m: m.args.append(ast.Constant(value=1)))
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Div, ast.FloorDiv)): emit("division", i, lambda m: setattr(m, "op", ast.FloorDiv() if isinstance(m.op, ast.Div) else ast.Div()))
        for fld, val in ast.iter_fields(n):  # drop a wrapper: set(x), x.lower(), x.strip(), round(x), abs(x) -> x
            vals = val if isinstance(val, list) else [val]
            for j, v in enumerate(vals):
                if isinstance(v, ast.Call):
                    w = v.func.id if isinstance(v.func, ast.Name) and v.func.id in ("set", "round", "abs", "int") and v.args else v.func.attr if isinstance(v.func, ast.Attribute) and v.func.attr in ("lower", "upper", "strip") and not v.args else None
                    if w:
                        def drop(m, fld=fld, j=j, L=isinstance(val, list)):
                            x = getattr(m, fld); c = x[j] if L else x; y = c.args[0] if isinstance(c.func, ast.Name) else c.func.value
                            if L: x[j] = y
                            else: setattr(m, fld, y)
                        emit("without " + w, i, drop)
    return dict(list(out.items())[:40])
if MODE == "lab": base = {t: r["code"] for t, r in rows.items() if r.get("code") and r["inputs"]}
else:
    import csv; csv.field_size_limit(10**9); sys.path.insert(0, str(Path(__file__).resolve().parent)); import try73 as T73
    F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open(O / "submission-v77.csv"))}; cache = json.load(open(O / "v73/runs_test.json")); K = lambda v: T73.K(v); base = {}
    J = lambda p: [json.loads(l) for l in open(p)] if Path(p).exists() else []
    S = {}
    for p in (O / "v72/q4_out.jsonl", O / "v72/q35.jsonl"):
        for x in J(p): S.setdefault(x["id"], []).extend(x["texts"])
    for s in ("2026", "2027"):
        for x in J(O / f"v72/s2_{s}.jsonl"): S.setdefault(x["task_id"], []).extend(x["samples"])
    for t, xs in S.items():
        if t not in F: continue
        want = K(json.loads(F[t])); c = [g["clean_code"](x, rows[t]) for x in xs]
        ok = [z for z in dict.fromkeys(c) if z and (o := cache.get(t + "|" + hashlib.md5(z.encode()).hexdigest())) and (lambda: K(o) == want)()]
        if ok: base[t] = min(ok, key=len)
print(MODE, "base programs", len(base), flush=True); t0 = time.time()
jobs = [(t, "base", c) for t, c in base.items()] + [(t, m, c) for t, b in base.items() for m, c in mutants(b).items()]; print("programs", len(jobs), flush=True)
def one(j):
    o = g["collect_outputs"](rows[j[0]], j[2]); return j[0], j[1], g["output_key"](o) if o else ""
res = {}
with ThreadPoolExecutor(18 if MODE == "test" else 8) as ex:
    for t, m, k in ex.map(one, jobs): res.setdefault(t, {"base": "", "mut": {}, "code": base[t]}); (res[t].__setitem__("base", k) if m == "base" else res[t]["mut"].__setitem__(m, k))
json.dump(res, open(O / f"v78/mut_{MODE}.json", "w")); print("done", len(res), f"{time.time() - t0:.0f} s")
