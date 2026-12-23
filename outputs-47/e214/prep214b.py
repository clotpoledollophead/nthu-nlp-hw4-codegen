"""E214b: the choice between candidate results, now with the five most similar solved tasks and E216's short guide in the prompt (the same text for every task). Same options and the same random
orders as prep214.py. Usage: prep214b.py known|val|test OUT.jsonl QUESTIONS_PER_TASK. Written with Claude."""
import sys
sys.path.insert(0, "../e216"); from common216 import *
import random
from collections import Counter
import prep214 as A
ASK = A.ASK.replace("Decide which option fits the description.", "{help}\n\nDecide which option fits the description."); assert ASK.count("{help}") == 1
GUIDE_C = SHORT.replace("\n- The function must return its result, not only change its input.\nSettle each point once, then write the code.", "\nSettle each point once, then decide."); assert GUIDE_C != SHORT
def question(row, opts, order):
    base = A.question(row, opts, order)[0]["content"]; i = base.index("Decide which option fits the description.")
    return [{"role": "user", "content": base[:i] + examples(row, 5) + "\n\n" + GUIDE_C + "\n\n" + base[i:]}]
if __name__ == "__main__":
    kind, out, n = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3]); random.seed(2026)
    if kind in ("test", "known"): pool = {t: m for t, m in A.V.TEST.items() if kind == "test" or t in KNOWN}; rows = ROW
    else: pool, rows = A.V.VAL, VAL
    P, Q = [], {}
    for t, m in pool.items():
        o = A.options(m)
        if len(o) < 2: continue
        Q[t] = dict(options=o, orders=[])
        for k in range(n): order = list(range(len(o))); random.shuffle(order); Q[t]["orders"].append(order); P.append({"id": f"J|{t}|{k}", "messages": question(rows[t], o, order), "n": 1})
    out.write_text("".join(json.dumps(x) + "\n" for x in P)); json.dump(Q, open(str(out) + ".options.json", "w")); print(kind, len(Q), "tasks,", len(P), "questions, average characters", sum(len(p["messages"][0]["content"]) for p in P) // len(P))
    if "show" in sys.argv: print(next(p for p in P if "/106|" in p["id"])["messages"][0]["content"])
