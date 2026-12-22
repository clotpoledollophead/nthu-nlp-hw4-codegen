"""V78 evidence (descriptions, inputs, saved candidates and the given train/dev references only; no test labels). Written with Claude.
1. which 'nothing found' value the descriptions state; which answers use an unstated one; what train/dev references do then
2. every answer that is a fixed string (a constant in the winning program): quoted in the description or not, capital or not
3. answers that still break a form rule because no candidate passes"""
import ast, csv, json, re, sys
from collections import Counter
from pathlib import Path
sys.path[:0] = [".", ".."]
import rules58 as r58, rules45 as r45, spec_check as sc
r58.SET_ORDER = True; sc.PLURAL_OK = True; G = ("main", "b", "c", "d", "e", "f", "g", "h", "i")
J = lambda p: [json.loads(l) for l in open(p, encoding="utf-8-sig") if l.strip()]
D = lambda r: r["prompt"].split("\n\nImplement")[0].replace("\n", " ")
test = J("../../data/test.jsonl"); solved = [r for f in ("train", "dev") for r in J(f"../../data/{f}.jsonl")]
V = {x["task_id"]: x for x in J("../v77v/voted.jsonl")}
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v77.csv"))}
P = json.load(open("../v76/pool_test.json"))

print("=== 1a. unstated 'nothing found' values in V77's answers (some calls return -1 / None / False / '' / [] and others do not)")
def sentinel(v):
    return "None" if v is None else "-1" if type(v) in (int, float) and v == -1 else "False" if v is False else None
for r in test:
    o = F[r["task_id"]]; s = [sentinel(v) for v in o]; kinds = {x for x in s if x}
    if not kinds or all(isinstance(v, bool) for v in o): continue
    d = D(r); named = [k for k in ("None", "-1", "False") if k in d]
    if kinds - set(named):
        groups = Counter()
        for src, w in (("c7", 1), ("q3", 10), ("q35", 10)):
            for k, b, c in P[r["task_id"]].get(src, []):
                if k: groups[k[:90]] += 1
        print(r["task_id"][5:], "| not named:", kinds - set(named), "|", d[:230], "|", str(r["inputs"])[:160], "| V77", json.dumps(o)[:100], "| candidates", groups.most_common(4))

print("\n=== 1b. train/dev references that can return -1 / None / False next to another kind of value")
for r in solved:
    vals = []
    for t in r["test_list"]:
        try:
            c = ast.parse(t).body[0].test
            if isinstance(c, ast.Compare): vals.append(ast.literal_eval(c.comparators[0]))
        except Exception: pass
    kinds = {sentinel(v) for v in vals} - {None}
    if kinds and not all(isinstance(v, bool) for v in vals): print(r["task_id"], "| asserts:", vals, "|", D(r)[:200])

print("\n=== 2. fixed-string answers")
def constants(code):
    try: return {n.value for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    except Exception: return set()
for r in test:
    o = F[r["task_id"]]; c = constants(V[r["task_id"]]["code"]); given = json.dumps(r["inputs"])
    words = sorted({v for v in o if isinstance(v, str) and v in c and re.search(r"[A-Za-z]{2,}", v) and v not in given})
    if words and all(isinstance(v, str) for v in o):
        d = D(r); q = all(f"'{w}'" in d or f'"{w}"' in d for w in words)
        print(r["task_id"][5:], "| quoted" if q else "| NOT quoted", "|", words, "|", d[:230])

print("\n=== 3. answers that break a rule (no candidate passes)")
for r in test:
    o = F[r["task_id"]]; d = r["prompt"].split("\n\nImplement")[0]
    v = r58.violations(d, r["inputs"], o, G) + list(r45.violations(d, r["inputs"], o)) + list(sc.violations(d, r["inputs"], o))
    if v: print(r["task_id"][5:], v, "|", D(r)[:200], "|", str(r["inputs"])[:150], "|", json.dumps(o)[:150])
