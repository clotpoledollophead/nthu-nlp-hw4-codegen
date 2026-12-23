"""Idea M: does the type of V77's answers fit the verb of the description? Base rate of the same mismatches on train/dev labels. Written with Claude."""
import ast, csv, json, re, sys
sys.path.insert(0, ".")
import style79 as S
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v77.csv"))}
isint = lambda x: isinstance(x, int) and not isinstance(x, bool); num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
R = [("check/whether -> true/false", r"\b(?:check|determine|test|verify|find)\s+(?:whether|if|that)\b|\bcheck(?:s)?\b.*\bor not\b", lambda o: all(isinstance(x, bool) for x in o)),
     ("count/number of -> integer", r"function (?:to|that|which) (?:return |find |get |calculate |compute )?(?:the )?(?:count|total count|number of|minimum number|maximum number|length|size)\b", lambda o: all(isint(x) or (isinstance(x, float) and x.is_integer()) for x in o)),
     ("sum/product/area/... -> number", r"function (?:to|that|which) (?:return |find |get |calculate |compute |caluclate )?(?:the )?(?:sum|product|area|volume|perimeter|average|median|difference|maximum|minimum|largest|smallest|nth|n-?th|n'?th)\b", lambda o: all(num(x) or x is None for x in o)),
     ("string -> string", r"function (?:to|that|which) .*\b(?:string|word|text)\b", lambda o: True),
     ("list words -> list", r"\b(?:a|the) (?:new )?list of\b.*$|\binto (?:a )?(?:list|sublists|tuple)\b|\bto (?:a )?(?:list|tuple)\b", lambda o: all(isinstance(x, (list, dict)) or x is None for x in o)),
     ("to a string -> string", r"\bto (?:a )?(?:the )?string\b|\binto (?:a )?string\b|\bstring representation\b|\bas a string\b", lambda o: all(isinstance(x, (str,)) or x is None for x in o))]
def labels(r):
    o = []
    for x in r["test_list"]:
        try:
            e = ast.parse(x).body[0].test; v = ast.literal_eval(e.comparators[0]) if isinstance(e, ast.Compare) else not isinstance(e, ast.UnaryOp)
            o.append(list(v) if isinstance(v, (set, tuple)) else v)
        except Exception: return None
    return o
for name, pat, ok in R:
    L = [(t, labels(r)) for t, r in S.solved.items() if re.search(pat, S.D(r), re.I)]; L = [(t, o) for t, o in L if o]
    X = [t for t in F if re.search(pat, S.D(S.test[t]), re.I)]; bad = [t for t in X if not ok(F[t])]
    if name.startswith("string ->"): continue
    print(f"== {name}: labels {len(L)}, mismatches {[t[5:] for t, o in L if not ok(o)]} | test {len(X)}, mismatches {len(bad)}")
    for t in bad: print(f"   {t[5:]} {S.original(S.D(S.test[t])):+.0f} {S.D(S.test[t])[8:200]} -> {json.dumps(F[t])[:110]}")
