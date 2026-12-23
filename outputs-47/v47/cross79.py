"""Ideas B + C: run every chosen test program (V77) and every train/dev reference program on the inputs of all other test tasks with the
same number of arguments. A related program that gives a losing candidate instead of V77's answer is a hint of a different convention.
No test labels. Runs on the CPU with time and memory limits. Written with Claude."""
import ast, contextlib, difflib, inspect, io, json, os, re, resource, signal, sys, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, ".")
import style79 as S, try73 as T
V = {r["task_id"]: r for r in map(json.loads, open("../v77v/voted.jsonl"))}
progs = [(t, S.test[t]["entry_point"], V[t]["code"], "test") for t in S.test if V.get(t, {}).get("code")] + [(t, r["entry_point"], r["code"], "ref") for t, r in S.solved.items()]
inputs = {t: r["inputs"] for t, r in S.test.items()}
def norm(v, d=0):
    if d > 12: raise ValueError
    if isinstance(v, (set, frozenset)): return sorted((norm(x, d + 1) for x in v), key=lambda x: json.dumps(x, sort_keys=True))
    if isinstance(v, (list, tuple)): return [norm(x, d + 1) for x in v]
    if isinstance(v, dict): return {str(k): norm(x, d + 1) for k, x in v.items()}
    if v is None or isinstance(v, (bool, int, float, str)): return v
    raise TypeError
class Late(BaseException): pass
def late(*a): raise Late()
def child(p, fd):
    resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30)); resource.setrlimit(resource.RLIMIT_CPU, (25, 25)); resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))
    out = os.fdopen(fd, "w"); null = open(os.devnull, "w"); os.dup2(null.fileno(), 1); os.dup2(null.fileno(), 2); sys.stdin = io.StringIO("")
    signal.signal(signal.SIGALRM, late); sys.setrecursionlimit(3000); t, entry, code, _ = p; ns = {"__name__": "p"}
    try:
        signal.setitimer(signal.ITIMER_REAL, 3)
        with contextlib.redirect_stdout(io.StringIO()): exec(compile(code, "p", "exec", dont_inherit=True), ns)
        f = ns[entry]; ps = [q for q in inspect.signature(f).parameters.values() if q.kind in (0, 1)]; lo = sum(q.default is q.empty for q in ps); hi = len(ps)
        signal.setitimer(signal.ITIMER_REAL, 0)
    except BaseException: signal.setitimer(signal.ITIMER_REAL, 0); return
    for u, ins in inputs.items():
        try: args = [ast.literal_eval(a) for a in ins]
        except Exception: continue
        if not all(lo <= len(a) <= hi for a in args): continue
        try:
            signal.setitimer(signal.ITIMER_REAL, 0.25)
            with contextlib.redirect_stdout(io.StringIO()): o = json.dumps([norm(f(*a)) for a in args])
            signal.setitimer(signal.ITIMER_REAL, 0)
            if len(o) < 20000: out.write(json.dumps([u, o]) + "\n"); out.flush()
        except BaseException: signal.setitimer(signal.ITIMER_REAL, 0)
def one(p):
    r, w = os.pipe(); pid = os.fork()
    if pid == 0:
        try: os.close(r); child(p, w)
        except BaseException: pass
        finally: os._exit(0)
    os.close(w)
    with os.fdopen(r) as f: data = f.read()
    os.waitpid(pid, 0); res = []
    for l in data.splitlines():
        try: res.append(json.loads(l))
        except Exception: break
    return res
if __name__ == "__main__":
    t0 = time.time()
    with ThreadPoolExecutor(16) as ex: R = list(ex.map(one, progs))
    json.dump([[p[0], p[3], r] for p, r in zip(progs, R)], open("../v78/cross79.json", "w")); print("programs", len(progs), "task results", sum(map(len, R)), f"{time.time()-t0:.0f} s")
