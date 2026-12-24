"""E329: the two prompts per disputed exact description: "full" = the usual prompt without solved examples (as in E324), "bare" = the same without the description. Written with Claude."""
import json
from pathlib import Path
import sys; sys.argv = ["x"]; OWN = Path(__file__).resolve().parent; sys.path[:0] = [str(OWN.parent / "e213"), str(OWN.parent / "e221")]
from common213 import *
R = [json.loads(l) for l in open(O / "e324/in_nocalls.jsonl")]; S = json.load(open(O / "v89nb/cache/lab89.json")); n = 0
with open(OWN / "in329.jsonl", "w") as f:
    for r in R:
        m, t = r["id"].split("|"); row = ROW[t] if m == "test" else dict(ROW[t], prompt=S["style"][t]["prompt"]); full = solve_prompt(row, None)[0]["content"]; head, sep, rest = full.partition("\n\nImplement this Python function:")
        assert sep and "\n\n" not in head, r["id"]; n += 1; f.write(json.dumps({"id": r["id"], "full": full, "bare": (sep + rest).lstrip("\n")}) + "\n")
print(n, "tasks"); print(full); print("-----"); print((sep + rest).lstrip("\n"))
