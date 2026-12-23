"""Compact reading list of the tasks that still have their original description. Written with Claude."""
import csv, json, re, sys
sys.path.insert(0, ".")
import style79 as S, try73 as T
Q = json.load(open("../v77/pool_test.json")); F = {r["task_id"]: r["outputs"] for r in csv.DictReader(open("../submission-v77.csv"))}
ids = json.load(open("../v78/original79.json")); a, b = map(int, sys.argv[1:])
for t in ids[a:b]:
    r = S.test[t]; v = T.K(json.loads(F[t])); n = [sum(1 for x, _, _ in Q[t].get(s, []) if x and T.K(json.loads(x)) == v) for s in ("c7", "q3", "q35")]
    sig = re.search(r"def (\w+)\((.*?)\)", r["prompt"]); d = re.sub(r"^Write a (python )?function (to|that|which|for) ", "", S.D(r))
    print(f"{t[5:]} [{n[0]}/{n[1]}/{n[2]}] {d[:150]} | {sig.group(1)[:26]}({sig.group(2)[:30]}) {'; '.join(r['inputs'])[:105]} -> {F[t][:88]}")
