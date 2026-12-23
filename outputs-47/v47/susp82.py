"""Task 899 by brute force under each reading, and the votes on the test tasks whose description allows several answers. Written with Claude."""
import ast, csv, json
from collections import Counter
import style79 as S, try73 as T
F = {r["task_id"][5:]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}; P = {k.split("/")[-1]: e for k, e in json.load(open("../v77/pool_test.json")).items()}
R = {k[5:]: v for k, v in S.test.items()}
r = R["899"]; print(r["prompt"].strip()); I = [ast.literal_eval(s) for s in r["inputs"]]; print(I, "\nV80", F["899"])
def ends(a, need):  # take from either end, always append on the right: can the taken order be nondecreasing?
    if not a: return True
    return any(x >= need and ends(rest, x) for x, rest in ((a[0], a[1:]), (a[-1], a[:-1])))
def down(a, need):  # the same, nonincreasing
    if not a: return True
    return any(x <= need and down(rest, x) for x, rest in ((a[0], a[1:]), (a[-1], a[:-1])))
rot = lambda a: any(a[i:] + a[:i] == sorted(a) for i in range(len(a)))
print("append right, nondecreasing", [ends(list(a), float("-inf")) for a, n in I]); print("nonincreasing / added in front", [down(list(a), float("inf")) for a, n in I]); print("rotation", [rot(list(a)) for a, n in I])
for t in "899 613 26 544 218 411 387 642 159 22 490 819 534 696 857 865 104 951".split():
    e = P[t]; c = {}
    for s in ("c7", "q3", "q35"):
        for k, *_ in e.get(s, []):
            if k: c.setdefault(T.K(json.loads(k)), Counter())[s] += 1
    top = sorted(c.items(), key=lambda x: -(x[1]["c7"] + 10 * x[1]["q3"] + 10 * x[1]["q35"]))[:3]
    print(f"== {t} {S.D(R[t])[17:140]}".replace("\n", " "))
    for k, n in top: print("    ", "V80 " if k == T.K(F[t]) else "    ", dict(n), k[:140])
    if T.K(F[t]) not in [k for k, _ in top]: print("      V80  (rule or few votes)", dict(c.get(T.K(F[t]), {})), json.dumps(F[t])[:140])
