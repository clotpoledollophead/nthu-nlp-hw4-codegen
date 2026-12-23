"""The search prompt (step 6) for the two tasks whose description V85 had reworded by hand, now with the original wording; the other search tasks keep their saved answers."""
import re, sys
from common213 import *
cells = [c for c in re.split(r"(?m)^# %%", (O / "v85nb/nb85_src.py").read_text())[1:]]; c = next(c for c in cells if "MINIMUM_OPERATIONS = " in c and "SEARCH_PROMPT = " in c); exec(c.split("minimum_tasks = ")[0].split("\n", 1)[1], g)
rows = [ROW[t] for t in ("MBPP/218", "MBPP/838")]; assert all(g["MINIMUM_OPERATIONS"].search(r["prompt"].split("\n\nImplement")[0]) for r in rows)
out = [{"id": r["task_id"], "messages": g["chat_search"](r), "n": 8} for r in rows]; open(sys.argv[1], "w").write("".join(json.dumps(x) + "\n" for x in out)); print(out[1]["messages"][0]["content"][:400])
print("all test tasks with this prompt:", [r["task_id"] for r in ROW.values() if r["task_id"] in {x["task_id"] for x in g["TEST"]} and g["MINIMUM_OPERATIONS"].search(r["prompt"].split("\n\nImplement")[0])])
