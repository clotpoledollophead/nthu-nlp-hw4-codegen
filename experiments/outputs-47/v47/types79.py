"""Idea L: census of the raw Python types V77's programs return, to find answer categories whose text form could differ from the
grader's (sets, dictionaries with non-string keys, iterators, complex numbers, ...). Written with Claude."""
import ast, contextlib, io, json, os, resource, signal, sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, ".")
import style79 as S
V = {r["task_id"]: r for r in map(json.loads, open("../v77v/voted.jsonl"))}
def census(v, top, c, d=0):
    n = type(v).__name__
    if d > 8: return
    if isinstance(v, dict):
        ks = {type(k).__name__ for k in v}; c.add(("top " if top else "in ") + n + "[" + "/".join(sorted(ks)) + "]")
        for x in v.values(): census(x, False, c, d + 1)
    elif isinstance(v, (list, tuple, set, frozenset)):
        c.add(("top " if top else "in ") + n)
        for x in v: census(x, False, c, d + 1)
    else: c.add(("top " if top else "in ") + n)
def child(t, fd):
    resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30)); resource.setrlimit(resource.RLIMIT_CPU, (20, 20)); r = S.test[t]; res = []
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        ns = {"__name__": "p"}; exec(compile(V[t]["code"], "p", "exec", dont_inherit=True), ns)
        for a in r["inputs"]:
            c = set(); v = ns[r["entry_point"]](*ast.literal_eval(a)); census(v, True, c); res.append([sorted(c), repr(v)[:160]])
    os.write(fd, json.dumps(res).encode())
def one(t):
    r, w = os.pipe(); pid = os.fork()
    if pid == 0:
        try: os.close(r); child(t, w)
        except BaseException as e: os.write(w, json.dumps("error " + type(e).__name__).encode())
        finally: os._exit(0)
    os.close(w)
    with os.fdopen(r) as f: s = f.read()
    os.waitpid(pid, 0); return t, json.loads(s) if s else "killed"
if __name__ == "__main__":
    with ThreadPoolExecutor(12) as ex: R = dict(ex.map(one, S.test))
    json.dump(R, open("../v78/types79.json", "w")); g = defaultdict(list)
    for t, x in R.items():
        if isinstance(x, str): g[x].append(t[5:]); continue
        for k in {k for c, _ in x for k in c}: g[k].append(t[5:])
    for k, v in sorted(g.items(), key=lambda z: -len(z[1])): print(f"{k:34s} {len(v):4d}", v if len(v) <= 34 else "")
