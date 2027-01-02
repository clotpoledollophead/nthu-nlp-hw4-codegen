"""E207: who guesses unstated conventions right? The course rewrote 245 test descriptions so that they state every convention. Qwen3-8B shortens
them to vague one-line titles; the three models answer the vague version; V80's answer to the precise version is the yardstick (no gold labels).
vague83.py short OUT | prep SHORT.jsonl OUT_7B.jsonl OUT_THINK.jsonl | eval ANSWERS.jsonl[,..] OUT.json. Written with Claude."""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import style79 as S
O = Path(__file__).resolve().parents[1]; R = O.parent
os.environ.update(HW4_SKIP_INSTALL="1", HW4_DATA_DIR=str(R / "data"), HW4_OUTPUT_DIR=str(O / "v80/tmp"), HF_HUB_OFFLINE="1"); os.environ.pop("HW4_REUSE_DIR", None)
g = {"__name__": "nb"}
for c in re.split(r"(?m)^# %%", (O / "v80nb/nb80_src.py").read_text())[1:]:
    if c.startswith(" [markdown]"): continue
    if "def sample_coder(" in c: break
    exec(c, g)
ROWS = {r["task_id"]: r for r in g["TEST"]}; REW = [t for t in ROWS if S.original(S.D(S.test[t])) <= 0]
if os.environ.get("VAGUE_IDS"): REW = ["MBPP/" + x for x in open(os.environ["VAGUE_IDS"]).read().split()]  # second set: reworded tasks that style79 takes for original
STYLE = ["Write a function to find the nth jacobsthal number.", "Write a python function to interchange the first and last element in a given list.", "Write a function to sort a given list of strings of numbers numerically.",
         "Write a function to remove all whitespaces from a string.", "Write a python function to check whether every odd index contains odd numbers of a given list.", "Write a function to find the area of a sector.",
         "Write a function to convert the given tuple to a key-value dictionary using adjacent elements."]
ASK = """This programming exercise has a very precise description:

{d}
Function: {sig}

Write the short, vague title that the exercise had before somebody made it precise. Rules:
- one sentence of 4 to 16 words that starts with "Write a function to"
- say only what the function is about
- leave out every detail: exact words or values to return, what happens when nothing is found or the input is unusual, order, ties, counting from zero or one, inclusive or exclusive, rounding, constants, special cases and the structure of the result

Titles of other exercises, for the style:
{ex}

Answer with the title only."""
sig = lambda r: re.search(r"def (.*?):\s*$", r["prompt"].strip().splitlines()[-1]).group(1)
def vague(r, title): return dict(r, prompt=title.strip() + "\n\nImplement this Python function:\n" + r["prompt"].split("Implement this Python function:")[1].strip() + "\n")
if sys.argv[1] == "short":
    rows = [{"id": t, "messages": [{"role": "user", "content": ASK.format(d=" ".join(S.D(S.test[t]).split()), sig=sig(ROWS[t]), ex="\n".join(STYLE))}]} for t in REW]
    open(sys.argv[2], "w").write("".join(json.dumps(x) + "\n" for x in rows)); print(len(rows), "prompts"); print(rows[3]["messages"][0]["content"])
if sys.argv[1] == "prep":
    T = {}
    for l in open(sys.argv[2]):
        x = json.loads(l); t = " ".join(x["texts"][0].replace("**", "").strip().strip('"').split()); T[x["id"]] = t if t.endswith(".") else t + "."
    V = {t: vague(ROWS[t], T[t]) for t in REW}
    open(sys.argv[3], "w").write("".join(json.dumps({"id": t, "messages": g["chat_coder"](v)}) + "\n" for t, v in V.items()))
    open(sys.argv[4], "w").write("".join(json.dumps({"id": t, "messages": g["chat_qwen"](v), "n": 4}) + "\n" for t, v in V.items())); print(len(V), "tasks")
if sys.argv[1] == "eval":
    A = [json.loads(l) for f in sys.argv[2].split(",") for l in open(f)]
    def one(j):
        t, s = j; r = ROWS[t]; c = g["clean_code"](s, r); o = g["collect_outputs"](r, c) if c else None
        return g["output_key"](o) if o else ""
    J = [(x["id"], s) for x in A for s in x["texts"]]
    with ThreadPoolExecutor(14) as ex: K = list(ex.map(one, J))
    res = {}
    for (t, _), k in zip(J, K): res.setdefault(t, []).append(k)
    json.dump(res, open(sys.argv[3], "w")); print(len(res), "tasks,", sum(not k for k in K), "of", len(K), "samples failed")
