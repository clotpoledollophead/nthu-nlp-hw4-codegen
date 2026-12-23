"""Writes the second-look prompts of nb87_src.py for all disputed tasks (dev and test) -> second_in.jsonl, in the format of the notebook's worker, so that the queue can answer them in parts.
Same functions as the notebook (checked by check87b.py). Written with Claude."""
import re, sys
sys.path.insert(0, "../e216"); sys.path.insert(0, "../e214"); from common216 import *
import schemes213 as V
import prep214 as A
kind = sys.argv[1]; E = Path(__file__).resolve().parent; pool = json.load(open(O / "e213/pool_orig.json")); ids = [r["task_id"] for r in g["TASKS"] if r["task_id"] in pool and len(A.options(pool[r["task_id"]])) >= 2]; dev = {r["task_id"] for r in g["DEV"]}
rows = [{"id": t, "messages": prompt(ROW[t], kind), "n": 4} for t in ids]; (E / "second_in.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows)); print(kind, len(rows), "prompts:", sum(t in dev for t in ids), "dev,", sum(t not in dev for t in ids), "test; average characters", sum(len(r["messages"][0]["content"]) for r in rows) // len(rows))
