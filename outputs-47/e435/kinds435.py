"""How often did the organisers keep the original sentence, by the kind of result (version 101's answers for all 600 test tasks)? Only a look at the data for E436; no labels are used. Written with help from Claude."""
import csv, json, os, re
from collections import Counter, defaultdict
HK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); csv.field_size_limit(10**9); OWN = json.load(open(f"{HK}/v89nb/own89.json")); R = {json.loads(l)["task_id"]: json.loads(l) for l in open(f"{HK}/../data/test.jsonl")}; A = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{HK}/submission-v101.csv"))}
def one(x):
    if isinstance(x, bool): return "true/false"
    if x is None: return "none"
    if isinstance(x, (int, float)): return "number"
    if isinstance(x, str): return "text"
    if isinstance(x, dict): return "dict"
    if not x: return "list, empty"
    if any(isinstance(y, (list, dict)) for y in x): return "list of lists" if all(isinstance(y, list) for y in x) else "list, mixed"
    k = {("t" if isinstance(y, str) else "b" if isinstance(y, bool) else "0" if y is None else "n") for y in x}
    return "list of one kind" if len(k) == 1 else "list, mixed"
def kind(o, inputs):
    c = Counter(one(x) for x in o if x is not None) or Counter(["none"]); k = c.most_common(1)[0][0]
    if k == "text": k = "text, fixed words" if len(set(map(str, o))) < len(o) or all(isinstance(x, str) and " " in x and x not in i for x, i in zip(o, inputs)) else "text, made from the input"
    if any(x is None for x in o) or (k == "number" and -1 in o and sum(x == -1 for x in o) < len(o) and k == "number" and all(isinstance(x, (int, float)) and (x >= 0 or x == -1) for x in o)): k += " with a value for 'nothing'"
    return k
if __name__ == "__main__":
    T = defaultdict(lambda: [0, 0, []])
    for t, o in A.items(): k = kind(o, R[t]["inputs"]); T[k][0 if OWN[t] else 1] += 1; T[k][2].append(t[5:]) if OWN[t] else None
    for k, (a, b, L) in sorted(T.items(), key=lambda z: -z[1][0] / (z[1][0] + z[1][1])): print(f"{k:45} kept {a:3} rewritten {b:3} -> {a / (a + b):.2f}", " ".join(L[:14]) if a <= 14 else "")
    s = {t: (T[(k := kind(o, R[t]["inputs"]))][0] - OWN[t] + .43) / (T[k][0] + T[k][1] - 1 + 1) for t, o in A.items()}; p, q = [s[t] for t in s if OWN[t]], [s[t] for t in s if not OWN[t]]
    print("separation kept / rewritten, each task left out:", round(sum((x > y) + .5 * (x == y) for x in p for y in q) / len(p) / len(q), 3))
