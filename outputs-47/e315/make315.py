"""E315: programs for exact descriptions with neutral names in the header, solve(arg1, arg2, ...), written by Qwen3.5-9B, because names win against the sentence where both disagree (test 452: arguments "(sale,cost)" but parameters actual_cost, sale_amount; labelled
765: "return the nth polite number" but is_polite). Paper: misleading function names and parameter names are one of the reasons for wrong programs (arXiv:2411.01414). The same prompt as in steps 2 and 4 otherwise; the results are only new
rivals for step 9, never votes. Usage: make315.py ask -> in_test.jsonl, in_lab.jsonl (disputed exact test descriptions; labelled tasks in the exact style); make315.py names IN.jsonl OUT.jsonl: puts the real function name back. Written with Claude."""
import json, re, sys; ARGS = sys.argv[1:]; sys.argv = ["x"]; sys.path[:0] = ["../e213", "../e221"]
from common213 import *
H = Path(__file__).resolve().parent; import ast
NEW = {m: json.load(open(O / f"v89nb/cache/neutral_{m}_n.json")) for m in ("test", "style")}  # the prompts with the headers that Qwen3.5-9B wrote (v89nb/var15.py)
def neutral_names(m, t): return dict(row_of(m, t), prompt=NEW[m][t], entry_point="solve")
own = json.load(open(O / "v89nb/own89.json")); S = json.load(open(O / "v89nb/cache/lab89.json")); C = {m: json.load(open(O / f"v89nb/cache/comp_{m}_v.json")) for m in ("test", "style")}
TASK = g["QWEN3_TASK"]
def row_of(m, t): return dict(ROW[t], prompt=S[m][t]["prompt"]) if m != "test" else ROW[t]
def chat(m, t): n = neutral_names(m, t); return [{"role": "user", "content": g["with_calls"](n) + "\n\n" + TASK.format(entry=n["entry_point"])}]
if __name__ == "__main__" and ARGS[0] == "ask":
    for m, name in (("test", "in_test"), ("style", "in_lab")):
        ts = sorted(NEW[m], key=lambda t: int(t[5:])); rows = [{"id": f"{m}|{t}", "n": 4, "messages": chat(m, t)} for t in ts]
        (H / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(m, len(rows), "tasks")
    print(json.loads(open(H / "in_test.jsonl").readlines()[0])["messages"][0]["content"])
if __name__ == "__main__" and ARGS[0] == "names":
    with open(ARGS[2], "w") as f:
        for r in map(json.loads, open(ARGS[1])):
            m, t = r["id"].split("|"); row = row_of(m, t); n = neutral_names(m, t); codes = [g["clean_code"](x, n) or "" for x in r["texts"]]
            f.write(json.dumps({"id": r["id"], "texts": ["```python\n" + re.sub(r"\bsolve\b", row["entry_point"], c) + "\n```" if c else "" for c in codes]}) + "\n")
