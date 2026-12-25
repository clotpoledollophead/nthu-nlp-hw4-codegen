"""E431: the recall prompts of E428 only for the open tasks: short descriptions where the most frequent result of Coder-7B's three forms with solved tasks in front (E426) is not the present answer. The same condition for the labelled, the practice and the test tasks.
Usage: make431.py -> in431.jsonl. Generative AI usage: written with help from Claude."""
import csv, json, os, sys
H31 = os.path.dirname(os.path.abspath(__file__)); O31 = os.path.dirname(H31); os.environ["TAG"] = "_v101"; sys.argv = ["x"]; sys.path.insert(0, f"{O31}/v89nb"); csv.field_size_limit(10**9)
from score89 import V
K31 = lambda v: V.K(json.loads(v) if isinstance(v, str) else v); LAB31 = json.load(open(f"{O31}/v89nb/cache/lab89.json")); FORMS31 = [json.load(open(f"{O31}/e426/shares_{f}.json")) for f in ("header", "page", "middle")]
TEST31 = {r["task_id"]: json.loads(r["outputs"]) for r in csv.DictReader(open(f"{O31}/submission-v101.csv"))}; L = []; n = {}
for r in map(json.loads, open(f"{O31}/e428/in428.jsonl")):
    m, t = r["id"].split("|")[-2:]; a = TEST31[t] if m == "test" else LAB31[m][t]["answer"]; M = {}
    for s in FORMS31:
        for k, x in s.get(f"{m}|{t}", {}).items(): M[k] = M.get(k, 0) + x
    if M and a and max(M, key=M.get) != K31(a): L.append(r); n[m] = n.get(m, 0) + 1
open(f"{H31}/in431.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in L)); print(n, len(L))
print(json.dumps(L[0])[:3000])
