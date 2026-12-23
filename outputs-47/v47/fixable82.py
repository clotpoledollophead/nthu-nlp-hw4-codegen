"""For each kind of known validation error: which test tasks have the same pattern, and what does V80 answer there? Written with Claude."""
import ast, csv, json, re
from collections import Counter
import style79 as S, try73 as T
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
P = {k.split("/")[-1]: e for k, e in json.load(open("../v77/pool_test.json")).items()}
def ev(s):
    try: v = ast.literal_eval(s); return v if isinstance(v, tuple) else (v,)
    except Exception: return None
def flat(v):
    if isinstance(v, (list, tuple, set)):
        for x in v: yield from flat(x)
    elif isinstance(v, dict):
        for x in v.values(): yield from flat(x)
    else: yield v
R = []
for t, o in F.items():
    r = S.test[t]; d = " ".join(S.D(r).split()); R.append((t[5:], re.sub(r"^Write a (python )?function (to |that )?", "", d), r["entry_point"], [ev(s) for s in r["inputs"]], o, S.original(S.D(r)) > 0))
def show(title, rows):
    print(f"## {title}: {len(rows)}")
    for t, d, n, I, o, orig, *x in rows: print(f"  {t} {'o' if orig else 'r'} {n} | {d[:150]} | {str(I[:3])[:110]} -> {json.dumps(o)[:100]} {x or ''}")
isb = lambda o: all(isinstance(x, bool) for x in o)
yes = re.compile(r"^(is|are|has|check|test|validate|verify|can|valid)(_|(?=[A-Z]))|^(is|check|validate)[a-z]*$", re.I)
show("765: the name sounds like a yes/no question but the answer is not true/false, or the other way round", [x for x in R if bool(yes.search(x[2])) != isb(x[4]) and not (isb(x[4]) and re.search(r"check|whether|if ", x[1]))])
show("765: 'nth ... number' answered with true/false", [x for x in R if re.search(r"\bn-?'?th\b", x[1]) and isb(x[4])])
show("640: 'a string' but the input is a list with one string", [x for x in R if re.search(r"\b(a|the|given) (given )?string\b", x[1]) and any(i and len(i) and isinstance(i[0], list) and len(i[0]) == 1 for i in x[3])])
show("773/584: text and its position", [x for x in R if re.search(r"position|location|start.*end|\bspan\b|adverb", x[1]) and re.search(r"string|text|word|pattern|substring|regex|sentence|adverb", x[1])])
show("777: repeated / unique / duplicate in the original wording", [x for x in R if x[5] and re.search(r"non-?repeat|\bunique|distinct|duplicate|only once|repeated", x[1])])
show("783: percentages, ratios, colours", [x for x in R if re.search(r"percent|ratio|proportion|\brgb\b|\bhsv\b|colou?r|probab", x[1], re.I)])
show("626: a negative, zero or empty input among normal ones, original wording", [x for x in R if x[5] and all(i is not None for i in x[3]) and any(any((isinstance(a, (int, float)) and not isinstance(a, bool) and a <= 0) or a in ([], "", (), {}) for a in i) for i in x[3]) and not all(any((isinstance(a, (int, float)) and a <= 0) for a in i) for i in x[3])])
long = lambda v: isinstance(v, float) and abs(v * 1000 - round(v * 1000)) > 1e-6
rows = []
for x in R:
    if not any(long(v) for v in flat(x[4])): continue
    c = Counter(); tot = 0
    for s, w in (("c7", 1), ("q3", 10), ("q35", 10)):
        for k, *_ in P[x[0]].get(s, []):
            tot += w
            if k: c[k] += w
    riv = [(round(n / tot, 2), k[:70]) for k, n in c.most_common() if n / tot >= .04 and not any(long(v) for v in flat(json.loads(k))) and all(isinstance(v, (int, float)) for v in flat(json.loads(k)))]
    if riv: rows.append((*x, riv[:2]))
show("581/574: V80 gives long decimals, a rival gives round numbers", rows)
show("612: 'two lists' or 'pairs' but the inner items are longer", [x for x in R if re.search(r"\btwo lists\b|first and second", x[1])])
