"""E213 (12-23): general help for reading the descriptions, the same text for every task (user: no manual change of test descriptions, nothing aimed at one task; one of the three
models may reword them). Shared parts: the notebook's own functions with `clarify` switched off, the reading guide, the prompts. Written with Claude."""
import json, os, re
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent; R = O.parent
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(H / "tmp"), HF_HUB_OFFLINE="1"); os.environ.pop("HW4_REUSE_DIR", None); g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (O / "v85nb/nb85_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
RAW = {r["task_id"]: r for f in ("train", "dev", "test") for r in map(json.loads, open(R / f"data/{f}.jsonl"))}
ROW = {r["task_id"]: dict(r, prompt=RAW[r["task_id"]]["prompt"]) for r in g["TRAIN"] + g["DEV"] + g["TEST"]}  # original descriptions, never clarified
RW = json.load(open(O / "val63/rewrites.json")); VAL = {}  # labelled tasks with the test-style wording written by Qwen3-8B in E198
for r in g["TRAIN"] + g["DEV"]:
    if r["task_id"] in RW:
        d, sep, rest = RAW[r["task_id"]]["prompt"].partition("\n\nImplement"); VAL[r["task_id"]] = dict(r, prompt="Write a function to " + re.sub(r"^Write a (python )?function to ", "", RW[r["task_id"]]) + sep + rest)
KNOWN = ["MBPP/" + t for t in "106 143 651 709 951 490 906 374 26 104 534 391 857 411 387 243 652 218 899 838 907 128 241 452".split()]
GUIDE = """The description is short, and every phrase in it was put there for a reason. Settle these points first:
1. What does each phrase change in the result? If your reading makes a phrase useless, or describes something that never happens in the calls, look for another reading.
2. What exactly is returned? Return everything the description asks for: if it asks for one thing and also for another, return both in that order. A plural such as tuples, pairs, words or positions means a list of all of them, even if there is only one.
3. A format written out in the description, such as (a,b) tuples or [{a:b},...], is literal: same order and nesting, with the values in place of the names; "..." means further items on the same level. If the description lists the arguments, the calls pass them in that order, even if the parameter names suggest another one.
4. What happens with equal items, with empty results, and in which order do results come? A "string representation" is str() of a plain list, dict or set.
The function returns its result; it does not print it or only change its input."""
def solve_prompt(row, guide=GUIDE): return [{"role": "user", "content": g["with_calls"](row) + ("\n\n" + guide if guide else "") + "\n\n" + g["QWEN3_TASK"].format(entry=row["entry_point"])}]
ASK = """Readers often skip a phrase of such a description or misunderstand which result it asks for. Write a clearer version of the description for another programmer, who will only see your version.

{guide}

Keep the meaning and leave nothing out. Explain unusual words and technical terms in plain words, and say exactly what is returned (type, nesting, order, repeated items). Do not add requirements that the description does not support, do not write code, and do not state the results of the calls. Output only the new description, in at most 120 words, starting with "Write a function to"."""
def clarify_prompt(row, guide=GUIDE): return [{"role": "user", "content": g["with_calls"](row) + "\n\n" + ASK.format(guide=guide)}]
