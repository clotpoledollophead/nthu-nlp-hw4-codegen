"""E424, E426: runs the programs of one answer file in the sandbox and writes the share of every result per task: {"MODE|TASK": {result: share}}. KIND chat = answers with a code block, def = continuations after "def name(...):", page = continuations that begin with the program.
Usage: shares424.py KIND IN OUT. Every different program runs once. Generative AI usage: written with help from Claude."""
import json, os, re, sys
from collections import Counter
KIND, IN, OUT = sys.argv[1:]; IN, OUT = os.path.abspath(IN), os.path.abspath(OUT); sys.argv = ["x"]; H4 = os.path.dirname(os.path.abspath(__file__)); O4 = os.path.dirname(H4); os.environ.setdefault("TAG", "_v101"); sys.path.insert(0, f"{O4}/v89nb")
from score89 import V
sys.path[:0] = [f"{O4}/{x}" for x in ("e241", "e213", "e221", "e216")]; os.chdir(f"{O4}/e244"); from common213 import ROW, g; from imports241 import add_imports
sig4 = lambda t: ROW[t]["prompt"].split("def ")[-1].split("\n")[0].strip().rstrip(":").strip()
def code(t, x):
    if KIND == "chat": return g["clean_code"](x, ROW[t])
    x = x.split("\n```")[0].strip("\n") if KIND == "page" else f"def {sig4(t)}:\n" + x.split("\n```")[0].rstrip()
    return add_imports(x)
def key(o):
    try: return V.K(o) if o and not V.none(o) else None
    except (OverflowError, ValueError, TypeError): return None
D = {}
for r in map(json.loads, open(IN)): D["|".join(r["id"].split("|")[-2:])] = [code(r["id"].split("|")[-1], x) for x in r["texts"]]
jobs = sorted({(k.split("|")[1], c) for k, X in D.items() for c in X if c}); print(len(D), "tasks,", len(jobs), "different programs", flush=True)
K = dict(zip(jobs, map(key, g["sandbox_pool"].map(lambda j: g["collect_outputs"](ROW[j[0]], j[1]), jobs))))
S = {k: {r: n / len(X) for r, n in Counter(K.get((k.split("|")[1], c)) for c in X).items() if r} for k, X in D.items()}
json.dump(S, open(OUT + ".new", "w")); os.replace(OUT + ".new", OUT); print(OUT, "written; mean share of programs with a result", round(sum(sum(s.values()) for s in S.values()) / len(S), 3))
