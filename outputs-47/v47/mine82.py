"""V80 against the independent answers in ../ind-local (error finding only, never for a submission): coverage and disagreements. Written with Claude."""
import ast, copy, csv, json, sys, signal
sys.path.insert(0, "../ind-local")
import style79 as T
import b as B
S = B.S if hasattr(B, "S") else __import__("a").S
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
def js(v):
    if isinstance(v, (set, frozenset)): return sorted((js(x) for x in v), key=lambda x: json.dumps(x, sort_keys=True))
    if isinstance(v, (list, tuple)): return [js(x) for x in v]
    if isinstance(v, dict): return {str(k) if not isinstance(k, str) else k: js(x) for k, x in v.items()}
    return v
def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None or isinstance(a, str) or isinstance(b, str): return a == b and type(a) == type(b)
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a == b or abs(a - b) <= 1e-9 * max(1, abs(a), abs(b))
    if isinstance(a, list) and isinstance(b, list): return len(a) == len(b) and all(map(same, a, b))
    if isinstance(a, dict) and isinstance(b, dict): return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    return False
def boom(*_): raise TimeoutError
signal.signal(signal.SIGALRM, boom)
none, diff, ok, fail = [], [], 0, []
for t in F:
    k = int(t[5:])
    if k not in S: none.append(t[5:]); continue
    out = []
    try:
        signal.alarm(3)
        for s in T.test[t]["inputs"]:
            a = ast.literal_eval(s) if s.strip() != "()" else ()
            out.append(js(S[k](*copy.deepcopy(a if isinstance(a, tuple) else (a,)))))
        signal.alarm(0)
    except Exception as e: signal.alarm(0); fail.append((t[5:], repr(e)[:60])); continue
    if same(out, F[t]): ok += 1
    else: diff.append((t, out))
print("same", ok, "| differ", len(diff), "| failed", fail, "| no own answer", len(none), none)
for t, o in diff: print(f"== {t[5:]} [{'original' if T.original(T.D(T.test[t])) > 0 else 'reworded'}] {T.D(T.test[t])[17:260]}".replace("\n", " ")); print("     in ", str(T.test[t]["inputs"])[:230]); print("     V80", json.dumps(F[t])[:200]); print("     own", json.dumps(o)[:200])
