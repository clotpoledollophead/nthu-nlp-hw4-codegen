"""E452: runs the versions of both reasoning models and picks the new rivals. Rule (written before the outputs): a result that was never compared, differs from our answer and comes from at least two of the four answers (two per model); at most three per task, most answers first, then the better place in the lists. Programs that contain an argument of a call are not used.
Go on with the comparisons only if at least two labelled or practice tasks that are wrong now get their right result. Writes new452.json ({"MODE|TASK": {"groups": [], "new": [[programs of one result], ...]}} for src448.py-like sources). Usage: parse452.py. Generative AI usage: written with help from Claude."""
import ast, json, math, os, re, sys, io, contextlib
from collections import Counter
H5 = os.path.dirname(os.path.abspath(__file__)); O5 = os.path.dirname(H5); sys.argv = ["x"]; sys.path.insert(0, f"{O5}/night"); buf = io.StringIO()
with contextlib.redirect_stdout(buf): import eval445 as E
V, L = E.V, E.L; sys.path[:0] = [f"{O5}/{x}" for x in ("e241", "e213", "e221", "e216")]; os.chdir(f"{O5}/e244")
with contextlib.redirect_stdout(buf): from common213 import ROW, g; from imports241 import add_imports
TASKS = {f"{m}|{t}": d for m in ("orig", "short2", "test") for t, d in json.load(open(f"{H5}/tasks_{m}.json")).items()}
def literals(calls):
    """Long literals of the calls: a program that contains one of them was written for the calls."""
    out = set()
    for c in calls:
        try: args = ast.parse(c.strip(), mode="eval").body.args
        except (SyntaxError, AttributeError): continue
        out |= {ast.unparse(a).replace(" ", "") for a in args if len(ast.unparse(a).replace(" ", "")) >= 8}
    return out
def blocks(text): return [b.strip("\n") for b in re.findall(r"```(?:python|py)?[ \t]*\n(.*?)```", text, re.S) if "def " in b]
def key(o):
    try: return V.K(o) if o and not V.none(o) else None
    except (OverflowError, ValueError, TypeError): return None
X, given = {}, 0
for model in ("q3", "q35"):
    for r in map(json.loads, open(f"{H5}/out452_{model}.jsonl")):
        bad = literals(TASKS[r["id"]]["calls"])
        for n, text in enumerate(r["texts"]):
            for place, b in enumerate(blocks(text)[:5]):
                if any(x in b.replace(" ", "") for x in bad): given += 1; continue
                try: X.setdefault(r["id"], []).append((model, n, place, add_imports(b)))
                except SyntaxError: pass
jobs = sorted({(i.split("|")[1], c) for i, x in X.items() for *_, c in x}); print(len(X), "tasks,", len(jobs), "different programs; not used because they contain an argument:", given, flush=True)
R = dict(zip(jobs, map(key, g["sandbox_pool"].map(lambda j: g["collect_outputs"](ROW[j[0]], j[1]), jobs))))
base = {m: E.changes(E.OLD, E.F_old, m, "R0", math.log(3)) for m in ("orig", "short2")}; NEW, TOP, stat, hit, hit_any, wrong = {}, {}, Counter(), [], [], 0
for i, x in X.items():
    m, t = i.split("|"); known = {json.dumps(k) if not isinstance(k, str) else k for k in TASKS[i]["known"]}; votes, place, codes = {}, {}, {}
    for model, n, p, c in x:
        r = R[t, c]
        if r is None: continue
        votes.setdefault(r, set()).add((model, n)); place[r] = min(place.get(r, 9), p); codes.setdefault(r, []).append(c)
    fresh = [r for r in votes if r not in known and r not in TASKS[i]["known"]]; top = sorted((r for r in fresh if len(votes[r]) >= 2), key=lambda r: (-len(votes[r]), place[r]))[:3]; NEW[i] = {"groups": [], "new": [codes[r][:6] for r in top]}; TOP[i] = top; stat[m, "tasks"] += bool(top); stat[m, "results"] += len(top); stat[m, "any"] += len(fresh)
    if m != "test" and (m, t) in E.TASKS:
        ref = V.K(L[m][t]["ref"]); answer = V.K(json.loads(base[m][t][1]["new"])) if t in base[m] else V.K(L[m][t]["answer"])
        if answer != ref and ref not in TASKS[i]["known"]: wrong += 1; hit += [(m, t[5:], len(votes[ref]))] if ref in top else []; hit_any += [(m, t[5:], len(votes[ref]))] if ref in votes else []
print({f"{m} {w}": n for (m, w), n in sorted(stat.items())}); print("wrong now and right result never compared:", wrong, "| right result in any version:", hit_any, "| among the new rivals:", hit); json.dump(NEW, open(f"{H5}/new452.json", "w")); json.dump(TOP, open(f"{H5}/keys452.json", "w")); print("->", "go on" if len(hit) >= 2 else "stop")
