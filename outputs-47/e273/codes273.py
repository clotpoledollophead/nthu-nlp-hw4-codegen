"""E273, step 1: typical programs behind each result of the comparison pairs. All stored programs that give a result (Coder-7B, both reasoning models, plain continuations) are brought into one form (comments, docstrings and
formatting removed); per result the MOST most typical ones are kept: the form that occurs most often, ties by the similarity to the other programs of this result. The shortest program, used in E260, is often a shortcut that is
right by chance. No label is used. Writes codes273.json {"set|task": {result key: [[program, how often], ...]}}. Written with Claude."""
import os; os.environ["CUDA_VISIBLE_DEVICES"] = ""; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys; sys.argv = sys.argv[:1]; sys.path[:0] = ["../e213", "../v85nb", "../e241"]
from common213 import *; import schemes213 as V
import imports241 as F, re, ast
from collections import Counter
H = Path(__file__).resolve().parent; J = lambda p: [json.loads(l) for l in open(p)]; D = O / "v85nb/run_gen4"; W = {r["task_id"]: r for r in g["TASKS"]}; cut = lambda x: re.split(r"\n(?:# (?:Task|Function|Call):|```)", x)[0].strip("\n"); MOST = 3
PAIRS = {k: v for p in ("test_rw", "test_all", "lab", "lab2") for k, v in json.load(open(O / f"e242/{p}.jsonl.pairs.json")).items()}; WANT = {}
for k, p in PAIRS.items(): WANT.setdefault(tuple(k.split("|")[:2]), set()).update((V.K(p["v87"]), V.K(p["other"])))
B = {k: {r: Counter() for r in v} for k, v in WANT.items()}
def bare(code):
    """The program in one form: no comments, no docstrings, no unused text; None if it cannot be parsed."""
    try:
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef, ast.Module)) and node.body and isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], "value", None), ast.Constant) and isinstance(node.body[0].value.value, str): node.body = node.body[1:] or [ast.Pass()]
        return ast.unparse(tree)
    except (SyntaxError, ValueError, RecursionError): return None
def add(s, t, code, out):
    if (s, t) in B and code and out and not V.none(out):
        k = V.K(out)
        if k in B[s, t] and (c := bare(code)): B[s, t][k][c] += 1
P = {t: {} for t in W}; cc = lambda s, t: g["clean_code"](s, W[t])
for f in ("coder_2026.jsonl", "coder_2027.jsonl"):
    for r in J(D / f): P[r["task_id"]].setdefault("c7", []).extend(cc(s, r["task_id"]) for s in r["samples"])
for f, n in (("qwen3_out.jsonl", "q3first"), ("qwen35_out.jsonl", "q35")):
    for r in J(D / f): P[r["id"]][n] = [cc(s, r["id"]) for s in r["texts"]]
fix = {r["id"]: r["texts"][0] for f in ("repair1_out.jsonl", "repair2_out.jsonl") for r in J(D / f)}
for t in W: P[t]["q3"] = [cc(fix[f"{t}|{j}"], t) if f"{t}|{j}" in fix and cc(fix[f"{t}|{j}"], t) else c for j, c in enumerate(P[t].get("q3first", []))]
import orig87
for t, m in orig87.old.items(): P[t] = dict(m)
for s, t in B:
    if s != "test": continue
    for n in ("c7", "q3", "q35"):
        if len(P[t].get(n, [])) == len(V.TEST[t][n]): [add(s, t, c, o) for c, o in zip(P[t][n], V.TEST[t][n])]
for path, outs, fixed in [("raw_test_7b.jsonl", "outs_imp_test_7b.json", "test")] + [(f"raw_{m}.jsonl", f"outs_imp_{m}.json", None) for m in ("7b", "q3", "q35")]:
    X = json.load(open(O / f"e241/{outs}"))
    for r in J(O / f"e233/{path}"):
        k = r["id"].split("|"); t = k[-1]; s = fixed or k[-2]; L = X.get(t) if fixed else X.get(s, {}).get(t)
        if (s, t) in B and L and len(L) == len(r["texts"]): [add(s, t, F.add_imports(cut(x)), o) for x, o in zip(r["texts"], L)]
C = json.load(open(O / "e226/codes226.json"))
for s, t in B:
    for k, c in C.get(s, {}).get(t, {}).items():
        if k in B[s, t] and (b := bare(c)): B[s, t][k][b] += 1
words = lambda c: Counter(re.findall(r"\w+|[^\w\s]", c)); near = lambda a, b: 2 * sum((a & b).values()) / max(1, sum(a.values()) + sum(b.values())); out, none = {}, []
for (s, t), R in B.items():
    d = out[f"{s}|{t}"] = {}
    for k, n in R.items():
        if not n: none.append(f"{s}|{t}"); continue
        top = [c for c, _ in n.most_common(40)]; w = {c: words(c) for c in top}; typical = {c: sum(near(w[c], w[x]) * n[x] for x in top) / sum(n[x] for x in top) for c in top}; best = sorted(top, key=lambda c: (-n[c], -typical[c]))
        if n[best[0]] == 1: best = sorted(top, key=lambda c: -typical[c])
        d[k] = [[c, n[c]] for c in best[:MOST]]
json.dump(out, open(H / "codes273.json", "w")); print(len(out), "tasks,", sum(len(d) for d in out.values()), "results,", sum(len(v) for d in out.values() for v in d.values()), "programs; results without a program:", len(none), dict(Counter(x.split("|")[0] for x in none)))
