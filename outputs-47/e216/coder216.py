"""E216: the notebook's step 1 (Coder-7B, 3 retrieved examples with code, 2 x 20 samples) with the short reading guide added to the task, on the 24 known and the 59 disputed labelled tasks.
Usage: coder216.py OUT.jsonl. Written with Claude."""
import sys
out = sys.argv[1]
from common216 import *
src = (O / "v85nb/nb85_src.py").read_text(); cell = next(c for c in re.split(r"(?m)^# %%", src) if "def sample_coder(" in c and not c.startswith(" [markdown]")); exec(cell[:cell.index("N_CODER = ")], g)
lab = list(dict.fromkeys(json.loads(l)["id"].split("|")[1] for l in open(O / "e214/v.jsonl"))); plain = g["chat_coder"]
GUIDE_7B = SHORT.replace("\nSettle each point once, then write the code.", "")
def chat(row): m = plain(row); return m[:-1] + [{"role": "user", "content": m[-1]["content"] + "\n\n" + GUIDE_7B}]
g["chat_coder"] = chat; g["TASKS"] = [ROW[t] for t in KNOWN] + [VAL[t] for t in lab]; g["OUTPUT_DIR"] = Path(__file__).resolve().parent; g["CODER"] = "Qwen/Qwen2.5-Coder-7B-Instruct"
if "show" in sys.argv: print(chat(ROW["MBPP/106"])[-1]["content"]); sys.exit()
g["sample_coder"](out, 20, 2026); g["sample_coder"](out.replace(".jsonl", "b.jsonl"), 20, 2027)
