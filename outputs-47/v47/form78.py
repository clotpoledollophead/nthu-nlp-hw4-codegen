"""Vote splits caused by form only: does the answer change when votes are first counted per 'logic' (ignoring form) and the form is
chosen afterwards? Validation set with references, then test. Uses saved candidate outputs. Written with Claude."""
import ast, json, sys
from collections import Counter, defaultdict
sys.path.insert(0, ".")
import try73 as T
K = T.K
def loose(v):
    """The answer without its form: case, list / tuple / set / text form, order of items, int / float, and the special values."""
    if isinstance(v, str):
        s = v.strip()
        if s[:1] in "[({" or s.startswith("OrderedDict"):
            try: return loose(ast.literal_eval(s[len("OrderedDict("):-1] if s.startswith("OrderedDict(") else s))
            except Exception: pass
        try: return loose(float(s))
        except ValueError: return s.lower().replace(" ", "")
    if v is None or v is False or v == -1 and type(v) in (int, float): return "special"
    if isinstance(v, bool): return "yes"
    if isinstance(v, (int, float)): return f"{float(v):.6g}"
    if isinstance(v, dict): return sorted(json.dumps([loose(k), loose(x)], sort_keys=True) for k, x in v.items())
    if isinstance(v, (list, tuple, set)):
        x = sorted(json.dumps(loose(i), sort_keys=True) for i in v); return x if len(x) != 1 else loose(list(v)[0])
    return str(v)
L = lambda k: json.dumps([loose(v) for v in json.loads(k)], sort_keys=True)
def votes(e, w=(("c7", 1), ("q3", 10))):
    S = [(k, b, x) for s, x in w for k, b, _ in e.get(s, [])]
    ok = any(k and not b for k, b, _ in S)
    return [(k, x) for k, b, x in S if k and not (b and ok)]
def factored(e, form=(("c7", 1), ("q3", 10))):
    c = Counter()
    for k, x in votes(e): c[L(k)] += x
    if not c: return None
    keep = [k for k in c if any(s != '"special"' for s in map(json.dumps, json.loads(k)))] or list(c)
    best = max(keep, key=lambda k: c[k]); f = Counter()
    for k, x in votes(e, form):
        if L(k) == best: f[k] += x
    if not f:
        for k, x in votes(e):
            if L(k) == best: f[k] += x
    return f.most_common(1)[0][0]
if __name__ == "__main__":
    P = json.load(open("../v77/pool_val.json")); base = {t: T.base76(e)[0] for t, e in P.items() if e.get("ref")}
    right = lambda t, k: k is not None and K(json.loads(k)) == K(P[t]["ref"])
    print("validation, V77 vote:", sum(right(t, k) for t, k in base.items()), "of", len(base))
    for name, form in {"form by all votes": (("c7", 1), ("q3", 10)), "form by the 7B": (("c7", 1),), "form by all three equally": (("c7", 0.1), ("q3", 1), ("q35", 1))}.items():
        d = {t: factored(P[t], form) for t in base}
        ch = [(t, right(t, base[t]), right(t, d[t])) for t in base if d[t] is None or base[t] is None or K(json.loads(d[t])) != K(json.loads(base[t]))]
        print(f"{name}: {sum(right(t, k) for t, k in d.items())} | changed", ch)
    Q = json.load(open("../v77/pool_test.json")); D = {r["task_id"]: r for r in map(json.loads, open("../../data/test.jsonl"))}
    import csv; F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v78.csv"))}
    print("\ntest tasks where the logic-first vote gives another answer than V78 (after V78's own rewrites):")
    for t, f in F.items():
        k = factored(Q[t])
        if k and L(k) != L(f):
            c = Counter()
            for a, x in votes(Q[t]): c[a[:90]] += x
            print(t[5:], "|", D[t]["prompt"].split("\n\nImplement")[0][:170].replace("\n", " "), "|", str(D[t]["inputs"])[:120], "| V78", f[:90], "| logic-first", k[:90], "|", c.most_common(3))
