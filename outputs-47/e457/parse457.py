"""E457: runs the versions of both reasoning models and picks the new rivals of the precise descriptions, by the rule written before the outputs (EXPERIMENTS.md, 12-27 08:26): a result that was never compared, differs from our answer and comes from at least two of the four answers; at most three per task, most answers first, then the better place in the lists. Programs that contain an argument of a call are not used.
Go on only if at least one labelled task that version 101 gets wrong gets its right result. Writes new457.json for e442/src442.py. Usage: parse457.py. Generative AI usage: written with help from Claude."""
import ast, csv, json, os, re, sys, io, contextlib
from collections import Counter
H7 = os.path.dirname(os.path.abspath(__file__)); O7 = os.path.dirname(H7); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{O7}/v89nb"); csv.field_size_limit(10**9); buf = io.StringIO()
with contextlib.redirect_stdout(buf): import score89 as S
V, D = S.V, S.L["style"]; _, right = S.labelled("style", "J P R T G".split()); wrong = sorted(set(D) - set(right), key=lambda t: int(t[5:]))
sys.path[:0] = [f"{O7}/{x}" for x in ("e241", "e213", "e221", "e216")]; os.chdir(f"{O7}/e244")
with contextlib.redirect_stdout(buf): from common213 import ROW, g; from imports241 import add_imports
TASKS = {f"{m}|{t}": d for m in ("style", "test") for t, d in json.load(open(f"{H7}/tasks_{m}.json")).items()}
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
    for r in map(json.loads, open(f"{H7}/out457_{model}.jsonl")):
        bad = literals(TASKS[r["id"]]["calls"])
        for n, text in enumerate(r["texts"]):
            for place, b in enumerate(blocks(text)[:5]):
                if any(x in b.replace(" ", "") for x in bad): given += 1; continue
                try: X.setdefault(r["id"], []).append((model, n, place, add_imports(b)))
                except SyntaxError: pass
jobs = sorted({(i.split("|")[1], c) for i, x in X.items() for *_, c in x}); print(len(X), "tasks,", len(jobs), "different programs; not used because they contain an argument:", given, flush=True)
R = dict(zip(jobs, map(key, g["sandbox_pool"].map(lambda j: g["collect_outputs"](ROW[j[0]], j[1]), jobs)))); NEW, stat, hit, hit_any = {}, Counter(), [], []
for i, x in X.items():
    m, t = i.split("|"); known, votes, place, codes = set(TASKS[i]["known"]), {}, {}, {}
    for model, n, p, c in x:
        r = R[t, c]
        if r is None: continue
        votes.setdefault(r, set()).add((model, n)); place[r] = min(place.get(r, 9), p); codes.setdefault(r, []).append(c)
    fresh = [r for r in votes if r not in known]; top = sorted((r for r in fresh if len(votes[r]) >= 2), key=lambda r: (-len(votes[r]), place[r]))[:3]; stat[m, "tasks"] += bool(top); stat[m, "results"] += len(top); stat[m, "any"] += len(fresh)
    if top: NEW[i] = {"groups": [], "new": [codes[r][:6] for r in top]}
    if m == "style" and t in wrong and (ref := V.K(D[t]["ref"])) in votes: hit_any.append((t[5:], len(votes[ref]), "compared before" if ref in known else "new")); hit += [t[5:]] if ref in top else []
print({f"{m} {w}": n for (m, w), n in sorted(stat.items())}); print("labelled tasks that version 101 gets wrong:", " ".join(t[5:] for t in wrong), "| right result in any version:", hit_any, "| among the new rivals:", hit); json.dump(NEW, open(f"{H7}/new457.json", "w")); print("->", "go on" if hit else "stop")
