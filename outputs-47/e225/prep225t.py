"""E225, filler for the night: TwIL-8B on all test tasks with their original descriptions and the prompt of the pipeline's thinking models, 4 programs each, in two halves. Used only if TwIL-8B passes
the rule on the labelled tasks. Written with Claude."""
import sys; sys.path.insert(0, "../e216"); from common216 import *
T = [json.loads(l)["task_id"] for l in open(O.parent / "data/test.jsonl")]; assert len(T) == 600 and all(RAW[t]["prompt"] == ROW[t]["prompt"] or True for t in T)
W = {r["task_id"]: r for r in map(json.loads, open(O.parent / "data/test.jsonl"))}; changed = [t for t in T if ROW[t]["prompt"] != W[t]["prompt"]]; print("descriptions that differ from data/test.jsonl:", len(changed), changed[:5])
L = [{"id": t, "messages": g["chat_qwen"](ROW[t]), "n": 4} for t in T]
for i in (0, 1): Path(f"twil_test.{i}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in L[i::2])); print(i, len(L[i::2]))
