"""E229: cheap signals from single forward passes, for every disputed labelled task (both wordings) and the affected tasks. Run in e226/. Two kinds of items -> ../e229/probe_in.jsonl:
  let = the pick questions kb, W, K and KW of E226 (4 orders each); the model does not reason, the probability of every option letter is read off,
  rev = how likely is the description, given a program that returns this option's results (4 solved tasks as examples; comments and names of local variables are removed, so that only what the
        program does counts); up to 3 programs per option. With the argument test: the 260 disputed test tasks -> probe_test_in.jsonl. The same text for every task. Written with Claude."""
import ast, sys
sys.path.insert(0, "."); from prep226 import *
OUT = H.parent / "e229"; ALL = {}; TEST = "test" in sys.argv[1:]
for s, t, c, k in json.load(open(O / f"e227/all227{'t' if TEST else ''}.json")): ALL.setdefault((s, t), {}).setdefault(k, []).append(c)
class Plain(ast.NodeTransformer):
    """Removes docstrings and gives local variables neutral names; parameters, functions and modules keep theirs."""
    def __init__(self, keep): self.keep, self.names = keep, {}
    def visit_Name(self, n):
        if n.id in self.keep: return n
        return ast.copy_location(ast.Name(id=self.names.setdefault(n.id, f"v{len(self.names) + 1}"), ctx=n.ctx), n)
def plain(code):
    try: T = ast.parse(code)
    except SyntaxError: return None
    import builtins
    stored = {n.id for n in ast.walk(T) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}; args = {a.arg for n in ast.walk(T) if isinstance(n, ast.arguments) for a in n.args + n.kwonlyargs}; keep = ({n.id for n in ast.walk(T) if isinstance(n, ast.Name)} - stored) | args | set(dir(builtins))
    for n in ast.walk(T):
        if isinstance(n, (ast.FunctionDef, ast.Module)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str): n.body = n.body[1:] or [ast.Pass()]
    try: return ast.unparse(Plain(keep).visit(T))
    except Exception: return None
desc = lambda text: re.sub(r"\s*https?://\S+|\s*geeksforgeeks\S+", "", " ".join(text.split("\n\nImplement")[0].split()))
def shots(row, k=4):
    P = [f"Program:\n```python\n{plain(e['code'])}\n```\nDescription: {desc(RAW[e['task_id']]['prompt'])}" for e in g["similar_examples"](row, 12) if plain(e["code"]) and len(e["code"]) < 900][:k]; assert len(P) == k; return "Short Python programs, each with the description its author wrote for it.\n\n" + "\n\n".join(P) + "\n\n"
if __name__ == "__main__":
    items = []; R = {"orig": ROW, "style": VAL, "known": ROW, "test": ROW}
    for s in ("test",) if TEST else ("orig", "style", "known"):
        opt = json.load(open(H / (Q[s] + ".options.json"))); files = {"kb": OLD[s], "W": f"{s[0]}_W.jsonl", "K": f"{s[0]}_K.jsonl", "KW": f"{s[0]}_KW.jsonl"}
        for kind, f in files.items():
            if (H / f).exists():
                for r in map(json.loads, open(H / f)): items.append({"id": f"let|{kind}|{s}|{r['id'][2:]}", "messages": r["messages"]})
        for t, q in opt.items():
            head, d = shots(R[s][t]), desc(R[s][t]["prompt"])
            for i, o in enumerate(q["options"]):
                P = sorted({p for p in map(plain, ALL[s, t][V.K(o)]) if p}, key=lambda c: (len(c), c))[:3]; assert P, (s, t, i)
                for j, p in enumerate(P): items.append({"id": f"rev|{s}|{t}|{i}|{j}", "prefix": head + f"Program:\n```python\n{g['shorten'](p, 1500)}\n```\nDescription:", "target": " " + d})
    (OUT / ("probe_test_in.jsonl" if TEST else "probe_in.jsonl")).write_text("".join(json.dumps(x) + "\n" for x in items)); from collections import Counter
    print(len(items), Counter(tuple(x["id"].split("|")[:3 if x["id"].startswith("let") else 2]) for x in items)); print(next(x for x in items if x["id"].startswith("rev"))["prefix"][-900:] + next(x for x in items if x["id"].startswith("rev"))["target"])
