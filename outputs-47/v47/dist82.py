"""All answers of all four models on the contested test tasks. dist82.py ID ... Written with Claude."""
import csv, json, sys
from collections import Counter
import style79 as S, try73 as T
F = {r["task_id"].split("/")[-1]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
P = {k.split("/")[-1]: e for k, e in json.load(open("../v77/pool_test.json")).items()}; O = {k.split("/")[-1]: v for k, v in json.load(open("../v82/ornt.json")).items()}
R = {k.split("/")[-1]: v for k, v in S.test.items()}
for t in sys.argv[1:]:
    c = {}; fail = Counter()
    for s in ("c7", "q3", "q35", "orn"):
        for k in ([x[0] for x in P[t].get(s, [])] if s != "orn" else O[t]):
            if k: c.setdefault(T.K(json.loads(k)), Counter())[s] += 1
            else: fail[s] += 1
    print(f"== {t} {'orig' if S.original(S.D(R[t])) > 0 else 'reworded'} {R[t]['entry_point']} | {S.D(R[t])[17:260]}".replace("\n", " ") + f"\n   calls {str(R[t]['inputs'])[:210]}" + (f" | failed {dict(fail)}" if fail else ""))
    for k, n in sorted(c.items(), key=lambda x: -(x[1]["c7"] + 10 * (x[1]["q3"] + x[1]["q35"] + x[1]["orn"])))[:5]: print("    ", "V80" if k == T.K(F[t]) else "   ", dict(n), k[:170])
