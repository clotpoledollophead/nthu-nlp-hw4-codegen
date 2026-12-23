"""Idea I: an integer argument that equals the length of a list/string argument in most inputs is a size. Where it differs in some input
(or where the chosen program never uses an argument), a reference that loops to n gives another answer. Written with Claude."""
import ast, csv, json, re, sys
sys.path.insert(0, ".")
import style79 as S
V = {r["task_id"]: r for r in map(json.loads, open("../v77v/voted.jsonl"))}
F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v77.csv"))}
def params(code, entry):
    for n in ast.walk(ast.parse(code)):
        if isinstance(n, ast.FunctionDef) and n.name == entry:
            used = {x.id for b in n.body for x in ast.walk(b) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Load)}
            return [(a.arg, a.arg in used) for a in n.args.args]
    return []
size = unused = 0
for t, r in S.test.items():
    try: A = [ast.literal_eval(x) for x in r["inputs"]]; P = params(V[t]["code"], r["entry_point"])
    except Exception as e: print("  skip", t, type(e).__name__); continue
    m = min(map(len, A)); notes = []
    for j in range(m):
        if not all(isinstance(a[j], int) and not isinstance(a[j], bool) for a in A): continue
        for i in range(m):
            if i != j and all(hasattr(a[i], "__len__") for a in A):
                eq = [len(a[i]) == a[j] for a in A]
                if any(eq) and sum(eq) >= len(A) / 2:
                    size += 1
                    if not all(eq): notes.append(f"size arg {P[j] if j < len(P) else j}: len vs n = {[(len(a[i]), a[j]) for a in A]}")
    dead = [p for p, u in P if not u]
    if dead: unused += 1
    if notes: print(f"* {t[5:]} {S.original(S.D(r)):+.0f} {S.D(r)[8:200]} | {str(r['inputs'])[:200]} | {notes} | unused {dead} -> {F[t][:100]}")
    elif dead and not re.search(r"^(n|size|arr_size|N|l|length|m)$", dead[0]): print(f"  unused {dead} {t[5:]} {S.original(S.D(r)):+.0f} {S.D(r)[8:170]} | {str(r['inputs'])[:150]} -> {F[t][:90]}")
print("size arguments", size, "| tasks with an unused argument", unused)
