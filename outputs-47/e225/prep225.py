"""E225: TwIL-8B (another model family) on the 128 labelled train/dev tasks with their original descriptions, the same prompt as Qwen3-8B got. Written with Claude."""
import sys; sys.path.insert(0, "../e216"); from common216 import *
P = json.load(open("../e221/pool221.json")); L = [{"id": t, "messages": prompt(ROW[t], ""), "n": 4} for t in P]; assert all(x["messages"] == g["chat_qwen"](ROW[x["id"]]) for x in L)
Path("twil_orig.jsonl").write_text("".join(json.dumps(x) + "\n" for x in L)); print(len(L), "tasks x 4; example:", L[0]["messages"][0]["content"][:300])
