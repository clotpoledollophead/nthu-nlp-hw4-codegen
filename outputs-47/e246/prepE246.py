"""E246b: prompt E of E216 (five similar solved tasks, no reading guide) for Qwen3-8B on the same disputed test tasks as second_rw.jsonl. Checks first that common216 reproduces the ES prompts of second_rw.jsonl.
Writes secondE_rw.jsonl. Usage: prepE246.py. Written with Claude."""
import sys; sys.path[:0] = ["../e216", "../e213"]
from common216 import *
R6 = [json.loads(l) for l in open(O / "v87nb/second_rw.jsonl")]; same = sum(prompt(ROW[r["id"]], "ES") == r["messages"] for r in R6); print("ES prompts reproduced:", same, "of", len(R6))
if same < len(R6): r = next(r for r in R6 if prompt(ROW[r["id"]], "ES") != r["messages"]); print(r["id"]); print(r["messages"][0]["content"][:1500]); print("----"); print(prompt(ROW[r["id"]], "ES")[0]["content"][:1500])
open("secondE_rw.jsonl", "w").write("".join(json.dumps({"id": r["id"], "messages": prompt(ROW[r["id"]], "E"), "n": 4}) + "\n" for r in R6)); print("E prompts written")
