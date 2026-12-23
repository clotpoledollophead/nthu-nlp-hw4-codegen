"""E213 step 1: the 24 test tasks whose wording V85 explained by hand, now with the original wording: P = solve with the reading guide, C = write a clearer description. 4 samples each."""
import json
from common213 import *
out = [{"id": f"P|{t}", "messages": solve_prompt(ROW[t]), "n": 4} for t in KNOWN] + [{"id": f"C|{t}", "messages": clarify_prompt(ROW[t]), "n": 4} for t in KNOWN]
open(H / "in1.jsonl", "w").write("".join(json.dumps(x) + "\n" for x in out)); print(len(out), "prompts"); print(out[0]["messages"][0]["content"]); print("=========="); print(out[24]["messages"][0]["content"])
