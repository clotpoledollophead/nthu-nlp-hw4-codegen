"""E459: for every comparison of the short descriptions the two programs (the shortest one behind each result, without comments and docstrings) and the calls with both results as the judge sees them, but without the description. Env SRC, TAG, NEW_RIVALS as for collect89.py; the numbers of the comparisons are those of dump452.py (first set) or dump455.py (new results, "n0", "n1", ...).
Usage: dump459.py MODE first|new -> pairs_MODE_first.json / pairs_MODE_new.json {number: {"task", "new", "old", "code_new", "code_old", "shown": {order: calls with Result A and Result B}}}. Generative AI usage: written with help from Claude."""
import ast, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(H); f = os.path.join(O, "v89nb", "collect89.py"); mode, part = sys.argv[1:3]; sys.argv = [f, mode]; space = {"__name__": "__main__", "__file__": f}; os.chdir(os.path.dirname(f))
exec(compile(open(f).read(), f, "exec"), space)
g, key = space["g"], space["key"]; own = g["OWN_WORDING"]
def bare(code):
    """The program without comments and docstrings, which often repeat the description."""
    try: tree = ast.parse(code)
    except SyntaxError: return None
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module, ast.AsyncFunctionDef)) and node.body and isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], "value", None), ast.Constant) and isinstance(node.body[0].value.value, str): node.body = node.body[1:] or [ast.Pass()]
    return ast.unparse(tree)
best, count, N, lost = {}, {}, {}, 0
def programs(row):
    t = row["task_id"]
    if t not in best:
        _, found = g["rivals"](row); best[t] = {k: min(filter(None, map(bare, codes)), key=lambda c: (len(c), c), default=None) for k, codes in found.items()}
    return best[t]
for k, p in g["PAIRS"].items():
    t = k.split("|")[0]
    if t not in own: continue
    if part == "new":
        if p["key"] not in g["FRESH"].get(t, ()): continue
        count[t] = count.get(t, -1) + 1; name = f"{t}|n{count[t]}"
    else: name = k
    answer = g["answer_key"](g["FINAL"][t][1]); P = programs(p["row"]); a, b = P.get(answer), P.get(p["key"])
    if not a or not b: lost += 1; continue
    texts = {o: g["compare_text"](p, o, 4).split("for example:\n\n", 1)[1] for o in g["ORDERS2"]}
    N[name] = {"task": t, "new": p["key"], "old": key(g["FINAL"][t][1]), "code_new": b, "code_old": a, "shown": texts}
json.dump(N, open(f"{H}/pairs_{mode}_{part}.json", "w")); print("written:", mode, part, len(N), "comparisons | without a program:", lost)
