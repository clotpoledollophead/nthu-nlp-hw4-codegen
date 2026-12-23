"""E215: the notebook's step 1 (Coder-7B, 3 retrieved examples) with another temperature, 40 samples, on the same 83 tasks. Usage: coder215.py TEMPERATURE TOP_P SEED OUT.jsonl. Written with Claude."""
import sys
sys.path.insert(0, "../e213"); T, P, seed, out = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
from common213 import *
src = (O / "v85nb/nb85_src.py").read_text(); cell = next(c for c in re.split(r"(?m)^# %%", src) if "def sample_coder(" in c and not c.startswith(" [markdown]"))
exec(cell[:cell.index("N_CODER = ")], g); lab = list(dict.fromkeys(json.loads(l)["id"].split("|")[1] for l in open(O / "e214/v.jsonl")))
g["TASKS"] = [ROW[t] for t in KNOWN] + [VAL[t] for t in lab]; g["SAMPLING"].update(temperature=T, top_p=P); g["OUTPUT_DIR"] = Path(__file__).resolve().parent; g["CODER"] = "Qwen/Qwen2.5-Coder-7B-Instruct"
g["sample_coder"](out, 20, seed); g["sample_coder"](out.replace(".jsonl", "b.jsonl"), 20, seed + 1)
