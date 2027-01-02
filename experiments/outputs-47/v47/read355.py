"""Print the original-wording test tasks with V80's answers for reading. read355.py PART/PARTS. Written with Claude."""
import csv, json, re, sys
import style79 as T, try73 as Y
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}; P = json.load(open("../v77/pool_test.json")); P = {k.split("/")[-1]: e for k, e in P.items()}
L = [t for t in F if T.original(T.D(T.test[t])) > 0]; i, n = map(int, sys.argv[1].split("/")); L = L[len(L) * i // n: len(L) * (i + 1) // n]
for t in L:
    r = T.test[t]; e = P[t.split("/")[-1]]; K = Y.K(F[t]); c = [k and Y.K(json.loads(k)) == K for s in ("c7", "q3", "q35") for k, *_ in e.get(s, [])]
    d = re.sub(r"^Write a (python )?function (to |that )?", "", " ".join(T.D(r).split())); sg = re.search(r"def (\w+\(.*?\))", r["prompt"]).group(1)
    print(f"{t[5:]} {d[:170]} | {sg[:60]} | {' ; '.join(r['inputs'][:4])[:150]} -> {json.dumps(F[t])[1:-1][:120]} [{sum(map(bool, c)) * 100 // max(len(c), 1)}%]")
