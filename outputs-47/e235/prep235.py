"""E235: the notebook's step 1 prompt (3 retrieved solved examples + the calls, the same as for the 7B) for the labelled tasks in both wordings (coder_in.jsonl) and for all test tasks
(coder_test_in.jsonl, original descriptions). Usage: prep235.py. Written with Claude."""
import sys; sys.path.insert(0, "../e216"); from common216 import *
import schemes213 as V
P221 = json.load(open("../e221/pool221.json")); src = (O / "v87nb/nb87_plain_src.py").read_text(); cell = next(c for c in re.split(r"(?m)^# %%", src) if "def chat_coder(" in c and not c.startswith(" [markdown]")); exec(cell.split("def sample_coder(")[0], g)
def save(name, jobs):
    L = [{"id": f"{s}|{t}", "messages": g["chat_coder"](r)} for s, t, r in jobs]; Path(name).write_text("".join(json.dumps(x) + "\n" for x in L)); print(name, len(L), "prompts"); return L
L = save("coder_in.jsonl", [("orig", t, ROW[t]) for t in P221] + [("style", t, VAL[t]) for t in V.VAL]); save("coder_test_in.jsonl", [("test", t, ROW[t]) for t in V.TEST])
print("\n".join(f"[{m['role']}] {m['content'][:700]}" for m in L[0]["messages"][-3:]))
