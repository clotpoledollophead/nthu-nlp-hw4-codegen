"""Labelled tasks: does the reference code return the same kind of value as the right side of its assert (true/false against 1/0, int against float, list against tuple or set)? Only the homework's own train/dev files are run. Written with help from Claude."""
import ast, copy, json, os, signal
from collections import Counter
HT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = [json.loads(l) for f in ("train", "dev") for l in open(f"{HT}/../data/{f}.jsonl")]
def kind(v): return type(v).__name__ if not isinstance(v, (list, tuple)) or not v else f"{type(v).__name__}[{'/'.join(sorted({kind(x) for x in v}))[:40]}]"
def stop(*_): raise TimeoutError
signal.signal(signal.SIGALRM, stop); C, bad = Counter(), []
for r in T:
    g = {}
    try: signal.alarm(5); exec("\n".join(r.get("test_imports") or []) + "\n" + r["code"], g)
    except Exception as e: bad.append((r["task_id"], "code", repr(e)[:80])); continue
    finally: signal.alarm(0)
    seen = []
    for a in r["test_list"]:
        n = ast.parse(a.strip()).body[0].test
        if not (isinstance(n, ast.Compare) and len(n.ops) == 1 and isinstance(n.ops[0], ast.Eq)): seen.append(("no ==", ast.unparse(n)[:80])); continue
        try:
            signal.alarm(5); left = eval(compile(ast.Expression(n.left), "l", "eval"), g); right = eval(compile(ast.Expression(n.comparators[0]), "r", "eval"), g)
        except Exception as e: seen.append(("error", repr(e)[:60])); continue
        finally: signal.alarm(0)
        seen.append(("same" if kind(left) == kind(right) else "other", f"{kind(left)} -> assert {kind(right)}", repr(left)[:50], repr(right)[:50]))
    k = "other" if any(x[0] == "other" for x in seen) else seen[0][0]; C[k] += 1
    if k != "same": bad.append((r["task_id"], r["entry_point"], [x for x in seen if x[0] != "same"][:2]))
print(len(T), "labelled tasks:", dict(C))
for x in bad: print("  ", *x)
