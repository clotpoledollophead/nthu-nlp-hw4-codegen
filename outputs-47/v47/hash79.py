"""Idea Q: do V77's winning programs give the same answer under different string-hash seeds? An answer that depends on the seed is luck.
Also reruns every program in plain CPython and compares with the submitted answer (sandbox). Written with Claude."""
import ast, contextlib, csv, io, json, os, resource, subprocess, sys
from collections import defaultdict
sys.path.insert(0, ".")
if len(sys.argv) > 1:  # worker: all programs under this process's hash seed
    import style79 as S, cross79 as X
    V = {r["task_id"]: r for r in map(json.loads, open("../v77v/voted.jsonl"))}; res = {}
    def one(t):
        r, w = os.pipe(); pid = os.fork()
        if pid == 0:
            try:
                os.close(r); resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30)); resource.setrlimit(resource.RLIMIT_CPU, (15, 15)); q = S.test[t]
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    ns = {"__name__": "p"}; exec(compile(V[t]["code"], "p", "exec", dont_inherit=True), ns); o = [X.norm(ns[q["entry_point"]](*ast.literal_eval(a))) for a in q["inputs"]]
                with os.fdopen(w, "w") as f: f.write(json.dumps(o))
            except BaseException as e: pass
            finally: os._exit(0)
        os.close(w)
        with os.fdopen(r) as f: s = f.read()
        os.waitpid(pid, 0); return s
    for t in S.test: res[t] = one(t)
    json.dump(res, open(sys.argv[1], "w")); sys.exit()
D = "/tmp/claude-1037/s/880155380459/scratchpad/hash79"; os.makedirs(D, exist_ok=True); seeds = [0, 1, 2, 3, 4, 5, 6, 7]
P = [subprocess.Popen([sys.executable, __file__, f"{D}/{s}.json"], env=dict(os.environ, PYTHONHASHSEED=str(s))) for s in seeds]
print("exit codes", [p.wait() for p in P]); import style79 as S, try73 as T
F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v77.csv"))}; A = [json.load(open(f"{D}/{s}.json")) for s in seeds]
k = lambda s: T.K(json.loads(s)) if s else "(no output)"
for t, f in F.items():
    v = [k(a[t]) for a in A]
    if len(set(v)) > 1 or v[0] != k(f):
        print(("SEED-DEPENDENT" if len(set(v)) > 1 else "differs from CSV"), t[5:], S.D(S.test[t])[8:150], "| CSV", f[:110], "|", sorted({x[:110] for x in v})[:3])
print("checked", len(F))
