"""E432: how likely are the programs behind the two results of a comparison for Coder-7B after solved tasks? Prompt = the header form of E426 (eight most similar solved tasks) and of E430 (eight random ones, the first fixed set); the target = the program after "def name(...):" and the beginning of the next file.
Per result at most six programs: the four most frequent and the two shortest ones (compared without comments and layout); a program with comments or a docstring is scored in its bare form, every other one as it is. Programs with other parameter names are left out.
Usage: make432.py -> in432.jsonl (for the notebook's worker, kind "reverse"), index432.json. Generative AI usage: written with help from Claude."""
import ast, importlib.util, json, os, re, sys
from collections import Counter
H2 = os.path.dirname(os.path.abspath(__file__)); O2 = os.path.dirname(H2); sys.argv = ["x"]
spec = importlib.util.spec_from_file_location("make430", f"{O2}/e430/make430.py"); N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N); E = N.E; ROW = N.ROW
SET = N.sets(N.ALL, 5, 8, 430)[0]; END = "\n\n\n# Python3 program"
def bare(code):
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(node, clean=False) is not None: node.body = node.body[1:] or [ast.Pass()]
    return ast.unparse(tree)
def body(code, row):
    """The text after the first line of the function, if only imports stand before it and the parameters have the given names."""
    lines = code.strip("\n").split("\n"); i = 0
    while i < len(lines) and (not lines[i].strip() or re.match(r"(import|from)\s", lines[i])): i += 1
    if i == len(lines) or not re.match(rf"def {re.escape(row['entry_point'])}\s*\(.*\)[^:]*:\s*$", lines[i]): return None
    first = ast.parse(lines[i] + "\n    pass").body[0].args; want = ast.parse(f"def {E.sig(row)}:\n    pass").body[0].args; names = lambda a: [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
    return "\n".join(lines[i + 1:]).rstrip() if names(first) == names(want) and "\n".join(lines[i + 1:]).strip() else None
def pick(codes, row):
    forms, raw = Counter(), {}
    for c in codes:
        try: b = bare(c)
        except (SyntaxError, ValueError, RecursionError): continue
        if body(b, row) is None or len(b) > 2500: continue
        forms[b] += 1
        if "#" not in c and '"""' not in c and "'''" not in c and body(c, row) is not None: raw.setdefault(b, Counter())[body(c, row)] += 1
    top = [b for b, _ in forms.most_common(4)]; top += [b for b in sorted(forms, key=lambda b: (len(b), b)) if b not in top][:2]
    return [raw[b].most_common(1)[0][0] if b in raw else body(b, row) for b in top]
L, INDEX, seen, none = [], {}, set(), Counter(); lab = N.LAB30
for m in ("test", "orig", "short2"):
    for k, p in json.load(open(f"{H2}/pairs_{m}.json")).items():
        t = k.split("|")[0]; row = ROW[t]; text = E.SHORT[t] if m == "short2" else E.clean_(row["prompt"])
        if m == "short2" and t not in E.KEPT: continue
        for w in ("old", "new"):
            r = p[f"{w}_key"]
            if (m, t, r) in seen: continue
            seen.add((m, t, r)); P = pick(p[w], row); none[m, w] += not P
            for name, S in (("near", E.nearest(t, text)), ("rand", N.without(SET, t, 8))):
                prefix = E.header_form(t, text, S)
                for n, x in enumerate(P): i = str(len(L)); L.append({"id": i, "prefix": prefix, "target": x + END}); INDEX[i] = [m, t, r, n, name]
open(f"{H2}/in432.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in L)); json.dump(INDEX, open(f"{H2}/index432.json", "w")); print(len(seen), "results,", len(L), "programs to score; results without a program that fits:", dict(none), "| longest", max(len(x["prefix"]) + len(x["target"]) for x in L))
print(L[len(L) // 2]["target"][:500])
