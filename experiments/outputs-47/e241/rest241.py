"""Why do some plain completions still return nothing after the import repair? Groups them by simple properties of the code and shows examples. Usage: rest241.py. Written with Claude."""
from eval241 import *
import ast
from imports241 import add_imports
def kind(code, entry):
    try: T_ = ast.parse(code)
    except SyntaxError: return "syntax error"
    f = [n for n in T_.body if isinstance(n, ast.FunctionDef)]; names = [x.name for x in f]
    if entry not in names: return "other function name"
    e = [x for x in f if x.name == entry][-1]; ret = [n for n in ast.walk(e) if isinstance(n, ast.Return) and n.value is not None]; pr = any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "print" for n in ast.walk(e))
    import builtins
    dfn = {n.id for n in ast.walk(T_) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)} | {n.arg for n in ast.walk(T_) if isinstance(n, ast.arg)} | set(names) | {(a.asname or a.name).split(".")[0] for n in ast.walk(T_) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
    und = sorted({n.id for n in ast.walk(T_) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)} - dfn - set(dir(builtins)))
    return "prints, returns nothing" if pr and not ret else "no return" if not ret else f"undefined names" if und else "error while running or null"
if __name__ == "__main__":
    for m in RAWS:
        C_, ex, tasks = Counter(), {}, {}
        for r in map(json.loads, open(O / f"e233/raw_{m}.jsonl")):
            _, s, t = r["id"].split("|"); row = Q3.ROWS[s][t]
            for x, o in zip(r["texts"], RAWS[m][s][t]):
                if o and not all(v is None for v in o): continue
                c = add_imports(F.cut(x)); k = kind(c, row["entry_point"]); C_[k] += 1; ex.setdefault(k, []).append((s, t, c)); tasks.setdefault(k, Counter())[f"{s}:{t[5:]}"] += 1
        print(f"== {NAMES[m]}: {dict(C_)}"); [print(f"   {k}: {len(v)} tasks, most: {v.most_common(7)}") for k, v in tasks.items()]
        if m == "7b":
            for k in ("error while running or null", "undefined names", "prints, returns nothing"):
                seen = set()
                for s, t, c in ex.get(k, []):
                    if t not in seen and len(seen) < 3: seen.add(t); print(f"--- {k} {s} {t} args {str(Q3.ROWS[s][t]['inputs'][0])[:100]}\n{c[:380]}")
