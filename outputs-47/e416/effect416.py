"""E416, no graphics card: for the shortest program of every result (and the reference solutions of train/dev): which arguments never change the result, and
which share of the program's lines is reached by the task's own calls. Everything runs in the WebAssembly sandbox of the notebook.
Usage: effect416.py MODE(orig|short2|test|ref) -> effect_MODE.json. Written with Claude."""
import ast, csv, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from wasi_python import run as run_in_sandbox
H4 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H4); mode = sys.argv[1]; csv.field_size_limit(10**9)
RUNNER = '''
import ast, contextlib, json, sys
class Quiet:
    def write(self, text): return len(text)
    def flush(self): pass
quiet = Quiet()
def lines_of(code):
    out = {line for _, _, line in code.co_lines() if line}
    for c in code.co_consts:
        if hasattr(c, "co_code"): out |= lines_of(c)
    return out
def run(payload):
    source, entry, args = payload; emit = sys.stdout.write; seen = set(); space = {"__name__": "__submission__"}
    def local(frame, event, arg):
        if event == "line": seen.add(frame.f_lineno)
        return local
    def trace(frame, event, arg): return local if frame.f_code.co_filename == "<submission>" else None
    with contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
        tree = compile(source, "<submission>", "exec", dont_inherit=True); exec(tree, space); f = space[entry]
        inner = set()
        for c in tree.co_consts:
            if hasattr(c, "co_code"): inner |= {l for l in lines_of(c) if l != c.co_firstlineno}
        def call(a):
            try: return repr(f(*a))
            except BaseException as error: return "error " + type(error).__name__
        sys.settrace(trace); base = [call(ast.literal_eval(a)) for a in args]; sys.settrace(None)
        values = [list(ast.literal_eval(a)) for a in args]; n = min(map(len, values)); effect = []
        for p in range(n):
            changed = tried = 0
            for i in range(len(values)):
                for j in range(len(values)):
                    if repr(values[i][p]) != repr(values[j][p]):
                        a = list(ast.literal_eval(args[i])); a[p] = list(ast.literal_eval(args[j]))[p]; tried += 1; changed += call(a) != base[i]
            effect.append([tried, changed])
    emit(json.dumps({"effect": effect, "lines": len(inner), "reached": len(inner & seen), "params": list(f.__code__.co_varnames[:f.__code__.co_argcount]) if hasattr(f, "__code__") else []}))
run(json.loads(sys.argv[1]))
'''
def look(item):
    key, code, entry, args = item
    for limits in (dict(deadline_s=4.0, fuel=400_000_000), dict(deadline_s=20.0, fuel=5_000_000_000)):
        try:
            out = run_in_sandbox(["-c", RUNNER, json.dumps([code, entry, args])], memory_bytes=512 * 1024 * 1024, output_bytes=256 * 1024, **limits).stdout
            if out: return key, json.loads(out)
        except Exception: pass
    return key, None
if __name__ == "__main__":
    row = {}
    for f in ("train", "dev", "test"):
        for l in open(f"{O7}/../data/{f}.jsonl"): r = json.loads(l); row[r["task_id"]] = r
    def sources(r):
        if r.get("inputs"): return r["inputs"]
        out = []
        for a in r["test_list"]:
            try: call = next(n for n in ast.walk(ast.parse(a.strip())) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == r["entry_point"]); x = tuple(ast.literal_eval(y) for y in call.args); out.append(repr(x))
            except Exception: pass
        return out
    jobs = []
    if mode == "ref": jobs = [(t, "\n".join(r.get("test_imports") or []) + "\n" + r["code"], r["entry_point"], sources(r)) for t, r in row.items() if r.get("code")]
    else:
        norm = lambda v: [norm(x) for x in v] if isinstance(v, (list, tuple)) else sorted((norm(x) for x in v), key=lambda x: json.dumps(x, sort_keys=True)) if isinstance(v, (set, frozenset)) else {str(k): norm(x) for k, x in v.items()} if isinstance(v, dict) else float(v) if isinstance(v, int) and not isinstance(v, bool) else v
        want = {}
        if mode == "test":
            for r in csv.DictReader(open(f"{O7}/submission-v101.csv")): want.setdefault(r["task_id"], set()).add(json.dumps(norm(json.loads(r["outputs"])), sort_keys=True))
        for k, c in json.load(open(f"{O7}/v89nb/cache/comp_{mode}{'_ek' if mode == 'short2' else '_v101'}.json")).items():
            for v in (c["new"], c["old"]): want.setdefault(k.split("|")[0], set()).add(json.dumps(norm(json.loads(v)), sort_keys=True))
        best = {}
        for k, v in json.load(open(f"{O7}/v89nb/cache/runs_{mode}.json")).items():
            t, code = k.split("\0", 1)
            if t not in want or not v: continue
            try: key = json.dumps(norm([ast.literal_eval(x) if isinstance(x, str) else x for x in v]), sort_keys=True)
            except Exception: continue
            if key in want[t] and ((t, key) not in best or (len(code), code) < (len(best[t, key]), best[t, key])): best[t, key] = code
        jobs = [(f"{t}\0{key}", code, row[t]["entry_point"], sources(row[t])) for (t, key), code in best.items()]; print("results wanted", sum(map(len, want.values())), "with a program", len(jobs))
    with ThreadPoolExecutor(20) as pool: out = dict(pool.map(look, jobs))
    json.dump(out, open(f"{H4}/effect_{mode}.json", "w")); print(mode, len(out), "programs, failed", sum(v is None for v in out.values()))
