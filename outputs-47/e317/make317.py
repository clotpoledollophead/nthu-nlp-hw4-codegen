"""E317: programs written with the reading rules that Qwen3.5-9B itself chose in step 9 (V90's 37 general rules). Until now the rules only take part when two results are compared; if no program gives the right result, a fitting rule cannot
help (test 143: "special case" is chosen, but every program ignores the special argument). Qwen3.5-9B (thinking, 4 answers) gets its usual prompt of step 4 plus the at most three rules that the comparisons of this task named most often,
each with its example from another task, in the same words as in the comparisons. The programs are only a source of new results for step 9, never votes. The same text for every task; only exact descriptions with different results.
Usage: make317.py [TAG] -> in_test.jsonl, in_lab.jsonl (needs v89nb/cache/comp_{test,style}TAG.json, default _g). Written with Claude."""
import json, sys; ARGS = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = ["../e213", "../e221"]
from common213 import *
from collections import Counter
H = Path(__file__).resolve().parent; TAG = ARGS[0] if ARGS else "_g"; exec((O / "v89nb/rules90.txt").read_text()); S = json.load(open(O / "v89nb/cache/lab89.json")); assert len(RULES) == 37
HEAD = "How such phrases are meant in this collection of tasks, each with an example from another task:"
def chat(row, rules): return [{"role": "user", "content": g["with_calls"](row) + "\n\n" + HEAD + "\n" + "\n".join(f"- {RULES[i][1]} Example: {RULES[i][2]}" for i in rules) + "\n\n" + g["QWEN3_TASK"].format(entry=row["entry_point"])}]
for m, name in (("test", "in_test"), ("style", "in_lab")):
    f = O / f"v89nb/cache/comp_{m}{TAG}.json"
    if not f.exists(): print(m, "not there yet"); continue
    n = {}
    for k, c in json.load(open(f)).items():
        if not c["own"]: n.setdefault(k.split("|")[0], Counter()).update(c["chosen"] or [])
    rows = []
    for t in sorted(n, key=lambda t: int(t[5:])):
        rules = [i for i, _ in sorted(n[t].items(), key=lambda x: (-x[1], x[0]))][:3]; row = ROW[t] if m == "test" else dict(ROW[t], prompt=S[m][t]["prompt"])
        if rules: rows.append({"id": f"{m}|{t}", "n": 4, "messages": chat(row, rules)})
    (H / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(m, len(rows), "of", len(n), "tasks with rules")
    if m == "test": print(next(r for r in rows if r["id"].endswith("/9") or True)["messages"][0]["content"])
