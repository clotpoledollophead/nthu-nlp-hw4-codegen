"""Whole versions against my own independent solutions (outputs-47/ind-local, not in git; error finding only, never an answer in a submission): agreement per version, and for the tasks that differ
between two versions which one my own answer supports. Usage: mine88.py NEW.csv OLD.csv [MORE.csv ...]. Written with Claude."""
import ast, copy, csv, json, os, signal, sys
A = [os.path.abspath(p) for p in sys.argv[1:]]; H = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(H, "../v47")); sys.path[:0] = [os.getcwd(), "../ind-local"]; sys.argv = sys.argv[:1]; csv.field_size_limit(10**9)
import style79 as T
import b as B
S = B.S if hasattr(B, "S") else __import__("a").S; KNOWN = set("106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243 652 218 899 838 907 128 241 452".split())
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
signal.signal(signal.SIGALRM, boom); own = {}
for t in T.test:
    k = int(t[5:])
    if k not in S: continue
    try:
        signal.alarm(3); out = []
        for s in T.test[t]["inputs"]: a = ast.literal_eval(s) if s.strip() != "()" else (); out.append(js(S[k](*copy.deepcopy(a if isinstance(a, tuple) else (a,)))))
        signal.alarm(0); own[t] = out
    except Exception: signal.alarm(0)
rd = lambda p: {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(p))}; F = {os.path.basename(p): rd(p) for p in A}
for n, f in F.items(): print(f"{n:28s} same as my own answer: {sum(same(own[t], f[t]) for t in own)} of {len(own)} | without the 24 affected tasks {sum(same(own[t], f[t]) for t in own if t[5:] not in KNOWN)} of {sum(t[5:] not in KNOWN for t in own)}")
if len(A) > 1:
    n, o = list(F.values())[:2]; D = [t for t in own if not same(n[t], o[t])]; g = lambda L: " ".join(t[5:] + ("*" if t[5:] in KNOWN else "") for t in L); print(f"{len(D)} tasks differ (* = affected) | mine agrees with the new one: {g([t for t in D if same(own[t], n[t])])} | with the old one: {g([t for t in D if same(own[t], o[t])])} | with neither: {g([t for t in D if not same(own[t], n[t]) and not same(own[t], o[t])])}")
