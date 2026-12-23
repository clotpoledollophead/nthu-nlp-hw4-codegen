"""Rule idea: a description whose main verb is 'count' (no 'each', no enumeration, no stated structure) wants one number. What changes in test, what do labelled and validation tasks say? Written with Claude."""
import csv, json, re
from collections import Counter
import style79 as S, try73 as T
J = lambda p: [json.loads(l) for l in open(p)]; csv.field_size_limit(10**9); KK = lambda k: T.K(json.loads(k))
F = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("../submission-v80.csv"))}
P, PV = json.load(open("../v77/pool_test.json")), json.load(open("../v77/pool_val.json"))
VERB = re.compile(r"^(?:.*?Write a (?:python )?function (?:to|that|which) )(?:count|counts|find the (?:count|number) of|return the (?:count|number) of|calculate the number of)\b", re.I)
MULTI = re.compile(r"\beach\b|\bevery\b|\bper\b|dictionary|string representation|decimal string|tuple of|\blist of\b.*\breturn|\breturn(?:ing)? \(|, ?\w+ and ", re.I)
num = lambda o: all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in o)
applies = lambda d: bool(VERB.search(d)) and not MULTI.search(d)
lab = J("../../data/train.jsonl") + J("../../data/dev.jsonl"); c = Counter()
for r in lab:
    d = " ".join(r["prompt"].split("\n\nImplement")[0].split())
    if applies(d):
        a = eval(r["test_list"]) if isinstance(r["test_list"], str) else r["test_list"]; ok = all(re.search(r"==\s*-?\d+(\.\d+)?\s*$", x) for x in a); c[ok] += 1
        if not ok: print("LAB not a number:", r["task_id"], d[17:170], a[:2])
print("labelled tasks where the rule applies: number", c[True], "other", c[False]); n = Counter()
for t, r in S.test.items():
    d = " ".join(S.D(r).split())
    if not applies(d): continue
    n[num(F[t])] += 1
    if not num(F[t]):
        x = {s: Counter(KK(k)[:60] for k, b, _ in P[t][s] if k and num(json.loads(k))).most_common(3) for s in ("c7", "q3", "q35")}; print("TEST", t, d[17:170], "| V80", json.dumps(F[t])[:60], "| number answers", x)
print("test tasks where it applies: V80 already a number", n[True], "not", n[False])
