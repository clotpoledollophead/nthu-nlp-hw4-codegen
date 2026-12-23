"""Idea G: labelled train/dev tasks next to their most similar test tasks: does V77 follow the convention the label shows? Written with Claude."""
import ast, csv, json, math, re, sys
from collections import Counter
sys.path.insert(0, ".")
import style79 as S
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v77.csv"))}
STOP = set("a an the of to in is or and given if for with whether function python write that it are on as be each from using by return returns find check https www com geeksforgeeks org w3resource".split())
stem = lambda w: re.sub(r"(ies|es|s|ing|ed)$", "", w) if len(w) > 4 else w
def words(r): return {stem(w) for w in re.findall(r"[a-z0-9]+", (S.D(r) + " " + re.sub(r"_|(?<=[a-z])(?=[A-Z])", " ", r["entry_point"])).lower())} - STOP
A, B = {t: words(r) for t, r in S.solved.items()}, {t: words(r) for t, r in S.test.items()}
df = Counter(w for x in [*A.values(), *B.values()] for w in x); idf = lambda w: math.log(734 / df[w])
def sim(x, y): return sum(idf(w) for w in x & y) / max(1e-9, sum(idf(w) for w in x | y))
rows = sorted(((sim(A[a], B[b]), a, b) for a in A for b in B), reverse=True); lo, hi = map(float, sys.argv[1:3]); n = 0
for s, a, b in rows:
    if not lo <= s < hi: continue
    r = S.solved[a]; x = r["test_list"][0]
    try: e = ast.parse(x).body[0].test; q = ast.unparse(e.left)[:80] + " == " + ast.unparse(e.comparators[0])[:70]
    except Exception: q = x[:140]
    n += 1; print(f"{s:.2f} L{a[5:]} {S.D(r)[8:130]} | {q} || T{b[5:]} {S.D(S.test[b])[8:190]} | {S.test[b]['inputs'][0][:70]} -> {json.dumps(F[b][0])[:70]}")
print(n)
