"""E230: the 128 labelled tasks in both wordings with the prompt of the pipeline's thinking models, 4 programs each. Written with Claude."""
import sys; sys.path.insert(0, "../e216"); from common216 import *
import schemes213 as V
P = json.load(open("../e221/pool221.json"))
for name, ids, rows in (("orig", P, ROW), ("style", V.VAL, VAL)):
    L = [{"id": t, "messages": g["chat_qwen"](rows[t]), "n": 4} for t in ids]; Path(f"in_{name}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in L)); print(name, len(L), "prompts, longest", max(len(x["messages"][0]["content"]) for x in L), "characters")
