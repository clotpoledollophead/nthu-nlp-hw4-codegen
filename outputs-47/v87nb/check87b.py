"""The second-look prompts and the list of disputed tasks in nb87_src.py must be the ones that were tested (E216, e214/prep214.py). No model runs. Written with Claude."""
import sys
sys.path.insert(0, "../e216"); sys.path.insert(0, "../e214"); from common216 import *
import prep214 as A, schemes213 as V
from collections import Counter
src = (Path(__file__).resolve().parent / "nb87_src.py").read_text(); kind = "ES" if "READING_GUIDE" in src and "solved_examples" in src else "S" if "READING_GUIDE" in src else "E"; n = {}
os.environ.pop("HW4_REUSE_DIR", None); exec_g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", src)[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, exec_g)
n = exec_g; cell = next(c for c in re.split(r"(?m)^# %%", src) if "def chat_second" in c and not c.startswith(" [markdown]")); exec(cell[: cell.index("def as_floats")], n)
rows = {r["task_id"]: r for r in n["TASKS"]}; assert set(rows) == set(V.TEST) | {r["task_id"] for r in g["DEV"]}
diff = [t for t in rows if n["chat_second"](rows[t]) != prompt(ROW[t], kind)]; print("kind", kind, "| tasks", len(rows), "| second-look prompts that differ from the tested ones:", len(diff), diff[:5])
saved = {json.loads(l)["id"]: json.loads(l)["messages"] for l in open("../e216/known.jsonl")}; print("saved test prompts equal:", sum(n["chat_second"](rows[t]) == saved[f"{kind}|{t}"] for t in KNOWN), "of", len(KNOWN))
exec(cell[cell.index("def as_floats"): cell.index("DISPUTED = ")], n)  # with the saved outputs instead of new runs
n["CODER_CODES"], n["QWEN3_CODES"], n["QWEN3_FIRST"], n["QWEN35_CODES"] = ({t: [(t, s, i) for i in range(len(m[s]))] for t, m in V.TEST.items()} for s in ("c7", "q3", "q3first", "q35")); n["run_codes"] = lambda row, codes: [V.TEST[t][s][i] for t, s, i in codes]
mine = {t for t in V.TEST if rows[t]["inputs"] and sum(w >= 2 for w in n["group_weights"](rows[t]).values()) >= 2}; tested = {t for t, m in V.TEST.items() if len(A.options(m)) >= 2}; print("disputed test tasks:", len(mine), "| tested list:", len(tested), "| different:", sorted(mine ^ tested), "| affected tasks among them:", len(mine & set(KNOWN)))
