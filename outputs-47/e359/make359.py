"""E359: eight more programs per reasoning model for every task on which the programs of version 92 disagree. The prompts are those of steps 2 and 4 (chat_qwen); four programs with the temperature of these steps (0.6) and another seed (SEED=2027 TEMP=0.6), four with
temperature 1.0 (SEED=2028 TEMP=1.0), because several temperatures solve more tasks than one (arXiv 2510.02611).
in_exact.jsonl: precise descriptions (test and the labelled tasks with precise sentences), in_short.jsonl: descriptions in the collection's own wording (test and train/dev). Ids MODE|TASK as in E356. Usage: make359.py [facts]; with facts it writes in_exactf.jsonl, the precise tasks with the explanation of E356 in the prompt (only used if E356 passes its rule). Written with Claude."""
import json, sys; FACTS = sys.argv[1:] == ["facts"]; sys.argv = ["x"]; sys.path[:0] = ["../e213", "../e221"]
from common213 import *
H = Path(__file__).resolve().parent; own = json.load(open(O / "v89nb/own89.json")); L = json.load(open(O / "v89nb/cache/lab89.json")); num = lambda i: (i.split("|")[0], int(i.split("/")[1]))
disputed = sorted({f"{m}|{k.split('|')[0]}" for m in ("test", "style", "orig") for k in json.load(open(O / f"v89nb/cache/comp_{m}_n92.json"))}, key=num)
def row(i): m, t = i.split("|"); return ROW[t] if m == "test" else dict(ROW[t], prompt=L[m][t]["prompt"])
def exact(i): m, t = i.split("|"); return m == "style" or (m == "test" and not own[t])
if FACTS:   # the wording of make356.py, at the same place as there
    src = (O / "e356/make356.py").read_text(); text = src[src.index('FACTS = """') + 11:]; text = text[:text.index('"""')]; Q = [i for i in disputed if exact(i)]
    ask = lambda r: [{"role": "user", "content": g["with_calls"](r).rstrip() + "\n\n" + text + "\n\n" + g["QWEN3_TASK"].format(entry=r["entry_point"])}]
    (H / "in_exactf.jsonl").write_text("".join(json.dumps({"id": i, "messages": ask(row(i)), "n": 4}) + "\n" for i in Q)); print(len(Q), "tasks with the explanation"); print(ask(row(Q[0]))[0]["content"]); raise SystemExit
for name, keep in (("exact", exact), ("short", lambda i: not exact(i))):
    Q = [i for i in disputed if keep(i)]; (H / f"in_{name}.jsonl").write_text("".join(json.dumps({"id": i, "messages": g["chat_qwen"](row(i)), "n": 4}) + "\n" for i in Q))
    print(name, len(Q), "tasks:", {m: sum(i.startswith(m) for i in Q) for m in ("test", "style", "orig")})
print(json.dumps(g["chat_qwen"](row("test|MBPP/9")))[:1500])
