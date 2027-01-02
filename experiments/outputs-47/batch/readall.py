"""All short test descriptions with their calls and version 101's outputs, for a fresh reading (only to find errors). Usage: readall.py FROM TO [exact] (exact = the precise descriptions instead). Written with help from Claude."""
import csv, json, re, sys
csv.field_size_limit(10**9); a, b = map(int, sys.argv[1:3]); SHORT = len(sys.argv) < 4; O = json.load(open("v89nb/own89.json")); R = {json.loads(l)["task_id"]: json.loads(l) for l in open("../data/test.jsonl")}; S = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open("submission-v101.csv"))}
def cut(s, n): return s if len(s) <= n else s[: n * 2 // 3] + "…" + s[-n // 3 :]
for t in sorted((t for t in O if O[t] == SHORT), key=lambda t: int(t[5:]))[a:b]:
    r = R[t]; d = re.sub(r"^Write a (python )?function (to|that|which) ", "", r["prompt"].split("\n\nImplement")[0]); h = re.search(r"def (.*?):?\s*$", r["prompt"].strip()).group(1)
    print(f"{t[5:]} {cut(d, 260)} | {h}"); print("   " + " ;; ".join(f"{cut(re.sub(r',\s*\)$', ')', i.strip()), 95)} → {cut(json.dumps(o), 75)}" for i, o in list(zip(r["inputs"], S[t]))[:4]))
