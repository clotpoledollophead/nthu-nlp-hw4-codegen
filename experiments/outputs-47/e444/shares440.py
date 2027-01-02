"""Shares of the results in one answer file, as e430/shares430.py, and for every result that at least one in twenty programs returns also up to six different programs behind it (for the comparisons of E442 and E448).
Usage: shares440.py KIND IN OUT PROGRAMS   KIND def = continuation after "def name(...):", page = continuation that begins with the program. Generative AI usage: written with help from Claude."""
import json, os, sys
from collections import Counter
KIND, *F = sys.argv[1:]; IN, OUT, PROG = map(os.path.abspath, F); sys.argv = ["x"]; H4 = os.path.dirname(os.path.abspath(__file__)); O4 = os.path.dirname(H4); os.environ.setdefault("TAG", "_v101"); sys.path.insert(0, f"{O4}/v89nb")
from score89 import V
sys.path[:0] = [f"{O4}/{x}" for x in ("e241", "e213", "e221", "e216")]; os.chdir(f"{O4}/e244"); from common213 import ROW, g; from imports241 import add_imports
sig4 = lambda t: ROW[t]["prompt"].split("def ")[-1].split("\n")[0].strip().rstrip(":").strip()
def code(t, x): return add_imports(x.split("\n```")[0].strip("\n") if KIND == "page" else f"def {sig4(t)}:\n" + x.split("\n```")[0].rstrip())
def key(o):
    try: return V.K(o) if o and not V.none(o) else None
    except (OverflowError, ValueError, TypeError): return None
D = {}
for r in map(json.loads, open(IN)): D.setdefault("|".join(r["id"].split("|")[-2:]), []).extend(code(r["id"].split("|")[-1], x) for x in r["texts"])
jobs = sorted({(k.split("|")[1], c) for k, X in D.items() for c in X if c}); print(len(D), "tasks,", len(jobs), "different programs", flush=True)
K = dict(zip(jobs, map(key, g["sandbox_pool"].map(lambda j: g["collect_outputs"](ROW[j[0]], j[1]), jobs)))); S, P = {}, {}
for k, X in D.items():
    t = k.split("|")[1]; S[k] = {r: n / len(X) for r, n in Counter(K.get((t, c)) for c in X).items() if r}
    P[k] = {r: [c for c, _ in Counter(c for c in X if K.get((t, c)) == r).most_common(6)] for r, s in S[k].items() if s >= 0.05}
for f, x in ((OUT, S), (PROG, P)): json.dump(x, open(f + ".new", "w")); os.replace(f + ".new", f)
print(OUT, "written; programs per task", sorted({len(x) for x in D.values()}), "; mean share of programs with a result", round(sum(sum(s.values()) for s in S.values()) / len(S), 3))
