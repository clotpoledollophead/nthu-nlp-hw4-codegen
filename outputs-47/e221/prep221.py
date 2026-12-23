"""E221: prompts for the 72 disputed train/dev tasks with their original descriptions. es.jsonl = the second look (examples + short guide, 4 programs), kb.jsonl = choice between the results (examples + short
guide, 4 random orders), v.jsonl = verdict on each result (2 answers). Written with Claude."""
import random, sys
sys.path.insert(0, "../e216"); sys.path.insert(0, "../e214"); sys.path.insert(0, "../e220"); from common216 import *
import prep214 as A, prep214b as B, prep220 as V2
from collections import Counter
E = Path(__file__).resolve().parent; P = json.load(open(E / "pool221.json")); D = [t for t in P if len(A.options(P[t])) >= 2]; print(len(P), "tasks,", len(D), "disputed")
(E / "es.jsonl").write_text("".join(json.dumps({"id": f"ES|{t}", "messages": prompt(ROW[t], "ES"), "n": 4}) + "\n" for t in D))
random.seed(2026); q, Q = [], {}
for t in D:
    o = A.options(P[t]); Q[t] = dict(options=o, orders=[])
    for k in range(4): order = list(range(len(o))); random.shuffle(order); Q[t]["orders"].append(order); q.append({"id": f"J|{t}|{k}", "messages": B.question(ROW[t], o, order), "n": 1})
(E / "kb.jsonl").write_text("".join(json.dumps(x) + "\n" for x in q)); json.dump(Q, open(E / "kb.jsonl.options.json", "w"))
v, C = [], {}
for t in D:
    c = V2.candidates(P[t], []); C[t] = [[k, w] for k, _, w in c]
    for i, (k, o, w) in enumerate(c): v.append({"id": f"V|{t}|{i}", "messages": V2.question(ROW[t], o), "n": 2})
(E / "v.jsonl").write_text("".join(json.dumps(x) + "\n" for x in v)); json.dump(C, open(E / "v.jsonl.cand.json", "w")); print("second look", len(D), "x 4 | choice", len(q), "| verdicts", len(v), "x 2")
ex = json.loads(open(E / "es.jsonl").readline())["messages"][0]["content"]; t0 = D[0]; assert RAW[t0]["prompt"].split("\n")[0][:60] in ex; own = [t for t in D if RAW[t]["prompt"].split("\n\nImplement")[0].strip()[:80] in examples(ROW[t], 5)]; print("tasks whose own description appears among their examples:", own)
