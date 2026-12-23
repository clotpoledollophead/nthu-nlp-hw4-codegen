"""E278, second part: program-only layouts whose examples keep the original train/dev sentences (d: the program as it was written, the layout of E273; f: neutral local names). Written after the results-only form had
failed (separation 0.46). The rest of this file is rev278.py: E278: the reverse direction of E273 without the words that a candidate program has copied from the description. Weakness found in E273: the candidates were written from the description, so their variable names and literals
repeat its words, and the likelihood rewards the copy instead of the behaviour (391: the keys "id", "name"; 709). Two layouts, both the same for every task:
  a  the typical programs of a result with neutral local names (x1, x2, ...; the given signature stays) and up to three calls with what the program returns,
  b  only the calls and the results, no program at all.
The solved examples in front (train/dev tasks similar to the description, never the task itself) have the same layout; their calls come from their own asserts. Nothing is generated, nothing is trained.
  c, e  like b and a, but the examples keep the original sentences of the train/dev tasks also for the exact descriptions (a and b show the exact versions that were written for the validation set, which the final notebook
        should not need).
Usage: rev278.py make -> rev_in.jsonl;  rev278.py read IN.jsonl=OUT.jsonl[+IN=OUT...] OUT_PREFIX [LAYOUTS] -> signal per pair, as in E273 (mean difference over all files and layouts). Written with Claude."""
import os, sys; ARGR = [a if "=" not in a else "+".join("=".join(os.path.abspath(p) for p in x.split("=")) for x in a.split("+")) for a in sys.argv[1:]]; ARGR[1:2] = [ARGR[1]] if len(ARGR) > 1 else []; CW = os.getcwd()
HW = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0], "none"]; sys.path.insert(0, os.path.join(HW, "../e273")); from reverse273 import *
import ast, builtins
SIG = {}
class Neutral(ast.NodeTransformer):
    """Local names become x1, x2, ... in the order of their first appearance; the asked function, its parameters, imports and builtins stay."""
    def __init__(s, tree, entry):
        keep = {entry}; s.m = {}
        for n in ast.walk(tree):
            if isinstance(n, (ast.Import, ast.ImportFrom)): keep |= {(a.asname or a.name).split(".")[0] for a in n.names}
            if isinstance(n, ast.FunctionDef) and n.name == entry: keep |= {a.arg for a in n.args.args + n.args.kwonlyargs + n.args.posonlyargs + [x for x in (n.args.vararg, n.args.kwarg) if x]}
        found = [(n.lineno, n.col_offset, n.name) for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.ClassDef))] + [(n.lineno, n.col_offset, n.id) for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)] + [(n.lineno, n.col_offset, n.arg) for n in ast.walk(tree) if isinstance(n, ast.arg)] + [(n.lineno, n.col_offset, n.name) for n in ast.walk(tree) if isinstance(n, ast.ExceptHandler) and n.name]
        for *_, name in sorted(found):
            if name not in keep and name != "_" and name not in s.m: s.m[name] = f"x{len(s.m) + 1}"
    def visit_Name(s, n): n.id = s.m.get(n.id, n.id); return n
    def visit_arg(s, n): n.arg = s.m.get(n.arg, n.arg); n.annotation = None; return n
    def visit_FunctionDef(s, n): n.name = s.m.get(n.name, n.name); n.returns = None; s.generic_visit(n); return n
    def visit_ClassDef(s, n): n.name = s.m.get(n.name, n.name); s.generic_visit(n); return n
    def visit_ExceptHandler(s, n): n.name = s.m.get(n.name, n.name); s.generic_visit(n); return n
    def visit_Call(s, n):
        if isinstance(n.func, ast.Name) and n.func.id in s.m:
            for k in n.keywords: k.arg = s.m.get(k.arg, k.arg)
        s.generic_visit(n); return n
    def visit_Global(s, n): n.names = [s.m.get(x, x) for x in n.names]; return n
    visit_Nonlocal = visit_Global
def neutral(code, entry):
    tree = ast.parse(program(code)); return ast.unparse(Neutral(tree, entry).visit(tree))
def asserted(row, most=3):
    """Calls and expected results of a train/dev task, from its own asserts of the form f(...) == value."""
    L = []
    for a in json.loads(row["test_list"]) if isinstance(row["test_list"], str) else row["test_list"]:
        try: c = ast.parse(a).body[0].test
        except (SyntaxError, IndexError, AttributeError): continue
        if isinstance(c, ast.Compare) and isinstance(c.left, ast.Call) and getattr(c.left.func, "id", "") == row["entry_point"] and len(c.ops) == 1 and isinstance(c.ops[0], ast.Eq): L.append(f"{short9(ast.unparse(c.left))} -> {short9(ast.unparse(c.comparators[0]))}")
    return L[:most]
def layout(how, code, calls, text): return f"Program:\n```python\n{code}\n```\nDescription:{text}"
def front(row, w, how, most=6):
    ok = set(json.load(open(O / "e251/pairs251.json"))["proven"]); out, seen = [], set()
    for e in g["similar_examples"](row, 200):
        t = e["task_id"]
        if t not in ok or t == row["task_id"] or t in seen or len(ROW[t]["code"]) >= 900 or not (c := asserted(ROW[t])): continue
        seen.add(t); out.append(layout(how, neutral(ROW[t]["code"], ROW[t]["entry_point"]) if how == "f" else program(ROW[t]["code"]), c, " " + text_of(ROW[t])))
        if len(out) == most: break
    return INTRO2[how] + "\n\n".join(out[::-1]) + "\n\n"
INTRO2 = {"a": "Programs of one collection with some calls, each followed by the sentence that says exactly what its function returns.\n\n", "b": "Calls of functions of one collection and what they return, each group followed by the sentence that says exactly what the function returns.\n\n"}; INTRO2["d"] = INTRO2["f"] = INTRO
def results(wt, keys):
    """{result key: {input number: typed result}} for the inputs on which any result differs from V87's; where a result does not differ, V87's typed result stands."""
    old, new = {}, {}
    for k, p in P9.items():
        if k.startswith(wt + "|") and k in T9: old.update(T9[k]["v87"]); new.setdefault(V9.K(p["other"]), {}).update(T9[k]["other"]); base = V9.K(p["v87"])
    return {k: old if k == base else {**old, **new[k]} for k in keys if k == base or k in new} if new else {}
if __name__ == "__main__" and ARGR[0] == "make":
    sys.path.insert(0, f"{O}/e248"); os.chdir(f"{O}/e248"); from eval248 import V as V9
    C, rows, n = json.load(open(f"{HV}/codes273.json")), [], Counter()
    for wt, R in C.items():
        w, t = wt.split("|")
        if w == "test" and LM9["test"][t] >= LM9["cut"]: continue
        row = row_of(w, t); T = results(wt, R); F = {h: front(row, w, h) for h in "df"} if T else {}; text = " " + text_of(row); call = lambda i: row["entry_point"] + re.sub(r",\s*\)$", ")", inputs[int(i)].strip()); inputs = json.loads(row["inputs"]) if isinstance(row["inputs"], str) else row["inputs"]
        both = [i for i in set.intersection(*map(set, T.values())) if all(T[k][i] is not None for k in T)] if T else []
        if not both: n["no common calls"] += 1; continue
        show = sorted(sorted(both, key=lambda i: (-len({V9.K([T[k][i]]) for k in T}), len(inputs[int(i)]) + sum(len(short9(T[k][i])) for k in T) / len(T), int(i)))[:3], key=int)
        for j, (k, L) in enumerate(R.items()):
            if k not in T: n["result without typed form"] += 1; continue
            calls = [f"{short9(call(i))} -> {short9(T[k][i])}" for i in show]; add = lambda i, how, c, m: rows.append({"id": f"{wt}|{j}|{i}", "how": how, "key": k, "n": m, "prefix": (F[how] + layout(how, c, calls, "")), "target": text})
            for x, (c, m) in enumerate(L):
                try: both = {"d": c, "f": neutral(c, row["entry_point"])}
                except (SyntaxError, RecursionError): n["not parsed"] += 1; continue
                if len(c) < 3000: [add(f"{h}{x}", h, both[h], m) for h in "df"]
    rows.sort(key=lambda r: "df".index(r["how"]))
    open(f"{HW}/rev2_in.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows)); print(len(rows), "rows,", dict(Counter((r["id"].split("|")[0], r["how"]) for r in rows)), dict(n), "| characters", sum(len(r["prefix"]) for r in rows) // len(rows), max(len(r["prefix"]) for r in rows))
    for h in "df": r = next(r for r in rows if r["how"] == h and "MBPP/391" in r["id"]); print(f"---- {h}\n" + r["prefix"][-1500:] + "<<" + r["target"] + ">>")
if __name__ == "__main__" and ARGR[0] == "read":
    sys.path.insert(0, f"{O}/e248"); os.chdir(f"{O}/e248"); from eval248 import V as V9
    want = ARGR[3] if len(ARGR) > 3 else "ab"; Z = []; PRE = os.path.join(CW, ARGR[2])
    for pair in ARGR[1].split("+"):
        a, b = pair.split("="); IN = {r["id"]: (r["key"], r.get("how", "p")) for r in map(json.loads, open(a))}; L = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
        for r in map(json.loads, open(b)): k, h = IN[r["id"]]; L[h]["|".join(r["id"].split("|")[:2])][k].append(r["ll"])
        Z += [{wt: {k: max(v) + math.log(sum(math.exp(x - max(v)) for x in v) / len(v)) for k, v in d.items()} for wt, d in L[h].items()} for h in L if h == "p" or h in want]
    json.dump(Z, open(f"{PRE}_ll.json", "w")); print(len(Z), "layouts and models")
    for part in ("test", "lab"):
        n = 0
        with open(f"{PRE}_{part}.jsonl", "w") as f:
            for k, p in P9.items():
                w, t, _ = k.split("|"); a, b = V9.K(p["v87"]), V9.K(p["other"]); d = [z[f"{w}|{t}"][b] - z[f"{w}|{t}"][a] for z in Z if a in z.get(f"{w}|{t}", {}) and b in z[f"{w}|{t}"]]
                if not d or (w == "test") != (part == "test"): continue
                s = math.tanh(sum(d) / len(d) / SCALE / 2); n += 1; f.write(json.dumps({"id": f"{k}|vo", "p": [{"a": (1 + s) / 2, "b": (1 - s) / 2, "both": 0, "neither": 0}]}) + "\n")
        print(part, n, "pairs")
