"""Original train/dev descriptions where the 7B's majority is wrong: what does the reference want instead? (train/dev labels only). Written with Claude."""
import ast, json, sys
from collections import Counter
sys.path.insert(0, ".")
import style79 as S
M = json.load(open("../v78/memo79.json"))
def want(r):
    o = []
    for x in r["test_list"]:
        try: o.append(ast.unparse(ast.parse(x).body[0].test.comparators[0]))
        except Exception: o.append(x[7:])
    return o
n = 0
for t, v in M.items():
    c = Counter(x[2] for x in v if x[2])
    if not c: print(f"{t[5:]} NO OUTPUT | {S.D(S.solved[t])[8:200]}"); continue
    k, m = c.most_common(1)[0]
    if any(x[3] for x in v if x[2] == k): continue
    n += 1; r = S.solved[t]; right = sum(bool(x[3]) for x in v)
    call = r["test_list"][0].split("==")[0][7:120].strip()
    print(f"{t[5:]} right {right}/16 | {S.D(r)[8:230]} | {call} | want {want(r)[0][:70]} | majority {m}/16 {k[:90]}")
print(n)
