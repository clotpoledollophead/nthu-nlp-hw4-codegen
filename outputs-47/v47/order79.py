"""Idea D: answers that are lists of distinct items whose order the description never states. How do the train/dev references order such
lists, and which test answers would change if they were set-ordered or sorted? Written with Claude."""
import ast, csv, json, re, sys
sys.path.insert(0, ".")
import style79 as S
STATED = re.compile(r"\border|\bsort|ascending|descending|increasing|decreasing|preserv|lexicograph|\boriginal\b|\bfirst[- ](?:occur|seen|appear)|\brevers|\brotat|\bfirst\b|\blast\b|\bindices\b|\bstart", re.I)
SETTY = re.compile(r"\b(?:distinct|unique|common|different|union|intersection|dissimilar|uncommon|similar|difference|non-repeated|duplicates?)\b", re.I)
J = lambda v: json.dumps(v, sort_keys=True)
flat = lambda o: isinstance(o, (list, tuple)) and len(o) > 1 and len({J(x) for x in o}) == len(o)
def kind(o):
    s = sorted(o, key=J)
    try: n = sorted(o)
    except TypeError: n = None
    return "/".join(k for k, ok in (("set order", list(o) == s), ("ascending", n is not None and list(o) == n)) if ok) or "other order"
print("--- train/dev references (set-like wording, no stated order)")
for t, r in S.solved.items():
    d = S.D(r)
    if SETTY.search(d) and not STATED.search(d):
        try: v = [ast.literal_eval(ast.parse(x).body[0].test.comparators[0]) for x in r["test_list"]]
        except Exception: continue
        raw = [ast.unparse(ast.parse(x).body[0].test.comparators[0])[:60] for x in r["test_list"]][:1]
        if any(flat(o) or isinstance(o, set) for o in v): print("  ", t, [("set object" if isinstance(o, set) else kind(o)) for o in v if flat(o) or isinstance(o, set)], "|", d[:120], "|", raw)
print("--- test answers (set-like wording, no stated order)")
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v77.csv"))}
for t, r in S.test.items():
    d = S.D(r)
    if SETTY.search(d) and not STATED.search(d) and any(flat(o) for o in F[t]):
        k = [kind(o) for o in F[t] if flat(o)]
        if any(x != "set order/ascending" for x in k): print("  ", t[5:], f"{S.original(d):+.0f}", k, "|", d[17:200], "|", str(r["inputs"])[:110], "->", J(F[t])[:120])
