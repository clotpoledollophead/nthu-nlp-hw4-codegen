"""E405: identical programs as a sign of memory. The 7B's plain completions of step 8 (six prompt forms, 40 programs each) are grouped by their result. If it remembers the author's program, it writes the same text again and again; if it works the program out, the texts differ.
For every comparison of a short description: D = mean over the six forms of (programs in the largest group of identical texts with the other result - the same for the present answer) / 40; S = the same with groups counted squared (chance that two random programs are identical AND give this result); K = difference of the concentration (largest group / all programs with this result).
Text = the program without comments, docstrings, blank lines and with the spacing of ast.unparse. Usage: MODE=short2|orig|test dup405.py -> dup_MODE.json. Uses collect89.py (its variables after the run). Written with Claude."""
import ast, json, os, sys
from collections import Counter, defaultdict
HERE5 = os.path.dirname(os.path.abspath(__file__)); O5 = os.path.dirname(HERE5); MODE5 = os.environ["MODE"]; os.environ.update(TAG="_e405", DUMP="with_rules,without_rules", SRC="../v99nb/base99.py", DROP="143 159 452 857 838"); sys.argv = ["collect89.py", MODE5]; os.chdir(f"{O5}/v89nb"); __file__ = f"{O5}/v89nb/collect89.py"
exec(compile(open(__file__).read(), "collect89.py", "exec"), globals())
def plain_text(code):
    try: tree = ast.parse(code)
    except Exception: return "?" + "".join(code.split())
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.Module)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str): n.body = n.body[1:] or [ast.Pass()]
    return ast.unparse(tree)
out5, memo5 = {}, {}
for k, p in P.items():
    t = k.split("|")[0]
    if t not in g["OWN_WORDING"]: continue
    if t not in memo5:
        memo5[t] = []
        for codes in [g["PLAIN_CODES"][t], *g.get("RECALLED", {}).get(t, [])]:
            groups = defaultdict(Counter)
            for c, o in zip(codes, g["run_codes"](p["row"], codes)):
                if c and o and not g["all_none"](o): groups[key(o)][plain_text(c)] += 1
            memo5[t].append((max(len(codes), 1), {r: dict(x) for r, x in groups.items()}))
    old5 = key(g["FINAL"][t][1]); top = lambda x: max(x.values(), default=0); F = memo5[t]
    f = lambda r, what: [what(x.get(r, {}), n) for n, x in F]
    D5 = [a - b for a, b in zip(f(p["key"], lambda x, n: top(x) / n), f(old5, lambda x, n: top(x) / n))]; S5 = [a - b for a, b in zip(f(p["key"], lambda x, n: sum(v * v for v in x.values()) / n / n), f(old5, lambda x, n: sum(v * v for v in x.values()) / n / n))]
    pool = lambda r: sum((Counter(x.get(r, {})) for _, x in F), Counter()); a, b = pool(p["key"]), pool(old5); con = lambda x: top(x) / sum(x.values()) if sum(x.values()) >= 3 else None; ka, kb = con(a), con(b)
    out5[k] = {"new": p["key"], "old": old5, "D": sum(D5) / len(D5), "S": sum(S5) / len(S5), "K": None if ka is None or kb is None else ka - kb, "n_new": sum(a.values()), "n_old": sum(b.values()), "top_new": top(a), "top_old": top(b), "all": sum(n for n, _ in F), "text_new": max(a, key=a.get) if a else "", "text_old": max(b, key=b.get) if b else ""}
json.dump(out5, open(f"{HERE5}/dup_{MODE5}.json", "w")); print(MODE5, len(out5), "comparisons")
